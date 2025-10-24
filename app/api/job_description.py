"""
Job description API endpoints
"""
import uuid
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse

from app.models.schemas import (
    JDGenerateRequest, JDUploadResponse, JDUploadResponse 
)
from app.models.data_models import JobDescription, session_storage
from app.services.file_processor import file_processor
from app.services.jd_generator import jd_generator
from app.utils.validators import validate_file_upload, ValidationError

router = APIRouter(prefix="/api/jd", tags=["job-description"])


@router.post("/upload", response_model=JDUploadResponse)
async def upload_jd_file(file: UploadFile = File(...)):
    """
    Upload job description file (PDF/DOCX)
    
    Args:
        file: Uploaded file
        
    Returns:
        JDUploadResponse: Upload response with JD data
    """
    try:
        # Validate file
        validate_file_upload(file)
        
        # Save file
        file_path = await file_processor.save_uploaded_file(file)
        
        # Extract text
        jd_text = file_processor.extract_text_from_file(file_path)
        
        if not jd_text or len(jd_text.strip()) < 50:
            raise HTTPException(
                status_code=400,
                detail="Failed to extract meaningful text from the uploaded file"
            )
        
        # Create JD object
        jd_id = str(uuid.uuid4())
        jd = JobDescription(
            jd_id=jd_id,
            title="Uploaded Job Description",
            content=jd_text,
            filename=file.filename,
            source="upload"
        )
        
        # Store in session
        session_storage.job_descriptions[jd_id] = jd
        
        # Cleanup file
        file_processor.cleanup_file(file_path)
        
        return JDUploadResponse(
            success=True,
            message="Job description uploaded successfully",
            jd_id=jd_id,
            jd_text=jd_text,
            filename=file.filename
        )
        
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")


@router.post("/manual", response_model=JDUploadResponse)
async def submit_manual_jd(request: dict):
    """
    Submit job description manually as text
    
    Args:
        request: Dictionary containing jd_text
        
    Returns:
        JDUploadResponse: Upload response with JD data
    """
    try:
        jd_text = request.get("jd_text", "")
        if not jd_text or len(jd_text.strip()) < 50:
            raise HTTPException(
                status_code=400,
                detail="Job description text must be at least 50 characters long"
            )
        
        # Create JD object
        jd_id = str(uuid.uuid4())
        jd = JobDescription(
            jd_id=jd_id,
            title="Manual Job Description",
            content=jd_text.strip(),
            source="manual"
        )
        
        # Store in session
        session_storage.job_descriptions[jd_id] = jd
        
        return JDUploadResponse(
            success=True,
            message="Job description submitted successfully",
            jd_id=jd_id,
            jd_text=jd_text.strip()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit job description: {str(e)}")


@router.post("/generate", response_model=JDUploadResponse)
async def generate_jd(jd_params: JDGenerateRequest):
    """
    Generate job description using AI
    
    Args:
        jd_params: Job description generation parameters
        
    Returns:
        JDUploadResponse: Upload response with generated JD data
    """
    try:
        # Generate JD using AI
        jd_text = await jd_generator.generate_job_description(jd_params)
        
        # Create JD object
        jd_id = str(uuid.uuid4())
        jd = JobDescription(
            jd_id=jd_id,
            title=jd_params.job_title,
            content=jd_text,
            source="generated",
            metadata={
                'company': jd_params.company,
                'experience_years': jd_params.experience_years,
                'skills': jd_params.skills,
                'employment_type': jd_params.employment_type,
                'industry': jd_params.industry,
                'location': jd_params.location,
                'salary_range': jd_params.salary_range,
                'benefits': jd_params.benefits
            }
        )
        
        # Store in session
        session_storage.job_descriptions[jd_id] = jd
        
        return JDUploadResponse(
            success=True,
            message="Job description generated successfully",
            jd_id=jd_id,
            jd_text=jd_text
        )
        
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate job description: {str(e)}")


@router.get("/current")
async def get_current_jd():
    """
    Get the current job description
    
    Returns:
        dict: Current JD data or empty if none exists
    """
    try:
        if not session_storage.job_descriptions:
            return {
                "success": True,
                "message": "No job description available",
                "jd": None
            }
        
        # Get the most recent JD
        latest_jd = max(session_storage.job_descriptions.values(), key=lambda x: x.created_at)
        
        return {
            "success": True,
            "message": "Job description retrieved successfully",
            "jd": {
                "jd_id": latest_jd.jd_id,
                "title": latest_jd.title,
                "content": latest_jd.content,
                "filename": latest_jd.filename,
                "source": latest_jd.source,
                "created_at": latest_jd.created_at.isoformat(),
                "metadata": latest_jd.metadata
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get current job description: {str(e)}")


@router.get("/list")
async def list_job_descriptions():
    """
    List all job descriptions in current session
    
    Returns:
        dict: List of job descriptions
    """
    try:
        jd_list = []
        
        for jd in session_storage.job_descriptions.values():
            jd_list.append({
                "jd_id": jd.jd_id,
                "title": jd.title,
                "filename": jd.filename,
                "source": jd.source,
                "created_at": jd.created_at.isoformat(),
                "content_preview": jd.content[:200] + "..." if len(jd.content) > 200 else jd.content
            })
        
        return {
            "success": True,
            "message": f"Found {len(jd_list)} job descriptions",
            "job_descriptions": jd_list,
            "total_count": len(jd_list)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list job descriptions: {str(e)}")


@router.delete("/clear")
async def clear_job_descriptions():
    """
    Clear all job descriptions from current session
    
    Returns:
        dict: Success response
    """
    try:
        count = len(session_storage.job_descriptions)
        session_storage.job_descriptions.clear()
        
        return {
            "success": True,
            "message": f"Cleared {count} job descriptions",
            "cleared_count": count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear job descriptions: {str(e)}")


@router.get("/{jd_id}")
async def get_job_description(jd_id: str):
    """
    Get specific job description by ID
    
    Args:
        jd_id: Job description ID
        
    Returns:
        dict: Job description data
    """
    try:
        if jd_id not in session_storage.job_descriptions:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        jd = session_storage.job_descriptions[jd_id]
        
        return {
            "success": True,
            "message": "Job description retrieved successfully",
            "jd": {
                "jd_id": jd.jd_id,
                "title": jd.title,
                "content": jd.content,
                "filename": jd.filename,
                "source": jd.source,
                "created_at": jd.created_at.isoformat(),
                "metadata": jd.metadata
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get job description: {str(e)}")
