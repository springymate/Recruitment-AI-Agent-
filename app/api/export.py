"""
Export functionality API endpoints
"""
from typing import List
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
import io
import logging

from app.models.schemas import CSVExportResponse, EmailResponse, MatchResult
from app.models.data_models import session_storage
from app.services.csv_generator import csv_generator
from app.services.email_generator import email_generator

# Configure logging
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/export", tags=["export"])


@router.get("/csv/{session_id}")
async def export_results_csv(session_id: str):
    """
    Export matching results to CSV
    
    Args:
        session_id: Session ID
        
    Returns:
        StreamingResponse: CSV file download
    """
    logger.info(f"CSV export requested for session: {session_id}")
    
    try:
        # Validation 1: Check if session exists
        if not session_id:
            logger.error("Empty session ID provided")
            raise HTTPException(status_code=400, detail="Session ID is required")
        
        # Use the new get method that checks disk
        session = session_storage.get_matching_session(session_id)
        if not session:
            logger.error(f"Session not found: {session_id}")
            available_sessions = list(session_storage.matching_sessions.keys())
            logger.info(f"Available sessions: {available_sessions}")
            raise HTTPException(
                status_code=404, 
                detail=f"Session not found. Session ID: {session_id}"
            )
        logger.info(f"Session found. Status: {session.status}, Results count: {len(session.results)}")
        
        # Validation 2: Check session status
        if session.status != "completed":
            logger.error(f"Session not completed. Status: {session.status}")
            raise HTTPException(
                status_code=400, 
                detail=f"Session not completed yet. Current status: {session.status}"
            )
        
        # Validation 3: Check if results exist
        if not session.results:
            logger.error("No results found in session")
            raise HTTPException(status_code=400, detail="No results to export")
        
        # Convert results back to MatchResult objects with validation
        results = []
        for idx, result in enumerate(session.results):
            try:
                if isinstance(result, dict):
                    # Validate required fields before creating MatchResult
                    required_fields = ['resume_id', 'candidate_name', 'filename', 
                                     'match_score', 'overall_remarks', 'email_type', 
                                     'email_content', 'rank']
                    
                    missing_fields = [field for field in required_fields if field not in result]
                    if missing_fields:
                        logger.error(f"Result {idx} missing fields: {missing_fields}")
                        raise ValueError(f"Missing required fields: {', '.join(missing_fields)}")
                    
                    # Ensure list fields exist with defaults
                    result.setdefault('missing_skills', [])
                    result.setdefault('strengths', [])
                    result.setdefault('weaknesses', [])
                    
                    # Create MatchResult object
                    match_result = MatchResult(**result)
                    results.append(match_result)
                    logger.debug(f"Successfully converted result {idx}: {result.get('candidate_name')}")
                else:
                    results.append(result)
                    logger.debug(f"Result {idx} already a MatchResult object")
                    
            except Exception as e:
                logger.error(f"Error converting result {idx}: {str(e)}")
                logger.error(f"Result data: {result}")
                raise HTTPException(
                    status_code=500, 
                    detail=f"Error processing result {idx}: {str(e)}"
                )
        
        logger.info(f"Successfully converted {len(results)} results")
        
        # Validation 4: Validate CSV data
        if not csv_generator.validate_csv_data(results):
            logger.error("CSV data validation failed")
            raise HTTPException(status_code=400, detail="Invalid CSV data")
        
        # Generate CSV
        logger.info("Generating CSV file...")
        csv_data = csv_generator.format_csv_for_download(results)
        
        if not csv_data['success']:
            logger.error(f"CSV generation failed: {csv_data.get('error')}")
            raise HTTPException(status_code=500, detail=csv_data.get('error', 'CSV generation failed'))
        
        # Create filename
        filename = csv_data['filename']
        content_size = csv_data['size']
        logger.info(f"CSV generated successfully. Filename: {filename}, Size: {content_size} bytes")
        
        # Create BytesIO buffer from content
        csv_buffer = io.BytesIO(csv_data['content'])
        csv_buffer.seek(0)
        
        logger.info("Sending CSV file to client")
        return StreamingResponse(
            csv_buffer,
            media_type='text/csv',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Type': 'text/csv; charset=utf-8',
                'Content-Length': str(content_size)
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Unexpected error in CSV export: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to export CSV: {str(e)}")


@router.get("/csv/{session_id}/summary")
async def export_summary_csv(session_id: str):
    """
    Export summary CSV with statistics
    
    Args:
        session_id: Session ID
        
    Returns:
        StreamingResponse: Summary CSV file download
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
        results = []
        for result in session.results:
            if isinstance(result, dict):
                results.append(MatchResult(**result))
            else:
                results.append(result)
        
        if not results:
            raise HTTPException(status_code=400, detail="No results to export")
        
        # Generate summary CSV
        csv_buffer = csv_generator.create_summary_csv(results)
        
        # Create filename
        filename = f"recruitment_summary_{session_id[:8]}.csv"
        
        return StreamingResponse(
            csv_buffer,
            media_type='text/csv',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"',
                'Content-Type': 'text/csv; charset=utf-8'
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export summary CSV: {str(e)}")


@router.get("/emails/{session_id}/{candidate_id}")
async def get_candidate_email(session_id: str, candidate_id: str):
    """
    Get email content for a specific candidate
    
    Args:
        session_id: Session ID
        candidate_id: Candidate ID (resume ID)
        
    Returns:
        EmailResponse: Email content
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
        
        # Find candidate in results
        candidate_result = None
        for result in session.results:
            if result['resume_id'] == candidate_id:
                candidate_result = result
                break
        
        if not candidate_result:
            raise HTTPException(status_code=404, detail="Candidate not found in session")
        
        return EmailResponse(
            success=True,
            message="Email retrieved successfully",
            email_type=candidate_result['email_type'],
            email_content=candidate_result['email_content'],
            candidate_name=candidate_result['candidate_name']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get candidate email: {str(e)}")


@router.get("/emails/{session_id}/all")
async def get_all_emails(session_id: str):
    """
    Get all email contents for a session
    
    Args:
        session_id: Session ID
        
    Returns:
        dict: All email contents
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
        
        emails = []
        for result in session.results:
            emails.append({
                "candidate_id": result['resume_id'],
                "candidate_name": result['candidate_name'],
                "email_type": result['email_type'],
                "email_content": result['email_content'],
                "match_score": result['match_score']
            })
        
        return {
            "success": True,
            "message": f"Retrieved {len(emails)} emails",
            "session_id": session_id,
            "emails": emails,
            "total_count": len(emails)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get all emails: {str(e)}")


@router.post("/emails/{session_id}/{candidate_id}/interview")
async def generate_interview_email(session_id: str, candidate_id: str):
    """
    Generate a new interview email for a specific candidate
    
    Args:
        session_id: Session ID
        candidate_id: Candidate ID (resume ID)
        
    Returns:
        EmailResponse: Generated interview email content
    """
    logger.info(f"Generating interview email for candidate {candidate_id} in session {session_id}")
    
    try:
        # Use the new get method that checks disk
        session = session_storage.get_matching_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if session.status != "completed":
            raise HTTPException(
                status_code=400, 
                detail="Session not completed yet"
            )
        
        # Find candidate in results
        candidate_result = None
        for result in session.results:
            if result['resume_id'] == candidate_id:
                candidate_result = result
                break
        
        if not candidate_result:
            raise HTTPException(status_code=404, detail="Candidate not found in session")
        
        # Get JD information for context
        jd = session_storage.job_descriptions.get(session.jd_id)
        if not jd:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Generate new interview email
        email_content = await email_generator.generate_interview_email(
            candidate_name=candidate_result['candidate_name'],
            job_title=jd.title or "Position",
            skills=candidate_result.get('strengths', []),
            company=jd.metadata.get('company', 'Our Company') if jd.metadata else 'Our Company',
            match_score=candidate_result['match_score']
        )
        
        logger.info(f"Successfully generated interview email for {candidate_result['candidate_name']}")
        
        return EmailResponse(
            success=True,
            message="Interview email generated successfully",
            email_type="interview",
            email_content=email_content,
            candidate_name=candidate_result['candidate_name']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to generate interview email: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate interview email: {str(e)}")


@router.post("/emails/{session_id}/{candidate_id}/rejection")
async def generate_rejection_email(session_id: str, candidate_id: str):
    """
    Generate a new rejection email for a specific candidate
    
    Args:
        session_id: Session ID
        candidate_id: Candidate ID (resume ID)
        
    Returns:
        EmailResponse: Generated rejection email content
    """
    logger.info(f"Generating rejection email for candidate {candidate_id} in session {session_id}")
    
    try:
        # Use the new get method that checks disk
        session = session_storage.get_matching_session(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        
        if session.status != "completed":
            raise HTTPException(
                status_code=400, 
                detail="Session not completed yet"
            )
        
        # Find candidate in results
        candidate_result = None
        for result in session.results:
            if result['resume_id'] == candidate_id:
                candidate_result = result
                break
        
        if not candidate_result:
            raise HTTPException(status_code=404, detail="Candidate not found in session")
        
        # Get JD information for context
        jd = session_storage.job_descriptions.get(session.jd_id)
        if not jd:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        # Generate new rejection email
        email_content = await email_generator.generate_rejection_email(
            candidate_name=candidate_result['candidate_name'],
            job_title=jd.title or "Position",
            company=jd.metadata.get('company', 'Our Company') if jd.metadata else 'Our Company',
            reason="After careful consideration of all applications"
        )
        
        logger.info(f"Successfully generated rejection email for {candidate_result['candidate_name']}")
        
        return EmailResponse(
            success=True,
            message="Rejection email generated successfully",
            email_type="rejection",
            email_content=email_content,
            candidate_name=candidate_result['candidate_name']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.exception(f"Failed to generate rejection email: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate rejection email: {str(e)}")


@router.get("/json/{session_id}")
async def export_results_json(session_id: str):
    """
    Export matching results to JSON
    
    Args:
        session_id: Session ID
        
    Returns:
        dict: JSON export data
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
        results = []
        for result in session.results:
            if isinstance(result, dict):
                results.append(MatchResult(**result))
            else:
                results.append(result)
        
        if not results:
            raise HTTPException(status_code=400, detail="No results to export")
        
        # Get JD information
        jd = session_storage.job_descriptions.get(session.jd_id)
        
        # Generate summary statistics
        summary_stats = csv_generator.get_csv_statistics(results)
        
        export_data = {
            "session_id": session_id,
            "exported_at": session.completed_at.isoformat() if session.completed_at else None,
            "job_description": {
                "jd_id": jd.jd_id if jd else None,
                "title": jd.title if jd else None,
                "source": jd.source if jd else None
            },
            "summary_statistics": summary_stats,
            "results": [result.dict() for result in results]
        }
        
        return {
            "success": True,
            "message": "Results exported to JSON successfully",
            "data": export_data
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export JSON: {str(e)}")


@router.get("/debug/{session_id}")
async def debug_session_data(session_id: str):
    """
    Debug endpoint to inspect session data
    
    Args:
        session_id: Session ID
        
    Returns:
        dict: Debug information about the session
    """
    try:
        logger.info(f"Debug request for session: {session_id}")
        
        # Use the new get method that checks disk
        session = session_storage.get_matching_session(session_id)
        if not session:
            available_sessions = list(session_storage.matching_sessions.keys())
            return {
                "success": False,
                "message": "Session not found",
                "session_id": session_id,
                "available_sessions": available_sessions,
                "total_sessions": len(available_sessions)
            }
        
        
        # Get basic session info
        debug_info = {
            "success": True,
            "session_id": session_id,
            "status": session.status,
            "jd_id": session.jd_id,
            "resume_count": len(session.resume_ids),
            "results_count": len(session.results) if session.results else 0,
            "created_at": session.created_at.isoformat(),
            "completed_at": session.completed_at.isoformat() if session.completed_at else None,
            "error_message": session.error_message
        }
        
        # Check first result structure if exists
        if session.results:
            first_result = session.results[0]
            debug_info["first_result_type"] = str(type(first_result))
            
            if isinstance(first_result, dict):
                debug_info["first_result_keys"] = list(first_result.keys())
                debug_info["sample_result"] = {
                    "candidate_name": first_result.get("candidate_name"),
                    "match_score": first_result.get("match_score"),
                    "has_email_content": "email_content" in first_result,
                    "has_missing_skills": "missing_skills" in first_result
                }
        
        logger.info(f"Debug info: {debug_info}")
        return debug_info
        
    except Exception as e:
        logger.exception(f"Error in debug endpoint: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/stats/{session_id}")
async def get_export_statistics(session_id: str):
    """
    Get export statistics for a session
    
    Args:
        session_id: Session ID
        
    Returns:
        dict: Export statistics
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
        results = []
        for result in session.results:
            if isinstance(result, dict):
                results.append(MatchResult(**result))
            else:
                results.append(result)
        
        # Get statistics
        stats = csv_generator.get_csv_statistics(results)
        
        return {
            "success": True,
            "message": "Export statistics retrieved successfully",
            "session_id": session_id,
            "statistics": stats
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get export statistics: {str(e)}")
