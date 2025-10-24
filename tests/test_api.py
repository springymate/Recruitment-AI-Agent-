"""
Tests for API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch, AsyncMock
from app.main import app
from app.models.data_models import session_storage


class TestAPI:
    """Test cases for API endpoints"""
    
    def setup_method(self):
        """Setup test environment"""
        self.client = TestClient(app)
        # Clear session storage before each test
        session_storage.clear_all()
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert "Recruitment AI Agent is running" in data["message"]
        assert "version" in data
    
    def test_root_endpoint(self):
        """Test root endpoint returns HTML"""
        response = self.client.get("/")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    
    def test_results_endpoint(self):
        """Test results endpoint returns HTML"""
        response = self.client.get("/results")
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    
    @patch('app.api.job_description.file_processor')
    def test_upload_jd_file_success(self, mock_processor):
        """Test successful JD file upload"""
        # Mock file processor
        mock_processor.save_uploaded_file = AsyncMock(return_value="/tmp/test.pdf")
        mock_processor.extract_text_from_file.return_value = "Sample job description text"
        mock_processor.cleanup_file.return_value = True
        
        # Create test file
        files = {"file": ("test.pdf", b"fake pdf content", "application/pdf")}
        
        response = self.client.post("/api/jd/upload", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "jd_id" in data
        assert data["jd_text"] == "Sample job description text"
    
    def test_upload_jd_file_no_file(self):
        """Test JD upload without file"""
        response = self.client.post("/api/jd/upload")
        assert response.status_code == 422  # Validation error
    
    def test_manual_jd_submission_success(self):
        """Test successful manual JD submission"""
        jd_data = {"jd_text": "Sample job description text for testing"}
        
        response = self.client.post("/api/jd/manual", json=jd_data)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "jd_id" in data
        assert data["jd_text"] == "Sample job description text for testing"
    
    def test_manual_jd_submission_empty(self):
        """Test manual JD submission with empty text"""
        jd_data = {"jd_text": ""}
        
        response = self.client.post("/api/jd/manual", json=jd_data)
        
        assert response.status_code == 400
        data = response.json()
        assert data["detail"] == "Job description text must be at least 50 characters long"
    
    @patch('app.api.job_description.jd_generator')
    def test_generate_jd_success(self, mock_generator):
        """Test successful JD generation"""
        # Mock JD generator
        mock_generator.generate_job_description = AsyncMock(return_value="Generated job description")
        
        jd_params = {
            "job_title": "Python Developer",
            "experience_years": 3,
            "skills": ["Python", "Django", "React"],
            "company": "Test Company",
            "employment_type": "full-time",
            "industry": "Technology",
            "location": "Remote"
        }
        
        response = self.client.post("/api/jd/generate", json=jd_params)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert "jd_id" in data
        assert data["jd_text"] == "Generated job description"
    
    def test_generate_jd_invalid_params(self):
        """Test JD generation with invalid parameters"""
        jd_params = {
            "job_title": "",  # Empty title
            "experience_years": 3,
            "skills": ["Python"],
            "company": "Test Company",
            "employment_type": "full-time",
            "industry": "Technology",
            "location": "Remote"
        }
        
        response = self.client.post("/api/jd/generate", json=jd_params)
        
        assert response.status_code == 400
    
    def test_get_current_jd_empty(self):
        """Test getting current JD when none exists"""
        response = self.client.get("/api/jd/current")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["jd"] is None
    
    def test_get_current_jd_exists(self):
        """Test getting current JD when one exists"""
        # Add a JD to session storage
        from app.models.data_models import JobDescription
        from datetime import datetime
        
        jd = JobDescription(
            jd_id="test-jd-1",
            title="Test JD",
            content="Test content",
            source="test"
        )
        session_storage.job_descriptions["test-jd-1"] = jd
        
        response = self.client.get("/api/jd/current")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["jd"]["jd_id"] == "test-jd-1"
        assert data["jd"]["title"] == "Test JD"
    
    def test_list_job_descriptions(self):
        """Test listing job descriptions"""
        # Add some JDs to session storage
        from app.models.data_models import JobDescription
        
        jd1 = JobDescription(jd_id="test-jd-1", title="JD 1", content="Content 1", source="test")
        jd2 = JobDescription(jd_id="test-jd-2", title="JD 2", content="Content 2", source="test")
        
        session_storage.job_descriptions["test-jd-1"] = jd1
        session_storage.job_descriptions["test-jd-2"] = jd2
        
        response = self.client.get("/api/jd/list")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["total_count"] == 2
        assert len(data["job_descriptions"]) == 2
    
    def test_clear_job_descriptions(self):
        """Test clearing job descriptions"""
        # Add a JD to session storage
        from app.models.data_models import JobDescription
        
        jd = JobDescription(jd_id="test-jd-1", title="Test JD", content="Test content", source="test")
        session_storage.job_descriptions["test-jd-1"] = jd
        
        response = self.client.delete("/api/jd/clear")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["cleared_count"] == 1
        assert len(session_storage.job_descriptions) == 0
    
    def test_get_job_description_by_id(self):
        """Test getting JD by ID"""
        # Add a JD to session storage
        from app.models.data_models import JobDescription
        
        jd = JobDescription(jd_id="test-jd-1", title="Test JD", content="Test content", source="test")
        session_storage.job_descriptions["test-jd-1"] = jd
        
        response = self.client.get("/api/jd/test-jd-1")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["jd"]["jd_id"] == "test-jd-1"
    
    def test_get_job_description_not_found(self):
        """Test getting non-existent JD"""
        response = self.client.get("/api/jd/nonexistent-id")
        
        assert response.status_code == 404
        data = response.json()
        assert data["detail"] == "Job description not found"
    
    @patch('app.api.resume.file_processor')
    def test_upload_resumes_success(self, mock_processor):
        """Test successful resume upload"""
        # Mock file processor
        mock_processor.save_uploaded_file = AsyncMock(return_value="/tmp/test.pdf")
        mock_processor.process_resume_file.return_value = {
            'text': 'Sample resume text',
            'candidate_name': 'John Doe',
            'email': 'john@example.com',
            'phone': '123-456-7890',
            'filename': 'resume.pdf',
            'file_size': 1024,
            'word_count': 3
        }
        mock_processor.cleanup_file.return_value = True
        
        # Create test files
        files = [
            ("files", ("resume1.pdf", b"fake pdf content", "application/pdf")),
            ("files", ("resume2.pdf", b"fake pdf content", "application/pdf"))
        ]
        
        response = self.client.post("/api/resumes/upload", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["total_count"] == 2
        assert len(data["uploaded_resumes"]) == 2
    
    def test_upload_resumes_no_files(self):
        """Test resume upload without files"""
        response = self.client.post("/api/resumes/upload")
        assert response.status_code == 422  # Validation error
    
    def test_list_resumes_empty(self):
        """Test listing resumes when none exist"""
        response = self.client.get("/api/resumes/list")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["total_count"] == 0
        assert len(data["resumes"]) == 0
    
    def test_clear_resumes(self):
        """Test clearing resumes"""
        # Add a resume to session storage
        from app.models.data_models import Resume
        
        resume = Resume(
            resume_id="test-resume-1",
            filename="test_resume.pdf",
            content="Test content"
        )
        session_storage.resumes["test-resume-1"] = resume
        
        response = self.client.delete("/api/resumes/clear")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["cleared_count"] == 1
        assert len(session_storage.resumes) == 0
    
    def test_get_resume_stats_empty(self):
        """Test getting resume stats when none exist"""
        response = self.client.get("/api/resumes/stats/summary")
        
        assert response.status_code == 200
        data = response.json()
        assert data["success"] == True
        assert data["stats"]["total_count"] == 0
