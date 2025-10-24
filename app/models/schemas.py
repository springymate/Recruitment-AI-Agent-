"""
Pydantic models for request/response validation
"""
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator
from datetime import datetime


class JDGenerateRequest(BaseModel):
    """Request model for generating job descriptions"""
    job_title: str = Field(..., min_length=1, max_length=200, description="Job title")
    experience_years: int = Field(..., ge=0, le=50, description="Required experience in years")
    skills: List[str] = Field(..., min_items=1, description="Required skills")
    company: str = Field(..., min_length=1, max_length=200, description="Company name")
    employment_type: str = Field(..., description="Employment type")
    industry: str = Field(..., min_length=1, max_length=100, description="Industry")
    location: str = Field(..., min_length=1, max_length=100, description="Job location")
    salary_range: Optional[str] = Field(None, description="Salary range")
    benefits: Optional[List[str]] = Field(None, description="Company benefits")
    
    @validator('employment_type')
    def validate_employment_type(cls, v):
        allowed_types = ['full-time', 'part-time', 'contract', 'internship', 'remote', 'hybrid']
        if v.lower() not in allowed_types:
            raise ValueError(f'Employment type must be one of: {", ".join(allowed_types)}')
        return v.lower()


class JDUploadResponse(BaseModel):
    """Response model for JD upload"""
    success: bool
    message: str
    jd_id: Optional[str] = None
    jd_text: Optional[str] = None
    filename: Optional[str] = None


class ResumeUploadResponse(BaseModel):
    """Response model for resume upload"""
    success: bool
    message: str
    uploaded_resumes: List[Dict[str, Any]] = []
    total_count: int = 0


class ResumeInfo(BaseModel):
    """Model for resume information"""
    resume_id: str
    filename: str
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    upload_time: datetime
    file_size: int


class MatchResult(BaseModel):
    """Model for resume-JD matching results"""
    resume_id: str
    candidate_name: str
    filename: str
    match_score: int = Field(..., ge=0, le=100, description="Match score out of 100")
    missing_skills: List[str] = Field(default_factory=list, description="Skills missing from resume")
    strengths: List[str] = Field(default_factory=list, description="Candidate strengths")
    weaknesses: List[str] = Field(default_factory=list, description="Areas for improvement")
    overall_remarks: str = Field(..., description="Overall assessment remarks")
    email_type: str = Field(..., description="Type of email to send (interview/rejection)")
    email_content: str = Field(..., description="Generated email content")
    rank: int = Field(..., description="Ranking among all candidates")


class AnalysisRequest(BaseModel):
    """Request model for candidate analysis"""
    jd_id: str = Field(..., description="Job description ID")
    resume_ids: List[str] = Field(..., min_items=1, description="List of resume IDs to analyze")


class AnalysisResponse(BaseModel):
    """Response model for candidate analysis"""
    success: bool
    message: str
    session_id: Optional[str] = None
    total_candidates: int = 0
    results: List[MatchResult] = []
    top_candidate: Optional[MatchResult] = None
    analysis_time: Optional[datetime] = None


class EmailResponse(BaseModel):
    """Response model for email generation"""
    success: bool
    message: str
    email_type: str
    email_content: str
    candidate_name: str


class CSVExportResponse(BaseModel):
    """Response model for CSV export"""
    success: bool
    message: str
    filename: Optional[str] = None
    download_url: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response model"""
    status: str
    message: str
    timestamp: datetime
    version: str


class ErrorResponse(BaseModel):
    """Error response model"""
    success: bool = False
    error: str
    detail: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
