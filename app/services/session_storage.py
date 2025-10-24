"""
Persistent session storage service
Stores sessions to disk so they survive server restarts
"""
import json
import os
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)


class PersistentSessionStorage:
    """File-based session storage that persists across server restarts"""
    
    def __init__(self, storage_dir: str = "session_data"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        logger.info(f"Session storage initialized at: {self.storage_dir}")
    
    def save_session(self, session_id: str, session_data: Dict[str, Any]) -> bool:
        """Save session to disk"""
        try:
            filepath = self.storage_dir / f"{session_id}.json"
            
            # Prepare data for JSON serialization
            save_data = {
                'session_id': session_id,
                'jd_id': session_data.get('jd_id'),
                'resume_ids': session_data.get('resume_ids', []),
                'status': session_data.get('status'),
                'results': session_data.get('results', []),
                'error_message': session_data.get('error_message'),
                'created_at': session_data.get('created_at'),
                'completed_at': session_data.get('completed_at'),
                'saved_at': datetime.now().isoformat(),
                'expires_at': (datetime.now() + timedelta(hours=24)).isoformat()
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, indent=2, default=str)
            
            logger.info(f"Session saved to disk: {session_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save session {session_id}: {str(e)}")
            return False
    
    def load_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Load session from disk"""
        try:
            filepath = self.storage_dir / f"{session_id}.json"
            
            if not filepath.exists():
                logger.warning(f"Session file not found: {session_id}")
                return None
            
            with open(filepath, 'r', encoding='utf-8') as f:
                session_data = json.load(f)
            
            # Check if expired
            expires_at = datetime.fromisoformat(session_data['expires_at'])
            if datetime.now() > expires_at:
                logger.info(f"Session expired: {session_id}")
                self.delete_session(session_id)
                return None
            
            logger.info(f"Session loaded from disk: {session_id}")
            return session_data
            
        except Exception as e:
            logger.error(f"Failed to load session {session_id}: {str(e)}")
            return None
    
    def delete_session(self, session_id: str) -> bool:
        """Delete session from disk"""
        try:
            filepath = self.storage_dir / f"{session_id}.json"
            if filepath.exists():
                filepath.unlink()
                logger.info(f"Session deleted: {session_id}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete session {session_id}: {str(e)}")
            return False
    
    def list_all_sessions(self) -> list:
        """List all stored sessions"""
        sessions = []
        try:
            for filepath in self.storage_dir.glob("*.json"):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        session = json.load(f)
                    
                    # Check if expired
                    expires_at = datetime.fromisoformat(session['expires_at'])
                    if datetime.now() > expires_at:
                        filepath.unlink()
                        continue
                    
                    sessions.append({
                        'session_id': session['session_id'],
                        'status': session['status'],
                        'created_at': session['created_at'],
                        'results_count': len(session.get('results', []))
                    })
                except Exception as e:
                    logger.error(f"Error reading session file {filepath}: {str(e)}")
                    continue
            
            logger.info(f"Found {len(sessions)} active sessions")
            return sessions
            
        except Exception as e:
            logger.error(f"Failed to list sessions: {str(e)}")
            return []
    
    def cleanup_expired_sessions(self) -> int:
        """Remove expired sessions"""
        count = 0
        try:
            for filepath in self.storage_dir.glob("*.json"):
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        session = json.load(f)
                    
                    expires_at = datetime.fromisoformat(session['expires_at'])
                    if datetime.now() > expires_at:
                        filepath.unlink()
                        count += 1
                except Exception:
                    continue
            
            if count > 0:
                logger.info(f"Cleaned up {count} expired sessions")
            return count
            
        except Exception as e:
            logger.error(f"Failed to cleanup sessions: {str(e)}")
            return 0


# Global instance
persistent_storage = PersistentSessionStorage()


