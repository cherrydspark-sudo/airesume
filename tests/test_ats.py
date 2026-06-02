"""Unit tests for ATS scorer service."""

import pytest

from services.ats_scorer import ATSScorer


@pytest.fixture
def scorer():
    """Create an ATSScorer instance."""
    return ATSScorer()


@pytest.fixture
def sample_candidate():
    """Sample candidate data."""
    return {
        "raw_text": """
        Senior Software Engineer with 5 years of experience.
        Skills: Python, Java, React, Docker, AWS, Machine Learning.
        Education: Master's in Computer Science.
        Email: john@example.com
        Phone: +1-555-1234
        Projects: Built a recommendation system, Developed microservices architecture.
        Certifications: AWS Certified Solutions Architect.
        """,
        "skills": ["Python", "Java", "React", "Docker", "AWS", "Machine Learning"],
        "education": "Master's in Computer Science",
        "experience_years": 5,
        "email": "john@example.com",
        "phone": "+1-555-1234",
        "certifications": ["AWS Certified Solutions Architect"],
        "projects": ["Recommendation system", "Microservices architecture"],
    }


@pytest.fixture
def sample_job():
    """Sample job data."""
    return {
        "description": """
        We are looking for a Senior Software Engineer with experience in
        Python, React, and cloud technologies (AWS). The ideal candidate
        has 3+ years of experience and a background in machine learning.
        """,
        "required_skills": ["Python", "React", "AWS", "Machine Learning", "Docker", "Kubernetes"],
        "min_experience": 3,
        "min_education": "Bachelor's",
    }


class TestATSScorer:
    """Tests for the ATSScorer class."""

    def test_calculate_ats_score(self, scorer, sample_candidate, sample_job):
        """Test that ATS score is calculated within valid range."""
        result = scorer.calculate_ats_score(sample_candidate, sample_job)
        assert 0 <= result["ats_score"] <= 100
        assert "breakdown" in result
        assert "recommendations" in result

    def test_breakdown_keys(self, scorer, sample_candidate, sample_job):
        """Test that breakdown contains all expected components."""
        result = scorer.calculate_ats_score(sample_candidate, sample_job)
        expected_keys = {"keyword_match", "skill_coverage", "education", "experience", "completeness"}
        assert set(result["breakdown"].keys()) == expected_keys

    def test_keyword_match_score(self, scorer):
        """Test keyword matching between resume and job."""
        resume = "Python developer with machine learning and data science experience"
        job = "Looking for Python developer with machine learning skills"
        score = scorer._keyword_match_score(resume, job)
        assert score > 0

    def test_keyword_match_empty(self, scorer):
        """Test keyword matching with empty inputs."""
        assert scorer._keyword_match_score("", "") == 0.0
        assert scorer._keyword_match_score("some text", "") == 0.0

    def test_skill_coverage_full_match(self, scorer):
        """Test skill coverage when all skills are matched."""
        candidate_skills = ["python", "react", "aws"]
        required_skills = ["python", "react", "aws"]
        score, missing = scorer._skill_coverage_score(candidate_skills, required_skills)
        assert score == 100.0
        assert len(missing) == 0

    def test_skill_coverage_partial_match(self, scorer):
        """Test skill coverage with partial match."""
        candidate_skills = ["python"]
        required_skills = ["python", "react", "aws"]
        score, missing = scorer._skill_coverage_score(candidate_skills, required_skills)
        assert 0 < score < 100
        assert len(missing) == 2

    def test_education_score_meets_requirement(self, scorer):
        """Test education score when candidate meets requirement."""
        score = scorer._education_score("Master's in Computer Science", "Bachelor's")
        assert score == 100.0

    def test_experience_score_exceeds(self, scorer):
        """Test experience score when candidate exceeds requirement."""
        score = scorer._experience_score(7, 3)
        assert score >= 80

    def test_experience_score_below(self, scorer):
        """Test experience score when candidate is below requirement."""
        score = scorer._experience_score(1, 5)
        assert score < 80

    def test_completeness_full(self, scorer, sample_candidate):
        """Test completeness score with a complete profile."""
        score = scorer._completeness_score(sample_candidate)
        assert score >= 75

    def test_completeness_empty(self, scorer):
        """Test completeness score with minimal data."""
        score = scorer._completeness_score({"raw_text": "short"})
        assert score < 50

    def test_recommendations_generated(self, scorer, sample_candidate, sample_job):
        """Test that recommendations are generated."""
        result = scorer.calculate_ats_score(sample_candidate, sample_job)
        assert isinstance(result["recommendations"], list)
