"""
Resume-JD matching service
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

from app.services.ai_service import ai_service
from app.models.data_models import Resume, JobDescription
from app.models.schemas import MatchResult
from app.utils.text_processor import extract_skills_from_text, extract_experience_years


class Matcher:
    """Service for matching resumes to job descriptions"""
    
    def __init__(self):
        self.ai_service = ai_service
    
    async def match_resume_to_jd(self, resume: Resume, jd: JobDescription) -> MatchResult:
        """
        Match a single resume to job description
        
        Args:
            resume: Resume object
            jd: JobDescription object
            
        Returns:
            MatchResult: Matching results
            
        Raises:
            Exception: If matching fails
        """
        try:
            # Use AI to analyze the match
            analysis = await self.ai_service.analyze_resume_match(
                resume_text=resume.content,
                jd_text=jd.content
            )
            
            # Extract candidate name if not available
            candidate_name = resume.candidate_name
            if not candidate_name or candidate_name == "Unknown":
                candidate_name = await self.ai_service.extract_candidate_name(resume.content)
            
            # Generate email based on match score
            email_type = "interview" if analysis.get('match_score', 0) >= 70 else "rejection"
            
            email_context = {
                'candidate_name': candidate_name,
                'job_title': jd.title,
                'company': jd.metadata.get('company', 'Our Company'),
                'skills': analysis.get('strengths', [])[:3],  # Top 3 strengths
                'match_score': analysis.get('match_score', 0),
                'reason': f"Match score of {analysis.get('match_score', 0)}%"
            }
            
            email_content = await self.ai_service.generate_email(email_type, email_context)
            
            # Create match result
            match_result = MatchResult(
                resume_id=resume.resume_id,
                candidate_name=candidate_name,
                filename=resume.filename,
                match_score=analysis.get('match_score', 0),
                missing_skills=analysis.get('missing_skills', []),
                strengths=analysis.get('strengths', []),
                weaknesses=analysis.get('weaknesses', []),
                overall_remarks=analysis.get('overall_remarks', 'No remarks available'),
                email_type=email_type,
                email_content=email_content,
                rank=0  # Will be set after ranking
            )
            
            return match_result
            
        except Exception as e:
            raise Exception(f"Failed to match resume to JD: {str(e)}")
    
    def calculate_match_score(self, resume_text: str, jd_text: str) -> int:
        """
        Calculate basic match score (fallback method)
        
        Args:
            resume_text: Resume text content
            jd_text: Job description text content
            
        Returns:
            int: Match score (0-100)
        """
        try:
            # Extract skills from both texts
            resume_skills = set(extract_skills_from_text(resume_text))
            jd_skills = set(extract_skills_from_text(jd_text))
            
            # Calculate skill overlap
            if not jd_skills:
                return 0
            
            skill_overlap = len(resume_skills.intersection(jd_skills))
            skill_score = (skill_overlap / len(jd_skills)) * 40  # 40% weight
            
            # Calculate experience match
            resume_exp = extract_experience_years(resume_text)
            jd_exp = extract_experience_years(jd_text)
            
            if jd_exp and resume_exp:
                if resume_exp >= jd_exp:
                    exp_score = 30  # 30% weight
                else:
                    exp_score = (resume_exp / jd_exp) * 30
            else:
                exp_score = 15  # Partial credit if we can't determine
            
            # Basic keyword matching (20% weight)
            resume_words = set(resume_text.lower().split())
            jd_words = set(jd_text.lower().split())
            
            keyword_overlap = len(resume_words.intersection(jd_words))
            keyword_score = min(20, (keyword_overlap / 100) * 20)
            
            # Overall context (10% weight)
            context_score = 10  # Default context score
            
            total_score = skill_score + exp_score + keyword_score + context_score
            
            return min(100, max(0, int(total_score)))
            
        except Exception as e:
            print(f"Error calculating match score: {str(e)}")
            return 0
    
    def extract_skills_from_text(self, text: str) -> List[str]:
        """
        Extract skills from text
        
        Args:
            text: Input text
            
        Returns:
            List[str]: List of skills
        """
        return extract_skills_from_text(text)
    
    def identify_missing_skills(self, resume_skills: List[str], jd_skills: List[str]) -> List[str]:
        """
        Identify skills missing from resume
        
        Args:
            resume_skills: Skills found in resume
            jd_skills: Skills required in JD
            
        Returns:
            List[str]: Missing skills
        """
        resume_skills_set = set(skill.lower() for skill in resume_skills)
        jd_skills_set = set(skill.lower() for skill in jd_skills)
        
        missing_skills = []
        for jd_skill in jd_skills_set:
            if jd_skill not in resume_skills_set:
                missing_skills.append(jd_skill)
        
        return missing_skills
    
    async def generate_candidate_remarks(self, resume_text: str, jd_text: str, score: int) -> str:
        """
        Generate candidate remarks using AI
        
        Args:
            resume_text: Resume text content
            jd_text: Job description text content
            score: Match score
            
        Returns:
            str: Generated remarks
        """
        try:
            prompt = f"""
            Based on the following resume and job description, provide a brief assessment of the candidate's fit for the role.
            
            Job Description:
            {jd_text[:1000]}...
            
            Resume:
            {resume_text[:1000]}...
            
            Match Score: {score}/100
            
            Provide a concise 2-3 sentence assessment focusing on:
            1. Key strengths that align with the role
            2. Areas where the candidate falls short
            3. Overall recommendation
            
            Keep it professional and constructive.
            """
            
            response = await self.ai_service.call_gpt(
                prompt=prompt,
                system_message="You are an expert recruiter providing candidate assessments."
            )
            
            if response.success:
                return response.content
            else:
                return f"Candidate shows a {score}% match with the role requirements."
                
        except Exception as e:
            return f"Candidate shows a {score}% match with the role requirements."
    
    def rank_candidates(self, results: List[MatchResult]) -> List[MatchResult]:
        """
        Rank candidates by match score
        
        Args:
            results: List of match results
            
        Returns:
            List[MatchResult]: Ranked results
        """
        # Sort by match score (descending)
        sorted_results = sorted(results, key=lambda x: x.match_score, reverse=True)
        
        # Assign ranks
        for i, result in enumerate(sorted_results):
            result.rank = i + 1
        
        return sorted_results
    
    async def analyze_candidates_batch(self, resumes: List[Resume], jd: JobDescription) -> List[MatchResult]:
        """
        Analyze multiple candidates against a job description
        
        Args:
            resumes: List of Resume objects
            jd: JobDescription object
            
        Returns:
            List[MatchResult]: List of match results
            
        Raises:
            Exception: If analysis fails
        """
        try:
            results = []
            
            for resume in resumes:
                try:
                    result = await self.match_resume_to_jd(resume, jd)
                    results.append(result)
                except Exception as e:
                    print(f"Failed to analyze resume {resume.resume_id}: {str(e)}")
                    # Create a fallback result
                    fallback_result = MatchResult(
                        resume_id=resume.resume_id,
                        candidate_name=resume.candidate_name or "Unknown",
                        filename=resume.filename,
                        match_score=0,
                        missing_skills=[],
                        strengths=[],
                        weaknesses=["Analysis failed"],
                        overall_remarks=f"Failed to analyze resume: {str(e)}",
                        email_type="rejection",
                        email_content="Thank you for your application. We will not be moving forward at this time.",
                        rank=0
                    )
                    results.append(fallback_result)
            
            # Rank candidates
            ranked_results = self.rank_candidates(results)
            
            return ranked_results
            
        except Exception as e:
            raise Exception(f"Failed to analyze candidates batch: {str(e)}")
    
    def get_top_candidate(self, results: List[MatchResult]) -> Optional[MatchResult]:
        """
        Get the top candidate from results
        
        Args:
            results: List of match results
            
        Returns:
            Optional[MatchResult]: Top candidate or None
        """
        if not results:
            return None
        
        # Results should already be ranked, so first one is top
        return results[0] if results[0].rank == 1 else None
    
    def get_candidates_by_score_range(self, results: List[MatchResult], 
                                    min_score: int, max_score: int = 100) -> List[MatchResult]:
        """
        Get candidates within a score range
        
        Args:
            results: List of match results
            min_score: Minimum score
            max_score: Maximum score
            
        Returns:
            List[MatchResult]: Filtered results
        """
        return [result for result in results if min_score <= result.match_score <= max_score]
    
    def generate_summary_stats(self, results: List[MatchResult]) -> Dict[str, Any]:
        """
        Generate summary statistics for results
        
        Args:
            results: List of match results
            
        Returns:
            Dict[str, Any]: Summary statistics
        """
        if not results:
            return {}
        
        scores = [result.match_score for result in results]
        
        return {
            'total_candidates': len(results),
            'average_score': round(sum(scores) / len(scores), 2),
            'highest_score': max(scores),
            'lowest_score': min(scores),
            'interview_candidates': len([r for r in results if r.match_score >= 70]),
            'rejection_candidates': len([r for r in results if r.match_score < 70]),
            'top_candidate': results[0].candidate_name if results else None
        }


# Global instance
matcher = Matcher()
