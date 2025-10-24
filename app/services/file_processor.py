"""
File processing service for PDF and DOCX extraction
"""
import os
import uuid
from typing import Optional, Dict, Any
from pathlib import Path
import PyPDF2
from docx import Document
from fastapi import UploadFile
import aiofiles

from app.utils.validators import validate_file_upload, sanitize_filename
from app.utils.text_processor import clean_text, extract_email_from_text, extract_phone_from_text, extract_name_from_text


class FileProcessor:
    """Service for processing uploaded files"""
    
    def __init__(self, upload_path: str = "./temp_storage/uploads"):
        self.upload_path = Path(upload_path)
        self.upload_path.mkdir(parents=True, exist_ok=True)
    
    async def save_uploaded_file(self, file: UploadFile, destination: str = None) -> str:
        """
        Save uploaded file to disk
        
        Args:
            file: UploadFile object
            destination: Optional destination path
            
        Returns:
            str: Path to saved file
            
        Raises:
            Exception: If file saving fails
        """
        try:
            # Validate file
            validate_file_upload(file)
            
            # Generate filename if not provided
            if destination is None:
                filename = sanitize_filename(file.filename)
                file_id = str(uuid.uuid4())
                name, ext = os.path.splitext(filename)
                filename = f"{name}_{file_id}{ext}"
                destination = self.upload_path / filename
            
            # Save file
            async with aiofiles.open(destination, 'wb') as f:
                content = await file.read()
                await f.write(content)
            
            return str(destination)
            
        except Exception as e:
            raise Exception(f"Failed to save file: {str(e)}")
    
    def extract_text_from_pdf(self, file_path: str) -> str:
        """
        Extract text from PDF file
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            str: Extracted text
            
        Raises:
            Exception: If extraction fails
        """
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n"
            
            return clean_text(text)
            
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    def extract_text_from_docx(self, file_path: str) -> str:
        """
        Extract text from DOCX file
        
        Args:
            file_path: Path to DOCX file
            
        Returns:
            str: Extracted text
            
        Raises:
            Exception: If extraction fails
        """
        try:
            doc = Document(file_path)
            text = ""
            
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
            
            return clean_text(text)
            
        except Exception as e:
            raise Exception(f"Failed to extract text from DOCX: {str(e)}")
    
    def extract_text_from_file(self, file_path: str) -> str:
        """
        Extract text from file based on file type
        
        Args:
            file_path: Path to file
            
        Returns:
            str: Extracted text
            
        Raises:
            Exception: If extraction fails
        """
        if not os.path.exists(file_path):
            raise Exception(f"File not found: {file_path}")
        
        file_extension = Path(file_path).suffix.lower()
        
        if file_extension == '.pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_extension in ['.docx', '.doc']:
            return self.extract_text_from_docx(file_path)
        else:
            raise Exception(f"Unsupported file type: {file_extension}")
    
    def validate_file_type(self, filename: str) -> bool:
        """
        Validate file type
        
        Args:
            filename: Name of the file
            
        Returns:
            bool: True if valid file type
        """
        allowed_extensions = ['.pdf', '.doc', '.docx']
        file_extension = Path(filename).suffix.lower()
        return file_extension in allowed_extensions
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """
        Get file information
        
        Args:
            file_path: Path to file
            
        Returns:
            Dict[str, Any]: File information
        """
        if not os.path.exists(file_path):
            raise Exception(f"File not found: {file_path}")
        
        stat = os.stat(file_path)
        
        return {
            'filename': os.path.basename(file_path),
            'file_size': stat.st_size,
            'file_type': Path(file_path).suffix.lower(),
            'created_at': stat.st_ctime,
            'modified_at': stat.st_mtime
        }
    
    def process_resume_file(self, file_path: str) -> Dict[str, Any]:
        """
        Process resume file and extract structured information
        
        Args:
            file_path: Path to resume file
            
        Returns:
            Dict[str, Any]: Processed resume information
        """
        try:
            # Extract text
            text = self.extract_text_from_file(file_path)
            
            # Extract structured information
            candidate_name = extract_name_from_text(text)
            email = extract_email_from_text(text)
            phone = extract_phone_from_text(text)
            
            # Get file info
            file_info = self.get_file_info(file_path)
            
            return {
                'text': text,
                'candidate_name': candidate_name,
                'email': email,
                'phone': phone,
                'filename': file_info['filename'],
                'file_size': file_info['file_size'],
                'file_type': file_info['file_type'],
                'word_count': len(text.split())
            }
            
        except Exception as e:
            raise Exception(f"Failed to process resume file: {str(e)}")
    
    def cleanup_file(self, file_path: str) -> bool:
        """
        Delete file from disk
        
        Args:
            file_path: Path to file
            
        Returns:
            bool: True if successful
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception as e:
            print(f"Failed to cleanup file {file_path}: {str(e)}")
            return False
    
    def cleanup_directory(self, directory_path: str) -> bool:
        """
        Clean up all files in directory
        
        Args:
            directory_path: Path to directory
            
        Returns:
            bool: True if successful
        """
        try:
            if os.path.exists(directory_path):
                for filename in os.listdir(directory_path):
                    file_path = os.path.join(directory_path, filename)
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                return True
            return False
        except Exception as e:
            print(f"Failed to cleanup directory {directory_path}: {str(e)}")
            return False


# Global instance
file_processor = FileProcessor()
