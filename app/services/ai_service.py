"""
AI service for OpenAI integration
"""
import os
import json
import time
from typing import Dict, List, Any, Optional
from openai import OpenAI

from app.models.data_models import AIResponse
from app.utils.validators import ValidationError


class AIService:
    """Service for AI model integration"""
    
    def __init__(self):
        self.client = None
        self.model = os.getenv("AI_MODEL", "gpt-4o-mini")
        self.max_tokens = int(os.getenv("AI_MAX_TOKENS", "2000"))
        self.temperature = float(os.getenv("AI_TEMPERATURE", "0.7"))
        self.initialize_client()
    
    def initialize_client(self) -> None:
        """
        Initialize OpenAI client
        
        Raises:
            ValidationError: If API key is not configured
        """
        api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            print("Warning: OpenAI API key not configured. AI features will be disabled.")
            self.client = None
            return
        
        try:
            self.client = OpenAI(api_key=api_key)
        except Exception as e:
            print(f"Warning: Failed to initialize OpenAI client: {str(e)}")
            self.client = None
    
    async def call_gpt(self, prompt: str, system_message: str = None, 
                      max_retries: int = 3) -> AIResponse:
        """
        Call GPT model with retry logic
        
        Args:
            prompt: User prompt
            system_message: Optional system message
            max_retries: Maximum number of retries
            
        Returns:
            AIResponse: AI response object
            
        Raises:
            Exception: If API call fails after retries
        """
        if not self.client:
            return AIResponse(
                success=False,
                content="OpenAI API key not configured",
                model_used=self.model,
                error_message="OpenAI client not initialized"
            )
        
        messages = []
        
        if system_message:
            messages.append({"role": "system", "content": system_message})
        
        messages.append({"role": "user", "content": prompt})
        
        for attempt in range(max_retries):
            try:
                start_time = time.time()
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature
                )
                
                processing_time = time.time() - start_time
                
                content = response.choices[0].message.content
                tokens_used = response.usage.total_tokens if response.usage else None
                
                return AIResponse(
                    success=True,
                    content=content,
                    model_used=self.model,
                    tokens_used=tokens_used,
                    processing_time=processing_time
                )
                
            except Exception as e:
                if attempt == max_retries - 1:
                    return AIResponse(
                        success=False,
                        content="",
                        model_used=self.model,
                        error_message=str(e)
                    )
                
                # Wait before retry (exponential backoff)
                time.sleep(2 ** attempt)
        
        return AIResponse(
            success=False,
            content="",
            model_used=self.model,
            error_message="Max retries exceeded"
        )
    
    async def generate_completion(self, messages: List[Dict[str, str]], 
                                 max_retries: int = 3) -> AIResponse:
        """
        Generate completion from messages
        
        Args:
            messages: List of message dictionaries
            max_retries: Maximum number of retries
            
        Returns:
            AIResponse: AI response object
        """
        if not self.client:
            raise Exception("OpenAI client not initialized")
        
        for attempt in range(max_retries):
            try:
                start_time = time.time()
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=self.max_tokens,
                    temperature=self.temperature
                )
                
                processing_time = time.time() - start_time
                
                content = response.choices[0].message.content
                tokens_used = response.usage.total_tokens if response.usage else None
                
                return AIResponse(
                    success=True,
                    content=content,
                    model_used=self.model,
                    tokens_used=tokens_used,
                    processing_time=processing_time
                )
                
            except Exception as e:
                if attempt == max_retries - 1:
                    return AIResponse(
                        success=False,
                        content="",
                        model_used=self.model,
                        error_message=str(e)
                    )
                
                # Wait before retry (exponential backoff)
                time.sleep(2 ** attempt)
        
        return AIResponse(
            success=False,
            content="",
            model_used=self.model,
            error_message="Max retries exceeded"
        )
    
    def extract_json_from_response(self, response: str) -> Dict[str, Any]:
        """
        Extract JSON from AI response
        
        Args:
            response: AI response text
            
        Returns:
            Dict[str, Any]: Parsed JSON data
            
        Raises:
            Exception: If JSON parsing fails
        """
        try:
            # Try to find JSON in the response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # If no JSON found, try to parse the entire response
                return json.loads(response)
                
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON from response: {str(e)}")
    
    async def generate_job_description(self, params: Dict[str, Any]) -> str:
        """
        Generate job description using AI
        
        Args:
            params: Job description parameters
            
        Returns:
            str: Generated job description
            
        Raises:
            Exception: If generation fails
        """
        if not self.client:
            # Return a basic template when AI is not available
            return self._generate_basic_jd_template(params)
        
        from app.utils.prompts import build_jd_prompt
        
        prompt = build_jd_prompt(params)
        
        response = await self.call_gpt(
            prompt=prompt,
            system_message="You are an expert HR professional and job description writer."
        )
        
        if not response.success:
            raise Exception(f"Failed to generate job description: {response.error_message}")
        
        return response.content
    
    def _generate_basic_jd_template(self, params: Dict[str, Any]) -> str:
        """Generate a basic job description template when AI is not available"""
        return f"""
# {params.get('job_title', 'Job Title')}

## Company
{params.get('company', 'Our Company')}

## Job Overview
We are looking for a {params.get('job_title', 'professional')} to join our team. This is a {params.get('employment_type', 'full-time')} position in the {params.get('industry', 'technology')} industry.

## Key Responsibilities
• Develop and maintain high-quality software solutions
• Collaborate with cross-functional teams
• Participate in code reviews and technical discussions
• Contribute to project planning and architecture decisions
• Stay updated with industry best practices

## Required Qualifications
• {params.get('experience_years', '3')}+ years of relevant experience
• Strong technical skills in: {', '.join(params.get('skills', ['Python', 'JavaScript']))}
• Bachelor's degree in Computer Science or related field
• Excellent problem-solving and communication skills

## Preferred Qualifications
• Experience with modern development frameworks
• Knowledge of cloud platforms and DevOps practices
• Previous experience in {params.get('industry', 'technology')} industry

## Location
{params.get('location', 'Remote')}

## Employment Type
{params.get('employment_type', 'Full-time')}

## Benefits
• Competitive salary
• Health insurance
• Flexible working hours
• Professional development opportunities

We are an equal opportunity employer committed to diversity and inclusion.
        """.strip()
    
    async def analyze_resume_match(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        """
        Analyze resume-JD match using AI
        
        Args:
            resume_text: Resume text content
            jd_text: Job description text content
            
        Returns:
            Dict[str, Any]: Analysis results
            
        Raises:
            Exception: If analysis fails
        """
        if not self.client:
            # Return basic analysis when AI is not available
            return self._generate_basic_match_analysis(resume_text, jd_text)
        
        from app.utils.prompts import build_matching_prompt
        
        prompt = build_matching_prompt(resume_text, jd_text)
        
        response = await self.call_gpt(
            prompt=prompt,
            system_message="You are an expert recruiter and technical hiring manager. Analyze resumes objectively and provide detailed assessments."
        )
        
        if not response.success:
            raise Exception(f"Failed to analyze resume match: {response.error_message}")
        
        try:
            return self.extract_json_from_response(response.content)
        except Exception as e:
            raise Exception(f"Failed to parse analysis results: {str(e)}")
    
    def _generate_basic_match_analysis(self, resume_text: str, jd_text: str) -> Dict[str, Any]:
        """Generate basic match analysis when AI is not available"""
        # Simple keyword matching
        resume_lower = resume_text.lower()
        jd_lower = jd_text.lower()
        
        # Extract some basic skills from JD
        jd_skills = []
        common_skills = ['python', 'javascript', 'java', 'react', 'angular', 'node', 'sql', 'aws', 'docker', 'kubernetes']
        for skill in common_skills:
            if skill in jd_lower:
                jd_skills.append(skill)
        
        # Check which skills are in resume
        resume_skills = []
        missing_skills = []
        for skill in jd_skills:
            if skill in resume_lower:
                resume_skills.append(skill)
            else:
                missing_skills.append(skill)
        
        # Calculate basic score
        if jd_skills:
            match_percentage = (len(resume_skills) / len(jd_skills)) * 100
        else:
            match_percentage = 50  # Default score if no skills found
        
        return {
            "match_score": int(match_percentage),
            "missing_skills": missing_skills,
            "strengths": resume_skills,
            "weaknesses": missing_skills,
            "overall_remarks": f"Candidate shows {int(match_percentage)}% match with basic keyword analysis. {'Strong technical background.' if resume_skills else 'Limited technical experience shown.'}"
        }
    
    async def generate_email(self, email_type: str, context: Dict[str, Any]) -> str:
        """
        Generate email using AI
        
        Args:
            email_type: Type of email (interview/rejection)
            context: Email context data
            
        Returns:
            str: Generated email content
            
        Raises:
            Exception: If generation fails
        """
        if not self.client:
            # Return basic email template when AI is not available
            return self._generate_basic_email_template(email_type, context)
        
        from app.utils.prompts import (
            build_interview_email_prompt, 
            build_rejection_email_prompt
        )
        
        if email_type.lower() == "interview":
            prompt = build_interview_email_prompt(
                candidate_name=context.get('candidate_name', ''),
                job_title=context.get('job_title', ''),
                company=context.get('company', ''),
                skills=context.get('skills', []),
                match_score=context.get('match_score', 0)
            )
        elif email_type.lower() == "rejection":
            prompt = build_rejection_email_prompt(
                candidate_name=context.get('candidate_name', ''),
                job_title=context.get('job_title', ''),
                company=context.get('company', ''),
                reason=context.get('reason', 'We have chosen to move forward with other candidates')
            )
        else:
            raise Exception(f"Unknown email type: {email_type}")
        
        response = await self.call_gpt(
            prompt=prompt,
            system_message="You are a professional HR representative writing personalized emails to candidates."
        )
        
        if not response.success:
            raise Exception(f"Failed to generate email: {response.error_message}")
        
        return response.content
    
    def _generate_basic_email_template(self, email_type: str, context: Dict[str, Any]) -> str:
        """Generate basic email template when AI is not available"""
        candidate_name = context.get('candidate_name', 'Candidate')
        job_title = context.get('job_title', 'the position')
        company = context.get('company', 'Our Company')
        
        if email_type.lower() == "interview":
            return f"""
Subject: Interview Invitation - {job_title} at {company}

Dear {candidate_name},

Thank you for your interest in the {job_title} position at {company}. We were impressed by your application and would like to invite you for an interview.

Your qualifications align well with our requirements, and we believe you would be a great fit for our team.

Please let us know your availability for the next week, and we will schedule a convenient time for the interview.

We look forward to speaking with you soon.

Best regards,
The {company} Team
            """.strip()
        else:  # rejection
            return f"""
Subject: Application Update - {job_title} at {company}

Dear {candidate_name},

Thank you for your interest in the {job_title} position at {company}. We appreciate the time and effort you put into your application.

After careful consideration, we have decided to move forward with other candidates whose qualifications more closely match our current needs.

We encourage you to apply for future opportunities that may be a better fit for your background and experience.

Thank you again for your interest in {company}.

Best regards,
The {company} Team
            """.strip()
    
    async def extract_candidate_name(self, resume_text: str) -> str:
        """
        Extract candidate name from resume using AI
        
        Args:
            resume_text: Resume text content
            
        Returns:
            str: Candidate name
            
        Raises:
            Exception: If extraction fails
        """
        from app.utils.prompts import build_name_extraction_prompt
        
        prompt = build_name_extraction_prompt(resume_text)
        
        response = await self.call_gpt(
            prompt=prompt,
            system_message="You are an expert at extracting information from resumes."
        )
        
        if not response.success:
            raise Exception(f"Failed to extract candidate name: {response.error_message}")
        
        name = response.content.strip()
        return name if name != "Unknown" else "Unknown Candidate"


# Global instance
ai_service = AIService()
