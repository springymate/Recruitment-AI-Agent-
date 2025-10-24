"""
Text processing and cleaning utilities
"""
import re
from typing import Optional, List, Dict
import unicodedata


def clean_text(text: str) -> str:
    """
    Clean and normalize text content
    
    Args:
        text: Raw text content
        
    Returns:
        str: Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace and normalize
    text = normalize_whitespace(text)
    
    # Remove special characters but keep alphanumeric, spaces, and common punctuation
    text = remove_special_characters(text)
    
    # Remove excessive line breaks
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    return text


def normalize_whitespace(text: str) -> str:
    """
    Normalize whitespace in text
    
    Args:
        text: Input text
        
    Returns:
        str: Text with normalized whitespace
    """
    if not text:
        return ""
    
    # Replace multiple spaces with single space
    text = re.sub(r' +', ' ', text)
    
    # Replace multiple tabs with single space
    text = re.sub(r'\t+', ' ', text)
    
    # Replace multiple newlines with double newline
    text = re.sub(r'\n\s*\n', '\n\n', text)
    
    # Remove leading/trailing whitespace from each line
    lines = text.split('\n')
    lines = [line.strip() for line in lines]
    text = '\n'.join(lines)
    
    return text


def remove_special_characters(text: str, keep_chars: str = None) -> str:
    """
    Remove special characters from text
    
    Args:
        text: Input text
        keep_chars: Characters to keep (default: alphanumeric, spaces, common punctuation)
        
    Returns:
        str: Text with special characters removed
    """
    if not text:
        return ""
    
    if keep_chars is None:
        # Keep alphanumeric, spaces, and common punctuation
        keep_chars = r'[a-zA-Z0-9\s\.\,\;\:\!\?\-\(\)\[\]\{\}\"\'\/\\@#\$%&*+=<>|~`]'
    
    # Remove characters not in keep_chars
    text = re.sub(f'[^{keep_chars[1:-1]}]', ' ', text)
    
    # Clean up multiple spaces
    text = re.sub(r' +', ' ', text)
    
    return text


def extract_email_from_text(text: str) -> Optional[str]:
    """
    Extract email address from text
    
    Args:
        text: Input text
        
    Returns:
        Optional[str]: Email address if found, None otherwise
    """
    if not text:
        return None
    
    # Email regex pattern
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    
    matches = re.findall(email_pattern, text)
    
    if matches:
        return matches[0].lower()
    
    return None


def extract_phone_from_text(text: str) -> Optional[str]:
    """
    Extract phone number from text
    
    Args:
        text: Input text
        
    Returns:
        Optional[str]: Phone number if found, None otherwise
    """
    if not text:
        return None
    
    # Phone number patterns
    phone_patterns = [
        r'\+?1?[-.\s]?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',  # US format
        r'\+?[0-9]{1,4}[-.\s]?[0-9]{1,4}[-.\s]?[0-9]{1,4}[-.\s]?[0-9]{1,4}',  # International
        r'\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',  # Simple US
    ]
    
    for pattern in phone_patterns:
        matches = re.findall(pattern, text)
        if matches:
            # Return the first match, cleaned up
            phone = ''.join(matches[0]) if isinstance(matches[0], tuple) else matches[0]
            return re.sub(r'[^\d+]', '', phone)
    
    return None


def extract_name_from_text(text: str) -> Optional[str]:
    """
    Extract candidate name from resume text
    
    Args:
        text: Resume text content
        
    Returns:
        Optional[str]: Candidate name if found, None otherwise
    """
    if not text:
        return None
    
    # Look for common name patterns at the beginning of the document
    lines = text.split('\n')[:10]  # Check first 10 lines
    
    for line in lines:
        line = line.strip()
        
        # Skip empty lines
        if not line:
            continue
        
        # Skip lines that look like headers or contact info
        if any(keyword in line.lower() for keyword in ['resume', 'cv', 'curriculum', 'email', 'phone', 'address']):
            continue
        
        # Check if line looks like a name (2-4 words, title case, no numbers)
        words = line.split()
        if 2 <= len(words) <= 4:
            # Check if all words are title case and contain no numbers
            if all(word.istitle() and not any(char.isdigit() for char in word) for word in words):
                return line
    
    return None


def extract_skills_from_text(text: str) -> List[str]:
    """
    Extract skills from text content
    
    Args:
        text: Input text
        
    Returns:
        List[str]: List of extracted skills
    """
    if not text:
        return []
    
    # Common technical skills patterns
    skill_patterns = [
        r'\b(?:Python|Java|JavaScript|C\+\+|C#|PHP|Ruby|Go|Rust|Swift|Kotlin)\b',
        r'\b(?:React|Angular|Vue|Node\.js|Django|Flask|Spring|Laravel|Express)\b',
        r'\b(?:AWS|Azure|GCP|Docker|Kubernetes|Jenkins|Git|GitHub|GitLab)\b',
        r'\b(?:SQL|MySQL|PostgreSQL|MongoDB|Redis|Elasticsearch)\b',
        r'\b(?:Machine Learning|AI|Data Science|Analytics|Statistics)\b',
        r'\b(?:Project Management|Agile|Scrum|DevOps|CI/CD)\b',
    ]
    
    skills = set()
    
    for pattern in skill_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        skills.update(match for match in matches)
    
    # Also look for skills in bullet points or lists
    bullet_pattern = r'[•\-\*]\s*([^:\n]+)'
    bullet_matches = re.findall(bullet_pattern, text)
    
    for match in bullet_matches:
        # Check if it looks like a skill
        if any(keyword in match.lower() for keyword in ['experience', 'knowledge', 'proficient', 'skilled']):
            # Extract the skill from the match
            skill = re.sub(r'(experience|knowledge|proficient|skilled|in|with)\s+', '', match, flags=re.IGNORECASE)
            skill = skill.strip('.,;:')
            if skill and len(skill) < 50:  # Reasonable skill length
                skills.add(skill)
    
    return list(skills)


def extract_experience_years(text: str) -> Optional[int]:
    """
    Extract years of experience from text
    
    Args:
        text: Input text
        
    Returns:
        Optional[int]: Years of experience if found, None otherwise
    """
    if not text:
        return None
    
    # Patterns for experience
    experience_patterns = [
        r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
        r'experience\s*(?:of\s*)?(\d+)\+?\s*years?',
        r'(\d+)\+?\s*years?\s*(?:in\s*)?(?:software|development|programming)',
    ]
    
    for pattern in experience_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            try:
                years = int(matches[0])
                if 0 <= years <= 50:  # Reasonable range
                    return years
            except ValueError:
                continue
    
    return None


def extract_education(text: str) -> Optional[str]:
    """
    Extract education information from text
    
    Args:
        text: Input text
        
    Returns:
        Optional[str]: Education information if found, None otherwise
    """
    if not text:
        return None
    
    # Education patterns
    education_patterns = [
        r'(?:Bachelor|Master|PhD|B\.S\.|M\.S\.|Ph\.D\.)\s*(?:in\s*)?([^,\n]+)',
        r'(?:Computer Science|Engineering|Information Technology|Software Engineering)',
        r'(?:University|College|Institute)\s*of\s*([^,\n]+)',
    ]
    
    for pattern in education_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            return matches[0].strip()
    
    return None


def count_words(text: str) -> int:
    """
    Count words in text
    
    Args:
        text: Input text
        
    Returns:
        int: Word count
    """
    if not text:
        return 0
    
    words = re.findall(r'\b\w+\b', text)
    return len(words)


def truncate_text(text: str, max_length: int = 1000) -> str:
    """
    Truncate text to specified length
    
    Args:
        text: Input text
        max_length: Maximum length
        
    Returns:
        str: Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    # Truncate at word boundary
    truncated = text[:max_length]
    last_space = truncated.rfind(' ')
    
    if last_space > max_length * 0.8:  # If we can find a good break point
        truncated = truncated[:last_space]
    
    return truncated + "..."
