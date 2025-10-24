"""
Shared dependencies for the application
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional

from app.core.config import settings

# Security scheme
security = HTTPBearer(auto_error=False)


def get_settings():
    """Get application settings"""
    return settings


def verify_api_key(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    """
    Verify API key (optional authentication)
    
    Args:
        credentials: HTTP authorization credentials
        
    Returns:
        bool: True if valid or no auth required
    """
    # For now, we'll allow access without authentication
    # In production, implement proper API key validation
    return True


def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    """
    Get current user (placeholder for future authentication)
    
    Args:
        credentials: HTTP authorization credentials
        
    Returns:
        dict: User information
    """
    # Placeholder for user authentication
    return {
        "user_id": "anonymous",
        "username": "anonymous",
        "is_authenticated": False
    }
