"""
Internal data structures for the application
"""
from typing import Dict, List, Optional, Any
from datetime import datetime
from dataclasses import dataclass, field


@dataclass
class JobDescription:
    """Internal model for job description data"""
    jd_id: str
    title: str
    content: str
    filename: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    source: str = "manual"  # "upload", "manual", "generated"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Resume:
    """Internal model for resume data"""
    resume_id: str
    filename: str
    content: str
    candidate_name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    skills: List[str] = field(default_factory=list)
    experience_years: Optional[int] = None
    education: Optional[str] = None
    upload_time: datetime = field(default_factory=datetime.now)
    file_size: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MatchingSession:
    """Internal model for matching session data"""
    session_id: str
    jd_id: str
    resume_ids: List[str]
    results: List[Dict[str, Any]] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    status: str = "pending"  # "pending", "processing", "completed", "failed"
    error_message: Optional[str] = None


@dataclass
class AIResponse:
    """Internal model for AI service responses"""
    success: bool
    content: str
    model_used: str
    tokens_used: Optional[int] = None
    processing_time: Optional[float] = None
    error_message: Optional[str] = None


@dataclass
class FileUploadInfo:
    """Internal model for file upload information"""
    filename: str
    file_size: int
    file_type: str
    upload_path: str
    processed: bool = False
    error_message: Optional[str] = None


# Global storage for session data with persistent storage
class SessionStorage:
    """Storage for session data with automatic disk persistence"""
    
    def __init__(self):
        self.job_descriptions: Dict[str, JobDescription] = {}
        self.resumes: Dict[str, Resume] = {}
        self.matching_sessions: Dict[str, MatchingSession] = {}
        
        # Import persistent storage
        try:
            from app.services.session_storage import persistent_storage
            self.persistent_storage = persistent_storage
            self._load_sessions_from_disk()
        except Exception as e:
            print(f"Warning: Could not initialize persistent storage: {e}")
            self.persistent_storage = None
    
    def _load_sessions_from_disk(self):
        """Load all sessions from disk on startup"""
        if not self.persistent_storage:
            return
        
        try:
            sessions = self.persistent_storage.list_all_sessions()
            for session_info in sessions:
                session_id = session_info['session_id']
                session_data = self.persistent_storage.load_session(session_id)
                
                if session_data:
                    # Reconstruct MatchingSession object
                    from datetime import datetime
                    session = MatchingSession(
                        session_id=session_data['session_id'],
                        jd_id=session_data['jd_id'],
                        resume_ids=session_data.get('resume_ids', []),
                        results=session_data.get('results', []),
                        status=session_data.get('status', 'pending'),
                        error_message=session_data.get('error_message')
                    )
                    
                    if session_data.get('created_at'):
                        try:
                            session.created_at = datetime.fromisoformat(session_data['created_at'])
                        except:
                            pass
                    
                    if session_data.get('completed_at'):
                        try:
                            session.completed_at = datetime.fromisoformat(session_data['completed_at'])
                        except:
                            pass
                    
                    self.matching_sessions[session_id] = session
            
            if sessions:
                print(f"✓ Loaded {len(sessions)} sessions from disk")
        except Exception as e:
            print(f"Warning: Could not load sessions from disk: {e}")
    
    def save_matching_session(self, session: MatchingSession):
        """Save matching session to memory and disk"""
        # Save to memory
        self.matching_sessions[session.session_id] = session
        
        # Save to disk
        if self.persistent_storage:
            session_data = {
                'session_id': session.session_id,
                'jd_id': session.jd_id,
                'resume_ids': session.resume_ids,
                'status': session.status,
                'results': session.results,
                'error_message': session.error_message,
                'created_at': session.created_at.isoformat() if session.created_at else None,
                'completed_at': session.completed_at.isoformat() if session.completed_at else None
            }
            self.persistent_storage.save_session(session.session_id, session_data)
    
    def get_matching_session(self, session_id: str) -> Optional[MatchingSession]:
        """Get matching session from memory or disk"""
        # Check memory first
        if session_id in self.matching_sessions:
            return self.matching_sessions[session_id]
        
        # Try loading from disk
        if self.persistent_storage:
            session_data = self.persistent_storage.load_session(session_id)
            if session_data:
                from datetime import datetime
                session = MatchingSession(
                    session_id=session_data['session_id'],
                    jd_id=session_data['jd_id'],
                    resume_ids=session_data.get('resume_ids', []),
                    results=session_data.get('results', []),
                    status=session_data.get('status', 'pending'),
                    error_message=session_data.get('error_message')
                )
                
                if session_data.get('created_at'):
                    try:
                        session.created_at = datetime.fromisoformat(session_data['created_at'])
                    except:
                        pass
                
                if session_data.get('completed_at'):
                    try:
                        session.completed_at = datetime.fromisoformat(session_data['completed_at'])
                    except:
                        pass
                
                # Cache in memory
                self.matching_sessions[session_id] = session
                return session
        
        return None
    
    def clear_all(self):
        """Clear all session data"""
        self.job_descriptions.clear()
        self.resumes.clear()
        self.matching_sessions.clear()
    
    def get_jd_count(self) -> int:
        """Get count of job descriptions"""
        return len(self.job_descriptions)
    
    def get_resume_count(self) -> int:
        """Get count of resumes"""
        return len(self.resumes)
    
    def get_session_count(self) -> int:
        """Get count of matching sessions"""
        return len(self.matching_sessions)


# Global instance
session_storage = SessionStorage()
