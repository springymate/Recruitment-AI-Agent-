"""
Input validation functions
"""
import os
from typing import List, Optional
from fastapi import UploadFile, HTTPException
from app.models.schemas import JDGenerateRequest


class ValidationError(Exception):
    """Custom validation error"""
    pass


class InvalidFileTypeError(ValidationError):
    """Raised when file type is invalid"""
    pass


class FileSizeLimitError(ValidationError):
    """Raised when file size exceeds limit"""
    pass


class TooManyResumesError(ValidationError):
    """Raised when too many resumes are uploaded"""
    pass


class InvalidJDParamsError(ValidationError):
    """Raised when JD parameters are invalid"""
    pass


def validate_file_size(file: UploadFile, max_size_mb: int = 5) -> bool:
    """
    Validate file size
    
    Args:
        file: UploadFile object
        max_size_mb: Maximum file size in MB
        
    Returns:
        bool: True if valid
        
    Raises:
        FileSizeLimitError: If file size exceeds limit
    """
    max_size_bytes = max_size_mb * 1024 * 1024
    
    # Get file size
    file.file.seek(0, 2)  # Seek to end
    file_size = file.file.tell()
    file.file.seek(0)  # Reset to beginning
    
    if file_size > max_size_bytes:
        raise FileSizeLimitError(
            f"File '{file.filename}' is too large. "
            f"Maximum size allowed is {max_size_mb}MB, but file is {file_size / (1024*1024):.2f}MB"
        )
    
    return True


def validate_file_extension(filename: str, allowed_extensions: List[str] = None) -> bool:
    """
    Validate file extension
    
    Args:
        filename: Name of the file
        allowed_extensions: List of allowed extensions (default: pdf, doc, docx)
        
    Returns:
        bool: True if valid
        
    Raises:
        InvalidFileTypeError: If file type is not allowed
    """
    if allowed_extensions is None:
        allowed_extensions = ['pdf', 'doc', 'docx']
    
    if not filename:
        raise InvalidFileTypeError("Filename cannot be empty")
    
    # Get file extension
    file_extension = filename.lower().split('.')[-1] if '.' in filename else ''
    
    if file_extension not in allowed_extensions:
        allowed_types_str = ', '.join(allowed_extensions)
        raise InvalidFileTypeError(
            f"File type '.{file_extension}' is not allowed. "
            f"Allowed types: {allowed_types_str}"
        )
    
    return True


def validate_resume_count(count: int, max_count: int = 10) -> bool:
    """
    Validate number of resumes
    
    Args:
        count: Number of resumes
        max_count: Maximum allowed count
        
    Returns:
        bool: True if valid
        
    Raises:
        TooManyResumesError: If count exceeds limit
    """
    if count > max_count:
        raise TooManyResumesError(
            f"Too many resumes uploaded. Maximum allowed is {max_count}, "
            f"but {count} were provided"
        )
    
    if count <= 0:
        raise TooManyResumesError("At least one resume must be uploaded")
    
    return True


def validate_jd_params(params: JDGenerateRequest) -> bool:
    """
    Validate job description generation parameters
    
    Args:
        params: JDGenerateRequest object
        
    Returns:
        bool: True if valid
        
    Raises:
        InvalidJDParamsError: If parameters are invalid
    """
    # Check required fields
    if not params.job_title.strip():
        raise InvalidJDParamsError("Job title cannot be empty")
    
    if not params.company.strip():
        raise InvalidJDParamsError("Company name cannot be empty")
    
    if not params.skills:
        raise InvalidJDParamsError("At least one skill must be specified")
    
    if not params.location.strip():
        raise InvalidJDParamsError("Location cannot be empty")
    
    if not params.industry.strip():
        raise InvalidJDParamsError("Industry cannot be empty")
    
    # Validate skills
    for skill in params.skills:
        if not skill.strip():
            raise InvalidJDParamsError("Skills cannot be empty strings")
    
    # Validate experience
    if params.experience_years < 0:
        raise InvalidJDParamsError("Experience years cannot be negative")
    
    return True


def validate_file_upload(file: UploadFile, max_size_mb: int = 5) -> bool:
    """
    Comprehensive file upload validation
    
    Args:
        file: UploadFile object
        max_size_mb: Maximum file size in MB
        
    Returns:
        bool: True if valid
        
    Raises:
        ValidationError: If validation fails
    """
    try:
        # Validate file type
        validate_file_extension(file.filename)
        
        # Validate file size
        validate_file_size(file, max_size_mb)
        
        return True
        
    except (InvalidFileTypeError, FileSizeLimitError) as e:
        raise ValidationError(str(e))


def validate_directory_path(path: str) -> bool:
    """
    Validate directory path exists and is writable
    
    Args:
        path: Directory path
        
    Returns:
        bool: True if valid
        
    Raises:
        ValidationError: If path is invalid
    """
    if not os.path.exists(path):
        try:
            os.makedirs(path, exist_ok=True)
        except OSError as e:
            raise ValidationError(f"Cannot create directory {path}: {str(e)}")
    
    if not os.path.isdir(path):
        raise ValidationError(f"Path {path} is not a directory")
    
    if not os.access(path, os.W_OK):
        raise ValidationError(f"Directory {path} is not writable")
    
    return True


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename for safe storage
    
    Args:
        filename: Original filename
        
    Returns:
        str: Sanitized filename
    """
    import re
    
    # Remove or replace dangerous characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    
    # Remove leading/trailing spaces and dots
    filename = filename.strip(' .')
    
    # Ensure filename is not empty
    if not filename:
        filename = "unnamed_file"
    
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255-len(ext)] + ext
    
    return filename
