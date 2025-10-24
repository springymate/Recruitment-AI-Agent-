"""
Resume-JD matching and analysis API endpoints
"""
import uuid
from typing import List
from datetime import datetime
from fastapi import APIRouter, HTTPException

from app.models.schemas import AnalysisRequest, AnalysisResponse, MatchResult
from app.models.data_models import MatchingSession, session_storage
from app.services.matcher import matcher

router = APIRouter(prefix="/api/match", tags=["matching"])


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_candidates(request: AnalysisRequest):
    """
    Analyze candidates against job description
    
    Args:
        request: Analysis request with JD ID and resume IDs
        
    Returns:
        AnalysisResponse: Analysis results
    """
    try:
        # Validate JD exists
        if request.jd_id not in session_storage.job_descriptions:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Validate resumes exist
        missing_resumes = []
        for resume_id in request.resume_ids:
            if resume_id not in session_storage.resumes:
                missing_resumes.append(resume_id)
        
        if missing_resumes:
            raise HTTPException(
                status_code=404, 
                detail=f"Resumes not found: {', '.join(missing_resumes)}"
            )
        
        # Get JD and resumes
        jd = session_storage.job_descriptions[request.jd_id]
        resumes = [session_storage.resumes[resume_id] for resume_id in request.resume_ids]
        
        # Create matching session
        session_id = str(uuid.uuid4())
        session = MatchingSession(
            session_id=session_id,
            jd_id=request.jd_id,
            resume_ids=request.resume_ids,
            status="processing"
        )
        
        # Store session
        session_storage.save_matching_session(session)
        
        try:
            # Analyze candidates
            results = await matcher.analyze_candidates_batch(resumes, jd)
            
            # Update session
            session.results = [result.dict() for result in results]
            session.status = "completed"
            session.completed_at = datetime.now()
            
            # Save updated session to disk
            session_storage.save_matching_session(session)
            
            # Get top candidate
            top_candidate = matcher.get_top_candidate(results)
            
            # Generate summary statistics
            summary_stats = matcher.generate_summary_stats(results)
            
            return AnalysisResponse(
                success=True,
                message=f"Successfully analyzed {len(results)} candidates",
                session_id=session_id,
                total_candidates=len(results),
                results=results,
                top_candidate=top_candidate,
                analysis_time=session.completed_at
            )
            
        except Exception as e:
            # Update session with error
            session.status = "failed"
            session.error_message = str(e)
            session.completed_at = datetime.now()
            
            # Save failed session to disk
            session_storage.save_matching_session(session)
            
            raise HTTPException(
                status_code=500,
                detail=f"Failed to analyze candidates: {str(e)}"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/results/{session_id}")
async def get_matching_results(session_id: str):
    """
    Get matching results by session ID
    
    Args:
        session_id: Session ID
        
    Returns:
        dict: Matching results
    """
    try:
        # Use the new get method that checks disk
        session = session_storage.get_matching_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if session.status == "processing":
            return {
                "success": True,
                "message": "Analysis in progress",
                "session_id": session_id,
                "status": session.status,
                "results": None
            }
        
        if session.status == "failed":
            return {
                "success": False,
                "message": f"Analysis failed: {session.error_message}",
                "session_id": session_id,
                "status": session.status,
                "results": None
            }
        
        # Convert results back to MatchResult objects
        results = [MatchResult(**result) for result in session.results]
        
        # Get top candidate
        top_candidate = matcher.get_top_candidate(results)
        
        # Generate summary statistics
        summary_stats = matcher.generate_summary_stats(results)
        
        return {
            "success": True,
            "message": "Results retrieved successfully",
            "session_id": session_id,
            "status": session.status,
            "total_candidates": len(results),
            "results": results,
            "top_candidate": top_candidate,
            "summary_stats": summary_stats,
            "created_at": session.created_at.isoformat(),
            "completed_at": session.completed_at.isoformat() if session.completed_at else None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get results: {str(e)}")


@router.get("/sessions")
async def list_matching_sessions():
    """
    List all matching sessions
    
    Returns:
        dict: List of matching sessions
    """
    try:
        sessions = []
        
        for session in session_storage.matching_sessions.values():
            sessions.append({
                "session_id": session.session_id,
                "jd_id": session.jd_id,
                "resume_count": len(session.resume_ids),
                "status": session.status,
                "created_at": session.created_at.isoformat(),
                "completed_at": session.completed_at.isoformat() if session.completed_at else None,
                "error_message": session.error_message
            })
        
        return {
            "success": True,
            "message": f"Found {len(sessions)} sessions",
            "sessions": sessions,
            "total_count": len(sessions)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list sessions: {str(e)}")


@router.delete("/sessions/{session_id}")
async def delete_matching_session(session_id: str):
    """
    Delete matching session
    
    Args:
        session_id: Session ID
        
    Returns:
        dict: Success response
    """
    try:
        if session_id not in session_storage.matching_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = session_storage.matching_sessions[session_id]
        del session_storage.matching_sessions[session_id]
        
        return {
            "success": True,
            "message": f"Deleted session: {session_id}",
            "deleted_session_id": session_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete session: {str(e)}")


@router.delete("/sessions/clear")
async def clear_all_sessions():
    """
    Clear all matching sessions
    
    Returns:
        dict: Success response
    """
    try:
        count = len(session_storage.matching_sessions)
        session_storage.matching_sessions.clear()
        
        return {
            "success": True,
            "message": f"Cleared {count} sessions",
            "cleared_count": count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear sessions: {str(e)}")


@router.get("/candidates/{session_id}/top")
async def get_top_candidates(session_id: str, limit: int = 5):
    """
    Get top candidates from a session
    
    Args:
        session_id: Session ID
        limit: Number of top candidates to return
        
    Returns:
        dict: Top candidates
    """
    try:
        if session_id not in session_storage.matching_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = session_storage.matching_sessions[session_id]
        
        if session.status != "completed":
            raise HTTPException(
                status_code=400, 
                detail="Session not completed yet"
            )
        
        # Convert results back to MatchResult objects
        results = [MatchResult(**result) for result in session.results]
        
        # Get top candidates
        top_candidates = results[:limit]
        
        return {
            "success": True,
            "message": f"Retrieved top {len(top_candidates)} candidates",
            "session_id": session_id,
            "top_candidates": top_candidates,
            "limit": limit
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get top candidates: {str(e)}")


@router.get("/candidates/{session_id}/by-score")
async def get_candidates_by_score(session_id: str, min_score: int = 0, max_score: int = 100):
    """
    Get candidates within a score range
    
    Args:
        session_id: Session ID
        min_score: Minimum score
        max_score: Maximum score
        
    Returns:
        dict: Filtered candidates
    """
    try:
        if session_id not in session_storage.matching_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = session_storage.matching_sessions[session_id]
        
        if session.status != "completed":
            raise HTTPException(
                status_code=400, 
                detail="Session not completed yet"
            )
        
        # Convert results back to MatchResult objects
        results = [MatchResult(**result) for result in session.results]
        
        # Filter by score range
        filtered_candidates = matcher.get_candidates_by_score_range(results, min_score, max_score)
        
        return {
            "success": True,
            "message": f"Found {len(filtered_candidates)} candidates with scores between {min_score}-{max_score}",
            "session_id": session_id,
            "candidates": filtered_candidates,
            "min_score": min_score,
            "max_score": max_score,
            "count": len(filtered_candidates)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get candidates by score: {str(e)}")
