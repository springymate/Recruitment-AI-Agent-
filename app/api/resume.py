"""
Resume upload and management API endpoints
"""
import uuid
from typing import List
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse

from app.models.schemas import ResumeUploadResponse, ResumeInfo
from app.models.data_models import Resume, session_storage
from app.services.file_processor import file_processor
from app.utils.validators import validate_file_upload, validate_resume_count, ValidationError

router = APIRouter(prefix="/api/resumes", tags=["resumes"])


@router.post("/upload", response_model=ResumeUploadResponse)
async def upload_resumes(files: List[UploadFile] = File(...)):
    """
    Upload multiple resume files (PDF/DOCX)
    
    Args:
        files: List of uploaded files
        
    Returns:
        ResumeUploadResponse: Upload response with resume data
    """
    try:
        # Validate file count
        validate_resume_count(len(files))
        
        uploaded_resumes = []
        failed_uploads = []
        
        for file in files:
            try:
                # Validate file
                validate_file_upload(file)
                
                # Save file
                file_path = await file_processor.save_uploaded_file(file)
                
                # Process resume
                resume_data = file_processor.process_resume_file(file_path)
                
                # Create Resume object
                resume_id = str(uuid.uuid4())
                resume = Resume(
                    resume_id=resume_id,
                    filename=resume_data['filename'],
                    content=resume_data['text'],
                    candidate_name=resume_data['candidate_name'],
                    email=resume_data['email'],
                    phone=resume_data['phone'],
                    file_size=resume_data['file_size']
                )
                
                # Store in session
                session_storage.resumes[resume_id] = resume
                
                # Cleanup file
                file_processor.cleanup_file(file_path)
                
                # Add to uploaded list
                uploaded_resumes.append({
                    "resume_id": resume_id,
                    "filename": resume_data['filename'],
                    "candidate_name": resume_data['candidate_name'],
                    "email": resume_data['email'],
                    "phone": resume_data['phone'],
                    "file_size": resume_data['file_size'],
                    "word_count": resume_data['word_count']
                })
                
            except Exception as e:
                failed_uploads.append({
                    "filename": file.filename,
                    "error": str(e)
                })
        
        # Prepare response
        success_count = len(uploaded_resumes)
        total_count = len(files)
        
        if success_count == 0:
            raise HTTPException(
                status_code=400,
                detail="Failed to upload any resumes. Please check file formats and try again."
            )
        
        message = f"Successfully uploaded {success_count} out of {total_count} resumes"
        if failed_uploads:
            message += f". {len(failed_uploads)} files failed to upload."
        
        return ResumeUploadResponse(
            success=True,
            message=message,
            uploaded_resumes=uploaded_resumes,
            total_count=success_count
        )
        
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload resumes: {str(e)}")


@router.get("/list")
async def list_uploaded_resumes():
    """
    List all uploaded resumes in current session
    
    Returns:
        dict: List of uploaded resumes
    """
    try:
        resume_list = []
        
        for resume in session_storage.resumes.values():
            resume_list.append({
                "resume_id": resume.resume_id,
                "filename": resume.filename,
                "candidate_name": resume.candidate_name,
                "email": resume.email,
                "phone": resume.phone,
                "file_size": resume.file_size,
                "upload_time": resume.upload_time.isoformat(),
                "word_count": len(resume.content.split())
            })
        
        return {
            "success": True,
            "message": f"Found {len(resume_list)} resumes",
            "resumes": resume_list,
            "total_count": len(resume_list)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list resumes: {str(e)}")


@router.get("/{resume_id}")
async def get_resume(resume_id: str):
    """
    Get specific resume by ID
    
    Args:
        resume_id: Resume ID
        
    Returns:
        dict: Resume data
    """
    try:
        if resume_id not in session_storage.resumes:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        resume = session_storage.resumes[resume_id]
        
        return {
            "success": True,
            "message": "Resume retrieved successfully",
            "resume": {
                "resume_id": resume.resume_id,
                "filename": resume.filename,
                "candidate_name": resume.candidate_name,
                "email": resume.email,
                "phone": resume.phone,
                "file_size": resume.file_size,
                "upload_time": resume.upload_time.isoformat(),
                "content": resume.content,
                "word_count": len(resume.content.split())
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get resume: {str(e)}")


@router.delete("/clear")
async def clear_all_resumes():
    """
    Clear all uploaded resumes from current session
    
    Returns:
        dict: Success response
    """
    try:
        count = len(session_storage.resumes)
        session_storage.resumes.clear()
        
        return {
            "success": True,
            "message": f"Cleared {count} resumes",
            "cleared_count": count
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear resumes: {str(e)}")


@router.delete("/{resume_id}")
async def delete_resume(resume_id: str):
    """
    Delete specific resume by ID
    
    Args:
        resume_id: Resume ID
        
    Returns:
        dict: Success response
    """
    try:
        if resume_id not in session_storage.resumes:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        resume = session_storage.resumes[resume_id]
        del session_storage.resumes[resume_id]
        
        return {
            "success": True,
            "message": f"Deleted resume: {resume.filename}",
            "deleted_resume_id": resume_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete resume: {str(e)}")


@router.get("/stats/summary")
async def get_resume_stats():
    """
    Get summary statistics for uploaded resumes
    
    Returns:
        dict: Resume statistics
    """
    try:
        resumes = list(session_storage.resumes.values())
        
        if not resumes:
            return {
                "success": True,
                "message": "No resumes uploaded",
                "stats": {
                    "total_count": 0,
                    "total_size": 0,
                    "average_size": 0,
                    "candidates_with_email": 0,
                    "candidates_with_phone": 0
                }
            }
        
        total_size = sum(resume.file_size for resume in resumes)
        candidates_with_email = sum(1 for resume in resumes if resume.email)
        candidates_with_phone = sum(1 for resume in resumes if resume.phone)
        
        stats = {
            "total_count": len(resumes),
            "total_size": total_size,
            "average_size": round(total_size / len(resumes), 2),
            "candidates_with_email": candidates_with_email,
            "candidates_with_phone": candidates_with_phone,
            "email_percentage": round((candidates_with_email / len(resumes)) * 100, 2),
            "phone_percentage": round((candidates_with_phone / len(resumes)) * 100, 2)
        }
        
        return {
            "success": True,
            "message": f"Statistics for {len(resumes)} resumes",
            "stats": stats
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get resume statistics: {str(e)}")
