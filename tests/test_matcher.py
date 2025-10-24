"""
Tests for matcher service
"""
import pytest
from unittest.mock import Mock, patch, AsyncMock
from app.services.matcher import Matcher
from app.models.data_models import Resume, JobDescription
from app.models.schemas import MatchResult


class TestMatcher:
    """Test cases for Matcher"""
    
    def setup_method(self):
        """Setup test environment"""
        self.matcher = Matcher()
        
        # Create test data
        self.test_resume = Resume(
            resume_id="test-resume-1",
            filename="test_resume.pdf",
            content="Python developer with 5 years experience in web development",
            candidate_name="John Doe",
            email="john@example.com"
        )
        
        self.test_jd = JobDescription(
            jd_id="test-jd-1",
            title="Senior Python Developer",
            content="Looking for a Python developer with 3+ years experience in web development and Django framework",
            source="test"
        )
    
    def test_extract_skills_from_text(self):
        """Test skills extraction from text"""
        text = "I have experience with Python, JavaScript, React, and AWS"
        skills = self.matcher.extract_skills_from_text(text)
        
        # Should extract some skills
        assert len(skills) > 0
        assert any('python' in skill.lower() for skill in skills)
    
    def test_identify_missing_skills(self):
        """Test identifying missing skills"""
        resume_skills = ['python', 'javascript', 'html']
        jd_skills = ['python', 'javascript', 'react', 'aws']
        
        missing = self.matcher.identify_missing_skills(resume_skills, jd_skills)
        
        assert 'react' in missing
        assert 'aws' in missing
        assert 'python' not in missing
        assert 'javascript' not in missing
    
    def test_rank_candidates(self):
        """Test candidate ranking"""
        results = [
            MatchResult(
                resume_id="1",
                candidate_name="John",
                filename="john.pdf",
                match_score=85,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Good candidate",
                email_type="interview",
                email_content="Interview email",
                rank=0
            ),
            MatchResult(
                resume_id="2",
                candidate_name="Jane",
                filename="jane.pdf",
                match_score=92,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Excellent candidate",
                email_type="interview",
                email_content="Interview email",
                rank=0
            ),
            MatchResult(
                resume_id="3",
                candidate_name="Bob",
                filename="bob.pdf",
                match_score=65,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Average candidate",
                email_type="rejection",
                email_content="Rejection email",
                rank=0
            )
        ]
        
        ranked = self.matcher.rank_candidates(results)
        
        # Should be sorted by score (descending)
        assert ranked[0].match_score == 92
        assert ranked[1].match_score == 85
        assert ranked[2].match_score == 65
        
        # Ranks should be assigned correctly
        assert ranked[0].rank == 1
        assert ranked[1].rank == 2
        assert ranked[2].rank == 3
    
    def test_get_top_candidate(self):
        """Test getting top candidate"""
        results = [
            MatchResult(
                resume_id="1",
                candidate_name="John",
                filename="john.pdf",
                match_score=85,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Good candidate",
                email_type="interview",
                email_content="Interview email",
                rank=2
            ),
            MatchResult(
                resume_id="2",
                candidate_name="Jane",
                filename="jane.pdf",
                match_score=92,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Excellent candidate",
                email_type="interview",
                email_content="Interview email",
                rank=1
            )
        ]
        
        top_candidate = self.matcher.get_top_candidate(results)
        
        assert top_candidate is not None
        assert top_candidate.candidate_name == "Jane"
        assert top_candidate.match_score == 92
    
    def test_get_top_candidate_empty(self):
        """Test getting top candidate from empty list"""
        results = []
        top_candidate = self.matcher.get_top_candidate(results)
        assert top_candidate is None
    
    def test_get_candidates_by_score_range(self):
        """Test filtering candidates by score range"""
        results = [
            MatchResult(
                resume_id="1",
                candidate_name="John",
                filename="john.pdf",
                match_score=85,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Good candidate",
                email_type="interview",
                email_content="Interview email",
                rank=1
            ),
            MatchResult(
                resume_id="2",
                candidate_name="Jane",
                filename="jane.pdf",
                match_score=92,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Excellent candidate",
                email_type="interview",
                email_content="Interview email",
                rank=2
            ),
            MatchResult(
                resume_id="3",
                candidate_name="Bob",
                filename="bob.pdf",
                match_score=65,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Average candidate",
                email_type="rejection",
                email_content="Rejection email",
                rank=3
            )
        ]
        
        # Filter for high scores (80-100)
        high_scores = self.matcher.get_candidates_by_score_range(results, 80, 100)
        assert len(high_scores) == 2
        assert all(80 <= r.match_score <= 100 for r in high_scores)
        
        # Filter for medium scores (60-80)
        medium_scores = self.matcher.get_candidates_by_score_range(results, 60, 80)
        assert len(medium_scores) == 1
        assert all(60 <= r.match_score <= 80 for r in medium_scores)
    
    def test_generate_summary_stats(self):
        """Test generating summary statistics"""
        results = [
            MatchResult(
                resume_id="1",
                candidate_name="John",
                filename="john.pdf",
                match_score=85,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Good candidate",
                email_type="interview",
                email_content="Interview email",
                rank=1
            ),
            MatchResult(
                resume_id="2",
                candidate_name="Jane",
                filename="jane.pdf",
                match_score=92,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Excellent candidate",
                email_type="interview",
                email_content="Interview email",
                rank=2
            ),
            MatchResult(
                resume_id="3",
                candidate_name="Bob",
                filename="bob.pdf",
                match_score=65,
                missing_skills=[],
                strengths=[],
                weaknesses=[],
                overall_remarks="Average candidate",
                email_type="rejection",
                email_content="Rejection email",
                rank=3
            )
        ]
        
        stats = self.matcher.generate_summary_stats(results)
        
        assert stats['total_candidates'] == 3
        assert stats['average_score'] == 80.67  # (85 + 92 + 65) / 3
        assert stats['highest_score'] == 92
        assert stats['lowest_score'] == 65
        assert stats['interview_candidates'] == 2
        assert stats['rejection_candidates'] == 1
        assert stats['top_candidate'] == "John"  # First in list
    
    def test_generate_summary_stats_empty(self):
        """Test generating summary stats for empty results"""
        stats = self.matcher.generate_summary_stats([])
        assert stats == {}
    
    def test_calculate_match_score(self):
        """Test basic match score calculation"""
        resume_text = "Python developer with 5 years experience in Django and React"
        jd_text = "Looking for Python developer with 3+ years experience in Django"
        
        score = self.matcher.calculate_match_score(resume_text, jd_text)
        
        assert 0 <= score <= 100
        assert isinstance(score, int)
    
    def test_calculate_match_score_empty(self):
        """Test match score calculation with empty text"""
        score = self.matcher.calculate_match_score("", "")
        assert score == 0
    
    @pytest.mark.asyncio
    async def test_generate_candidate_remarks(self):
        """Test generating candidate remarks"""
        resume_text = "Python developer with 5 years experience"
        jd_text = "Looking for Python developer with 3+ years experience"
        score = 85
        
        with patch.object(self.matcher.ai_service, 'call_gpt') as mock_call:
            mock_response = Mock()
            mock_response.success = True
            mock_response.content = "Strong Python skills and relevant experience."
            mock_call.return_value = mock_response
            
            remarks = await self.matcher.generate_candidate_remarks(resume_text, jd_text, score)
            
            assert remarks == "Strong Python skills and relevant experience."
            mock_call.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_candidate_remarks_failure(self):
        """Test generating candidate remarks when AI fails"""
        resume_text = "Python developer with 5 years experience"
        jd_text = "Looking for Python developer with 3+ years experience"
        score = 85
        
        with patch.object(self.matcher.ai_service, 'call_gpt') as mock_call:
            mock_response = Mock()
            mock_response.success = False
            mock_call.return_value = mock_response
            
            remarks = await self.matcher.generate_candidate_remarks(resume_text, jd_text, score)
            
            assert f"Candidate shows a {score}% match" in remarks
