"""
Job description generation service
"""
from typing import Dict, Any, Optional
from app.services.ai_service import ai_service
from app.utils.validators import validate_jd_params
from app.models.schemas import JDGenerateRequest


class JDGenerator:
    """Service for generating job descriptions"""
    
    def __init__(self):
        self.ai_service = ai_service
    
    async def generate_job_description(self, params: JDGenerateRequest) -> str:
        """
        Generate job description from parameters
        
        Args:
            params: JDGenerateRequest object with generation parameters
            
        Returns:
            str: Generated job description
            
        Raises:
            Exception: If generation fails
        """
        try:
            # Validate parameters
            validate_jd_params(params)
            
            # Convert to dictionary
            params_dict = {
                'job_title': params.job_title,
                'company': params.company,
                'experience_years': params.experience_years,
                'skills': params.skills,
                'employment_type': params.employment_type,
                'industry': params.industry,
                'location': params.location,
                'salary_range': params.salary_range or 'Competitive',
                'benefits': params.benefits or []
            }
            
            # Generate JD using AI
            jd_text = await self.ai_service.generate_job_description(params_dict)
            
            # Validate generated JD
            if not self.validate_generated_jd(jd_text):
                raise Exception("Generated job description failed validation")
            
            return jd_text
            
        except Exception as e:
            raise Exception(f"Failed to generate job description: {str(e)}")
    
    def validate_generated_jd(self, jd_text: str) -> bool:
        """
        Validate generated job description
        
        Args:
            jd_text: Generated job description text
            
        Returns:
            bool: True if valid
        """
        if not jd_text or len(jd_text.strip()) < 100:
            return False
        
        # Check for required sections
        required_sections = [
            'responsibilities', 'qualifications', 'requirements', 
            'skills', 'experience', 'education'
        ]
        
        jd_lower = jd_text.lower()
        
        # Check if at least some required sections are present
        sections_found = sum(1 for section in required_sections if section in jd_lower)
        
        return sections_found >= 2
    
    def build_jd_generation_prompt(self, params: Dict[str, Any]) -> str:
        """
        Build prompt for JD generation
        
        Args:
            params: Dictionary containing JD parameters
            
        Returns:
            str: Formatted prompt
        """
        from app.utils.prompts import build_jd_prompt
        return build_jd_prompt(params)
    
    def extract_jd_sections(self, jd_text: str) -> Dict[str, str]:
        """
        Extract sections from job description
        
        Args:
            jd_text: Job description text
            
        Returns:
            Dict[str, str]: Dictionary of sections
        """
        sections = {}
        
        # Common section headers
        section_headers = [
            'job title', 'overview', 'summary', 'description',
            'responsibilities', 'duties', 'key responsibilities',
            'requirements', 'qualifications', 'required qualifications',
            'preferred qualifications', 'nice to have',
            'skills', 'technical skills', 'required skills',
            'experience', 'work experience', 'years of experience',
            'education', 'degree', 'educational requirements',
            'benefits', 'perks', 'compensation', 'salary',
            'company', 'about us', 'culture', 'values',
            'location', 'remote', 'hybrid', 'employment type'
        ]
        
        lines = jd_text.split('\n')
        current_section = 'general'
        current_content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line is a section header
            is_header = False
            for header in section_headers:
                if header in line.lower() and len(line) < 100:
                    # Save previous section
                    if current_content:
                        sections[current_section] = '\n'.join(current_content)
                    
                    # Start new section
                    current_section = header
                    current_content = []
                    is_header = True
                    break
            
            if not is_header:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def get_jd_keywords(self, jd_text: str) -> list:
        """
        Extract keywords from job description
        
        Args:
            jd_text: Job description text
            
        Returns:
            list: List of keywords
        """
        import re
        
        # Common technical keywords
        technical_keywords = [
            'python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust',
            'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring', 'laravel',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'github',
            'sql', 'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
            'machine learning', 'ai', 'data science', 'analytics', 'statistics',
            'project management', 'agile', 'scrum', 'devops', 'ci/cd'
        ]
        
        keywords = []
        jd_lower = jd_text.lower()
        
        for keyword in technical_keywords:
            if keyword in jd_lower:
                keywords.append(keyword)
        
        return keywords
    
    def calculate_jd_complexity(self, jd_text: str) -> Dict[str, Any]:
        """
        Calculate complexity metrics for job description
        
        Args:
            jd_text: Job description text
            
        Returns:
            Dict[str, Any]: Complexity metrics
        """
        word_count = len(jd_text.split())
        char_count = len(jd_text)
        line_count = len(jd_text.split('\n'))
        
        # Count bullet points
        bullet_count = jd_text.count('•') + jd_text.count('-') + jd_text.count('*')
        
        # Count technical terms
        technical_terms = len(self.get_jd_keywords(jd_text))
        
        # Calculate complexity score (0-100)
        complexity_score = min(100, (word_count / 10) + (technical_terms * 5) + (bullet_count * 2))
        
        return {
            'word_count': word_count,
            'char_count': char_count,
            'line_count': line_count,
            'bullet_count': bullet_count,
            'technical_terms': technical_terms,
            'complexity_score': round(complexity_score, 2)
        }


# Global instance
jd_generator = JDGenerator()
