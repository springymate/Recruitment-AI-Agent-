"""
AI prompt templates for various tasks
"""
from typing import Dict, List, Any


# Job Description Generation Template
JD_GENERATION_TEMPLATE = """
You are an expert HR professional and job description writer. Create a comprehensive, professional job description based on the following parameters:

Job Title: {job_title}
Company: {company}
Experience Required: {experience_years} years
Required Skills: {skills}
Employment Type: {employment_type}
Industry: {industry}
Location: {location}
Salary Range: {salary_range}
Benefits: {benefits}

Please create a job description that includes:

1. **Job Title & Overview**: A compelling job title and 2-3 sentence overview of the role
2. **Key Responsibilities**: 5-7 specific, actionable bullet points
3. **Required Qualifications**: Must-have skills, experience, and education
4. **Preferred Qualifications**: Nice-to-have skills and experience
5. **Company Information**: Brief company description and culture
6. **Benefits & Perks**: List of benefits and perks offered
7. **Employment Details**: Type, location, and any other relevant details

Make the job description:
- Professional and engaging
- Specific and actionable
- Inclusive and diverse
- Clear about expectations
- Attractive to qualified candidates

Format the output as a well-structured job description ready for posting.
"""

# Resume Matching Template
RESUME_MATCHING_TEMPLATE = """
You are an expert recruiter and technical hiring manager. Analyze the following resume against the job description and provide a comprehensive assessment.

JOB DESCRIPTION:
{job_description}

CANDIDATE RESUME:
{resume_text}

Please analyze and provide your assessment in the following JSON format:

{{
    "match_score": <integer from 0-100>,
    "missing_skills": [<array of skills from JD that are missing in resume>],
    "strengths": [<array of candidate's key strengths>],
    "weaknesses": [<array of areas where candidate falls short>],
    "overall_remarks": "<detailed assessment of the candidate's fit for the role>"
}}

Scoring Criteria:
- Skills alignment (40%): How well do the candidate's skills match the job requirements?
- Experience relevance (30%): How relevant is the candidate's experience to the role?
- Education fit (20%): How well does the candidate's education align with requirements?
- Overall context (10%): General fit and potential for the role

Guidelines:
- Be objective and fair in your assessment
- Focus on concrete evidence from the resume
- Consider transferable skills and potential
- Provide constructive feedback
- Be specific about missing skills
- Highlight both strengths and areas for improvement

Return only the JSON response, no additional text.
"""

# Interview Email Template
INTERVIEW_EMAIL_TEMPLATE = """
You are a professional HR representative writing a warm, personalized interview invitation email.

Candidate Name: {candidate_name}
Job Title: {job_title}
Company: {company}
Key Skills: {skills}
Match Score: {match_score}

Write a professional yet warm email that:
1. Congratulates the candidate on their strong application
2. Mentions specific skills or experience that impressed you
3. Invites them for an interview
4. Includes next steps and contact information
5. Maintains a professional but friendly tone
6. Shows enthusiasm about their potential

The email should be:
- Personalized and specific
- Professional but warm
- Clear about next steps
- Encouraging and positive
- Approximately 150-200 words

Format as a complete email with subject line and body.
"""

# Rejection Email Template
REJECTION_EMAIL_TEMPLATE = """
You are a professional HR representative writing a thoughtful rejection email.

Candidate Name: {candidate_name}
Job Title: {job_title}
Company: {company}
Reason: {reason}

Write a professional, empathetic rejection email that:
1. Thanks the candidate for their interest and time
2. Acknowledges their qualifications
3. Explains that you've chosen to move forward with other candidates
4. Provides constructive feedback if appropriate
5. Encourages them to apply for future opportunities
6. Maintains a positive, professional tone

The email should be:
- Respectful and empathetic
- Professional and courteous
- Constructive if possible
- Encouraging for future applications
- Approximately 100-150 words

Format as a complete email with subject line and body.
"""

# Name Extraction Template
NAME_EXTRACTION_TEMPLATE = """
Extract the candidate's full name from the following resume text. Look for the name at the beginning of the document, typically in the header section.

Resume Text:
{resume_text}

Return only the full name (first and last name) if found, or "Unknown" if no clear name is identified. Do not include any additional text or explanation.
"""

