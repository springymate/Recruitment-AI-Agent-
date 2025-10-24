"""
Tests for file processor service
"""
import pytest
import os
import tempfile
from unittest.mock import Mock, patch
from app.services.file_processor import FileProcessor
from app.utils.validators import ValidationError


class TestFileProcessor:
    """Test cases for FileProcessor"""
    
    def setup_method(self):
        """Setup test environment"""
        self.temp_dir = tempfile.mkdtemp()
        self.processor = FileProcessor(upload_path=self.temp_dir)
    
    def teardown_method(self):
        """Cleanup test environment"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_validate_file_type_valid(self):
        """Test file type validation with valid files"""
        valid_files = ['test.pdf', 'test.doc', 'test.docx', 'TEST.PDF']
        
        for filename in valid_files:
            assert self.processor.validate_file_type(filename) == True
    
    def test_validate_file_type_invalid(self):
        """Test file type validation with invalid files"""
        invalid_files = ['test.txt', 'test.jpg', 'test.png', 'test']
        
        for filename in invalid_files:
            assert self.processor.validate_file_type(filename) == False
    
    def test_get_file_info(self):
        """Test getting file information"""
        # Create a temporary file
        test_file = os.path.join(self.temp_dir, 'test.txt')
        with open(test_file, 'w') as f:
            f.write('test content')
        
        info = self.processor.get_file_info(test_file)
        
        assert info['filename'] == 'test.txt'
        assert info['file_size'] > 0
        assert info['file_type'] == '.txt'
        assert 'created_at' in info
        assert 'modified_at' in info
    
    def test_get_file_info_nonexistent(self):
        """Test getting file info for non-existent file"""
        with pytest.raises(Exception, match="File not found"):
            self.processor.get_file_info('nonexistent.txt')
    
    def test_cleanup_file(self):
        """Test file cleanup"""
        # Create a temporary file
        test_file = os.path.join(self.temp_dir, 'test.txt')
        with open(test_file, 'w') as f:
            f.write('test content')
        
        assert os.path.exists(test_file)
        result = self.processor.cleanup_file(test_file)
        assert result == True
        assert not os.path.exists(test_file)
    
    def test_cleanup_nonexistent_file(self):
        """Test cleanup of non-existent file"""
        result = self.processor.cleanup_file('nonexistent.txt')
        assert result == False
    
    def test_cleanup_directory(self):
        """Test directory cleanup"""
        # Create test files
        test_files = ['test1.txt', 'test2.txt', 'test3.txt']
        for filename in test_files:
            with open(os.path.join(self.temp_dir, filename), 'w') as f:
                f.write('test content')
        
        # Verify files exist
        for filename in test_files:
            assert os.path.exists(os.path.join(self.temp_dir, filename))
        
        # Cleanup directory
        result = self.processor.cleanup_directory(self.temp_dir)
        assert result == True
        
        # Verify files are gone
        for filename in test_files:
            assert not os.path.exists(os.path.join(self.temp_dir, filename))
    
    @patch('app.services.file_processor.PyPDF2.PdfReader')
    def test_extract_text_from_pdf(self, mock_pdf_reader):
        """Test PDF text extraction"""
        # Mock PDF reader
        mock_page = Mock()
        mock_page.extract_text.return_value = "Sample PDF text"
        mock_reader = Mock()
        mock_reader.pages = [mock_page]
        mock_pdf_reader.return_value = mock_reader
        
        # Create a temporary PDF file
        test_pdf = os.path.join(self.temp_dir, 'test.pdf')
        with open(test_pdf, 'w') as f:
            f.write('fake pdf content')
        
        result = self.processor.extract_text_from_pdf(test_pdf)
        
        assert result == "Sample PDF text"
        mock_pdf_reader.assert_called_once()
    
    @patch('app.services.file_processor.Document')
    def test_extract_text_from_docx(self, mock_document):
        """Test DOCX text extraction"""
        # Mock document
        mock_paragraph = Mock()
        mock_paragraph.text = "Sample DOCX text"
        mock_doc = Mock()
        mock_doc.paragraphs = [mock_paragraph]
        mock_doc.tables = []
        mock_document.return_value = mock_doc
        
        # Create a temporary DOCX file
        test_docx = os.path.join(self.temp_dir, 'test.docx')
        with open(test_docx, 'w') as f:
            f.write('fake docx content')
        
        result = self.processor.extract_text_from_docx(test_docx)
        
        assert "Sample DOCX text" in result
        mock_document.assert_called_once()
    
    def test_extract_text_from_file_unsupported(self):
        """Test text extraction from unsupported file type"""
        test_file = os.path.join(self.temp_dir, 'test.txt')
        with open(test_file, 'w') as f:
            f.write('test content')
        
        with pytest.raises(Exception, match="Unsupported file type"):
            self.processor.extract_text_from_file(test_file)
    
    def test_extract_text_from_file_nonexistent(self):
        """Test text extraction from non-existent file"""
        with pytest.raises(Exception, match="File not found"):
            self.processor.extract_text_from_file('nonexistent.pdf')
    
    @patch('app.services.file_processor.extract_name_from_text')
    @patch('app.services.file_processor.extract_email_from_text')
    @patch('app.services.file_processor.extract_phone_from_text')
    def test_process_resume_file(self, mock_phone, mock_email, mock_name):
        """Test resume file processing"""
        # Mock text extraction functions
        mock_name.return_value = "John Doe"
        mock_email.return_value = "john@example.com"
        mock_phone.return_value = "123-456-7890"
        
        # Mock file processor methods
        with patch.object(self.processor, 'extract_text_from_file') as mock_extract:
            with patch.object(self.processor, 'get_file_info') as mock_info:
                mock_extract.return_value = "Sample resume text"
                mock_info.return_value = {
                    'filename': 'resume.pdf',
                    'file_size': 1024,
                    'file_type': '.pdf'
                }
                
                result = self.processor.process_resume_file('test.pdf')
                
                assert result['text'] == "Sample resume text"
                assert result['candidate_name'] == "John Doe"
                assert result['email'] == "john@example.com"
                assert result['phone'] == "123-456-7890"
                assert result['filename'] == 'resume.pdf'
                assert result['file_size'] == 1024
                assert result['word_count'] == 3  # "Sample resume text"
