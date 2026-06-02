"""Unit tests for resume parser service."""

import os
import tempfile

import pytest

from services.resume_parser import ResumeParser


@pytest.fixture
def parser():
    """Create a ResumeParser instance."""
    return ResumeParser()


class TestResumeParser:
    """Tests for the ResumeParser class."""

    def test_extract_email(self, parser):
        """Test email extraction from text."""
        text = "Contact me at john.doe@example.com for more info."
        result = parser._extract_email(text)
        assert result == "john.doe@example.com"

    def test_extract_email_no_match(self, parser):
        """Test email extraction when no email is present."""
        text = "No email address here."
        result = parser._extract_email(text)
        assert result == ""

    def test_extract_phone(self, parser):
        """Test phone extraction from text."""
        text = "Call me at +1-555-123-4567 anytime."
        result = parser._extract_phone(text)
        assert result != ""

    def test_extract_name(self, parser):
        """Test name extraction from resume text."""
        text = "John Doe\njohn.doe@email.com\n+1-555-1234\n\nObjective: ..."
        result = parser._extract_name(text)
        assert result == "John Doe"

    def test_extract_experience_years(self, parser):
        """Test experience years extraction."""
        text = "I have 5 years of experience in software development."
        result = parser._extract_experience_years(text)
        assert result == 5.0

    def test_extract_experience_years_range(self, parser):
        """Test experience extraction from date ranges."""
        text = "Software Engineer at XYZ Corp\n2018 - 2023"
        result = parser._extract_experience_years(text)
        assert result >= 4.0

    def test_extract_education_bachelors(self, parser):
        """Test education extraction for bachelor's degree."""
        text = "Education\nBachelor's in Computer Science from MIT"
        result = parser._extract_education(text)
        assert "Bachelor" in result

    def test_extract_education_masters(self, parser):
        """Test education extraction for master's degree."""
        text = "M.S. in Data Science from Stanford University"
        result = parser._extract_education(text)
        assert "Master" in result

    def test_extract_certifications(self, parser):
        """Test certification extraction."""
        text = "Certifications: AWS Certified Solutions Architect, PMP, Scrum Master"
        result = parser._extract_certifications(text)
        assert len(result) > 0

    def test_empty_text(self, parser):
        """Test parsing with empty text."""
        result = parser._empty_result()
        assert result["name"] == "Unknown"
        assert result["raw_text"] == ""
        assert result["experience_years"] == 0.0

    def test_parse_nonexistent_file(self, parser):
        """Test parsing a file that doesn't exist."""
        result = parser.parse_file("/nonexistent/file.pdf")
        assert result["raw_text"] == ""

    def test_parse_unsupported_format(self, parser):
        """Test parsing an unsupported file format."""
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            f.write(b"Some text content")
            f.flush()
            result = parser.parse_file(f.name)
        os.unlink(f.name)
        assert result["raw_text"] == ""
