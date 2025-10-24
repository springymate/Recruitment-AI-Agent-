"""
CSV generation service for exporting results
"""
import csv
import io
from typing import List, Dict, Any
from datetime import datetime
from app.models.schemas import MatchResult


class CSVGenerator:
    """Service for generating CSV exports"""
    
    def __init__(self):
        pass
    
    def generate_results_csv(self, results: List[MatchResult]) -> io.BytesIO:
        """
        Generate CSV from match results
        
        Args:
            results: List of MatchResult objects
            
        Returns:
            io.BytesIO: CSV file as BytesIO object
            
        Raises:
            Exception: If CSV generation fails
        """
        try:
            # Create CSV content as string first
            csv_lines = []
            
            # Add headers
            headers = self.create_csv_headers()
            csv_lines.append(','.join(f'"{header}"' for header in headers))
            
            # Add data rows
            for result in results:
                row = self.format_csv_row(result)
                # Escape quotes and wrap in quotes
                escaped_row = [f'"{str(cell).replace(chr(34), chr(34)+chr(34))}"' for cell in row]
                csv_lines.append(','.join(escaped_row))
            
            # Join all lines
            csv_content = '\n'.join(csv_lines)
            
            # Convert to bytes
            output_bytes = io.BytesIO(csv_content.encode('utf-8'))
            output_bytes.seek(0)
            
            return output_bytes
            
        except Exception as e:
            raise Exception(f"Failed to generate CSV: {str(e)}")
    
    def format_csv_row(self, result: MatchResult) -> List[str]:
        """
        Format a single result as CSV row
        
        Args:
            result: MatchResult object
            
        Returns:
            List[str]: CSV row data
        """
        return [
            result.rank,
            result.candidate_name,
            result.filename,
            result.match_score,
            ', '.join(result.missing_skills),
            ', '.join(result.strengths),
            ', '.join(result.weaknesses),
            result.overall_remarks,
            result.email_type,
            result.email_content
        ]
    
    def create_csv_headers(self) -> List[str]:
        """
        Create CSV headers
        
        Returns:
            List[str]: List of header names
        """
        return [
            'Rank',
            'Candidate Name',
            'Resume Filename',
            'Match Score',
            'Missing Skills',
            'Strengths',
            'Weaknesses',
            'Overall Remarks',
            'Email Type',
            'Email Content'
        ]
    
    def generate_filename(self, prefix: str = "recruitment_results") -> str:
        """
        Generate CSV filename with timestamp
        
        Args:
            prefix: Filename prefix
            
        Returns:
            str: Generated filename
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{prefix}_{timestamp}.csv"
    
    def format_csv_for_download(self, results: List[MatchResult]) -> Dict[str, Any]:
        """
        Format CSV for download
        
        Args:
            results: List of MatchResult objects
            
        Returns:
            Dict[str, Any]: CSV data and metadata
        """
        try:
            csv_buffer = self.generate_results_csv(results)
            filename = self.generate_filename()
            
            return {
                'success': True,
                'filename': filename,
                'content': csv_buffer.getvalue(),
                'content_type': 'text/csv',
                'size': len(csv_buffer.getvalue())
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def validate_csv_data(self, results: List[MatchResult]) -> bool:
        """
        Validate CSV data before generation
        
        Args:
            results: List of MatchResult objects
            
        Returns:
            bool: True if valid
        """
        if not results:
            return False
        
        # Check if all results have required fields
        required_fields = ['candidate_name', 'filename', 'match_score', 'email_type']
        
        for result in results:
            for field in required_fields:
                if not hasattr(result, field) or getattr(result, field) is None:
                    return False
        
        return True
    
    def get_csv_statistics(self, results: List[MatchResult]) -> Dict[str, Any]:
        """
        Get statistics for CSV data
        
        Args:
            results: List of MatchResult objects
            
        Returns:
            Dict[str, Any]: Statistics
        """
        if not results:
            return {}
        
        scores = [result.match_score for result in results]
        
        return {
            'total_candidates': len(results),
            'average_score': round(sum(scores) / len(scores), 2),
            'highest_score': max(scores),
            'lowest_score': min(scores),
            'interview_candidates': len([r for r in results if r.email_type == 'interview']),
            'rejection_candidates': len([r for r in results if r.email_type == 'rejection']),
            'generated_at': datetime.now().isoformat()
        }
    
    def create_summary_csv(self, results: List[MatchResult]) -> io.BytesIO:
        """
        Create summary CSV with statistics
        
        Args:
            results: List of MatchResult objects
            
        Returns:
            io.BytesIO: Summary CSV as BytesIO object
        """
        try:
            csv_lines = []
            
            # Write summary headers
            csv_lines.append('"Metric","Value"')
            
            # Get statistics
            stats = self.get_csv_statistics(results)
            
            # Write statistics
            for key, value in stats.items():
                csv_lines.append(f'"{key.replace("_", " ").title()}","{value}"')
            
            # Add empty row
            csv_lines.append('')
            
            # Write top candidates
            csv_lines.append('"Top Candidates"')
            csv_lines.append('"Rank","Name","Score","Email Type"')
            
            top_candidates = results[:5]  # Top 5
            for candidate in top_candidates:
                csv_lines.append(f'"{candidate.rank}","{candidate.candidate_name}","{candidate.match_score}","{candidate.email_type}"')
            
            # Join all lines and convert to bytes
            csv_content = '\n'.join(csv_lines)
            output_bytes = io.BytesIO(csv_content.encode('utf-8'))
            output_bytes.seek(0)
            return output_bytes
            
        except Exception as e:
            raise Exception(f"Failed to create summary CSV: {str(e)}")
    
    def export_to_string(self, results: List[MatchResult]) -> str:
        """
        Export results to CSV string
        
        Args:
            results: List of MatchResult objects
            
        Returns:
            str: CSV content as string
        """
        try:
            csv_buffer = self.generate_results_csv(results)
            return csv_buffer.getvalue().decode('utf-8')
            
        except Exception as e:
            raise Exception(f"Failed to export to string: {str(e)}")


# Global instance
csv_generator = CSVGenerator()
