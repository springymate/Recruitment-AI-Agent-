"""
Email generation service
"""
from typing import Dict, Any, List
from app.services.ai_service import ai_service


class EmailGenerator:
    """Service for generating personalized emails"""
    
    def __init__(self):
        self.ai_service = ai_service
    
    async def generate_interview_email(self, candidate_name: str, job_title: str, 
                                     skills: List[str], company: str = "Our Company",
                                     match_score: int = 0) -> str:
        """
        Generate interview invitation email
        
        Args:
            candidate_name: Name of the candidate
            job_title: Job title
            skills: List of key skills
            company: Company name
            match_score: Match score
            
        Returns:
            str: Generated email content
            
        Raises:
            Exception: If generation fails
        """
        try:
            context = {
                'candidate_name': candidate_name,
                'job_title': job_title,
                'company': company,
                'skills': skills,
                'match_score': match_score
            }
            
            email_content = await self.ai_service.generate_email("interview", context)
            return email_content
            
        except Exception as e:
            raise Exception(f"Failed to generate interview email: {str(e)}")
    
    async def generate_rejection_email(self, candidate_name: str, job_title: str,
                                     company: str = "Our Company", 
                                     reason: str = "We have chosen to move forward with other candidates") -> str:
        """
        Generate rejection email
        
        Args:
            candidate_name: Name of the candidate
            job_title: Job title
            company: Company name
            reason: Reason for rejection
            
        Returns:
            str: Generated email content
            
        Raises:
            Exception: If generation fails
        """
        try:
            context = {
                'candidate_name': candidate_name,
                'job_title': job_title,
                'company': company,
                'reason': reason
            }
            
            email_content = await self.ai_service.generate_email("rejection", context)
            return email_content
            
        except Exception as e:
            raise Exception(f"Failed to generate rejection email: {str(e)}")
    
    def build_email_prompt(self, email_type: str, context: Dict[str, Any]) -> str:
        """
        Build email generation prompt
        
        Args:
            email_type: Type of email (interview/rejection)
            context: Email context data
            
        Returns:
            str: Formatted prompt
        """
        from app.utils.prompts import (
            build_interview_email_prompt, 
            build_rejection_email_prompt
        )
        
        if email_type.lower() == "interview":
            return build_interview_email_prompt(
                candidate_name=context.get('candidate_name', ''),
                job_title=context.get('job_title', ''),
                company=context.get('company', ''),
                skills=context.get('skills', []),
                match_score=context.get('match_score', 0)
            )
        elif email_type.lower() == "rejection":
            return build_rejection_email_prompt(
                candidate_name=context.get('candidate_name', ''),
                job_title=context.get('job_title', ''),
                company=context.get('company', ''),
                reason=context.get('reason', 'We have chosen to move forward with other candidates')
            )
        else:
            raise Exception(f"Unknown email type: {email_type}")
    
    async def extract_candidate_name_from_resume(self, resume_text: str) -> str:
        """
        Extract candidate name from resume text
        
        Args:
            resume_text: Resume text content
            
        Returns:
            str: Candidate name
            
        Raises:
            Exception: If extraction fails
        """
        try:
            name = await self.ai_service.extract_candidate_name(resume_text)
            return name if name != "Unknown" else "Unknown Candidate"
            
        except Exception as e:
            raise Exception(f"Failed to extract candidate name: {str(e)}")
    
    def format_email_subject(self, email_type: str, job_title: str, company: str = "Our Company") -> str:
        """
        Format email subject line
        
        Args:
            email_type: Type of email (interview/rejection)
            job_title: Job title
            company: Company name
            
        Returns:
            str: Formatted subject line
        """
        if email_type.lower() == "interview":
            return f"Interview Invitation - {job_title} at {company}"
        elif email_type.lower() == "rejection":
            return f"Application Update - {job_title} at {company}"
        else:
            return f"Application Update - {job_title} at {company}"
    
    def validate_email_content(self, email_content: str) -> bool:
        """
        Validate email content
        
        Args:
            email_content: Email content
            
        Returns:
            bool: True if valid
        """
        if not email_content or len(email_content.strip()) < 50:
            return False
        
        # Check for basic email components
        required_components = ['subject', 'body']
        
        # Check if email has subject and body
        has_subject = 'subject:' in email_content.lower() or 'subject line:' in email_content.lower()
        has_body = len(email_content.split('\n')) > 3
        
        return has_subject and has_body
    
    def extract_email_components(self, email_content: str) -> Dict[str, str]:
        """
        Extract email components (subject, body)
        
        Args:
            email_content: Full email content
            
        Returns:
            Dict[str, str]: Dictionary with subject and body
        """
        lines = email_content.split('\n')
        subject = ""
        body_lines = []
        
        in_body = False
        
        for line in lines:
            line = line.strip()
            
            if line.lower().startswith('subject:'):
                subject = line[8:].strip()
                in_body = True
            elif line.lower().startswith('subject line:'):
                subject = line[13:].strip()
                in_body = True
            elif in_body and line:
                body_lines.append(line)
        
        body = '\n'.join(body_lines)
        
        return {
            'subject': subject,
            'body': body
        }
    
    def personalize_email_template(self, template: str, context: Dict[str, Any]) -> str:
        """
        Personalize email template with context
        
        Args:
            template: Email template
            context: Context data
            
        Returns:
            str: Personalized email
        """
        personalized = template
        
        # Replace placeholders
        for key, value in context.items():
            placeholder = f"{{{key}}}"
            if placeholder in personalized:
                personalized = personalized.replace(placeholder, str(value))
        
        return personalized
    
    def get_email_templates(self) -> Dict[str, str]:
        """
        Get default email templates
        
        Returns:
            Dict[str, str]: Dictionary of email templates
        """
        return {
            'interview': """
Subject: Interview Invitation - {job_title} at {company}

Dear {candidate_name},

Thank you for your interest in the {job_title} position at {company}. We were impressed by your application and would like to invite you for an interview.

Your experience with {skills} aligns well with our requirements, and we believe you would be a great fit for our team.

Please let us know your availability for the next week, and we will schedule a convenient time for the interview.

We look forward to speaking with you soon.

Best regards,
The {company} Team
            """,
            'rejection': """
Subject: Application Update - {job_title} at {company}

Dear {candidate_name},

Thank you for your interest in the {job_title} position at {company}. We appreciate the time and effort you put into your application.

After careful consideration, we have decided to move forward with other candidates whose qualifications more closely match our current needs.

We encourage you to apply for future opportunities that may be a better fit for your background and experience.

Thank you again for your interest in {company}.

Best regards,
The {company} Team
            """
        }


# Global instance
email_generator = EmailGenerator()