# Skills Extraction Template
SKILLS_EXTRACTION_TEMPLATE = """
Extract all technical and professional skills from the following resume text. Focus on:
- Programming languages
- Frameworks and libraries
- Tools and technologies
- Software and platforms
- Methodologies and practices
- Certifications
- Other relevant professional skills

Resume Text:
{resume_text}

Return a JSON array of skills:
["skill1", "skill2", "skill3", ...]

Only return the JSON array, no additional text.
"""

# Experience Extraction Template
EXPERIENCE_EXTRACTION_TEMPLATE = """
Extract work experience information from the following resume text. Focus on:
- Job titles
- Company names
- Duration of employment
- Key responsibilities and achievements
- Technologies used

Resume Text:
{resume_text}

Return a JSON object with experience details:
{{
    "total_years": <number>,
    "positions": [
        {{
            "title": "<job title>",
            "company": "<company name>",
            "duration": "<employment duration>",
            "key_points": ["<achievement 1>", "<achievement 2>"]
        }}
    ]
}}

Only return the JSON object, no additional text.
"""


def build_matching_prompt(resume: str, jd: str) -> str:
    """
    Build the resume matching prompt
    
    Args:
        resume: Resume text content
        jd: Job description text content
        
    Returns:
        str: Formatted prompt
    """
    return RESUME_MATCHING_TEMPLATE.format(
        job_description=jd,
        resume_text=resume
    )


def build_jd_prompt(params: Dict[str, Any]) -> str:
    """
    Build the job description generation prompt
    
    Args:
        params: Dictionary containing JD parameters
        
    Returns:
        str: Formatted prompt
    """
    return JD_GENERATION_TEMPLATE.format(
        job_title=params.get('job_title', ''),
        company=params.get('company', ''),
        experience_years=params.get('experience_years', 0),
        skills=', '.join(params.get('skills', [])),
        employment_type=params.get('employment_type', ''),
        industry=params.get('industry', ''),
        location=params.get('location', ''),
        salary_range=params.get('salary_range', 'Competitive'),
        benefits=', '.join(params.get('benefits', [])) if params.get('benefits') else 'Standard benefits package'
    )


def build_interview_email_prompt(candidate_name: str, job_title: str, company: str, 
                                skills: List[str], match_score: int) -> str:
    """
    Build the interview email prompt
    
    Args:
        candidate_name: Name of the candidate
        job_title: Job title
        company: Company name
        skills: List of key skills
        match_score: Match score
        
    Returns:
        str: Formatted prompt
    """
    return INTERVIEW_EMAIL_TEMPLATE.format(
        candidate_name=candidate_name,
        job_title=job_title,
        company=company,
        skills=', '.join(skills[:3]),  # Top 3 skills
        match_score=match_score
    )


def build_rejection_email_prompt(candidate_name: str, job_title: str, company: str, 
                                reason: str = "We have chosen to move forward with other candidates") -> str:
    """
    Build the rejection email prompt
    
    Args:
        candidate_name: Name of the candidate
        job_title: Job title
        company: Company name
        reason: Reason for rejection
        
    Returns:
        str: Formatted prompt
    """
    return REJECTION_EMAIL_TEMPLATE.format(
        candidate_name=candidate_name,
        job_title=job_title,
        company=company,
        reason=reason
    )


def build_name_extraction_prompt(resume_text: str) -> str:
    """
    Build the name extraction prompt
    
    Args:
        resume_text: Resume text content
        
    Returns:
        str: Formatted prompt
    """
    return NAME_EXTRACTION_TEMPLATE.format(resume_text=resume_text)


def build_skills_extraction_prompt(resume_text: str) -> str:
    """
    Build the skills extraction prompt
    
    Args:
        resume_text: Resume text content
        
    Returns:
        str: Formatted prompt
    """
    return SKILLS_EXTRACTION_TEMPLATE.format(resume_text=resume_text)


def build_experience_extraction_prompt(resume_text: str) -> str:
    """
    Build the experience extraction prompt
    
    Args:
        resume_text: Resume text content
        
    Returns:
        str: Formatted prompt
    """
    return EXPERIENCE_EXTRACTION_TEMPLATE.format(resume_text=resume_text)
