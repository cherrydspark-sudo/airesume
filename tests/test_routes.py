"""Unit tests for Flask routes."""

import pytest

from app import create_app
from models import db


@pytest.fixture
def app():
    """Create a test application."""
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """Create a test client."""
    return app.test_client()


class TestDashboard:
    """Tests for dashboard routes."""

    def test_dashboard_loads(self, client):
        """Test dashboard page loads successfully."""
        response = client.get("/")
        assert response.status_code == 200
        assert b"Dashboard" in response.data or b"ResumeAI" in response.data


class TestJobRoutes:
    """Tests for job management routes."""

    def test_jobs_list(self, client):
        """Test job listing page loads."""
        response = client.get("/jobs/")
        assert response.status_code == 200

    def test_create_job_page(self, client):
        """Test create job form loads."""
        response = client.get("/jobs/create")
        assert response.status_code == 200

    def test_create_job_post(self, client):
        """Test creating a new job."""
        response = client.post(
            "/jobs/create",
            data={
                "title": "Test ML Engineer",
                "department": "AI/ML",
                "description": "Looking for a machine learning engineer with Python and TensorFlow experience.",
                "required_skills": "Python, TensorFlow, Machine Learning",
                "min_experience": "3",
                "min_education": "Master's",
                "location": "Remote",
            },
            follow_redirects=True,
        )
        assert response.status_code == 200

    def test_create_job_validation(self, client):
        """Test job creation with missing required fields."""
        response = client.post(
            "/jobs/create",
            data={"title": "", "description": "", "required_skills": ""},
            follow_redirects=True,
        )
        assert response.status_code == 200


class TestUploadRoutes:
    """Tests for upload routes."""

    def test_upload_page_loads(self, client):
        """Test upload page loads."""
        response = client.get("/upload/")
        assert response.status_code == 200


class TestAnalysisRoutes:
    """Tests for analysis routes."""

    def test_candidates_page_loads(self, client):
        """Test candidates listing page loads."""
        response = client.get("/analysis/")
        assert response.status_code == 200


class TestRankingRoutes:
    """Tests for ranking routes."""

    def test_leaderboard_loads(self, client):
        """Test leaderboard page loads."""
        response = client.get("/ranking/")
        assert response.status_code == 200

    def test_chart_api_category(self, client):
        """Test chart API endpoint for category distribution."""
        response = client.get("/ranking/api/charts/category_distribution")
        assert response.status_code == 200
        data = response.get_json()
        assert "labels" in data
        assert "data" in data

    def test_chart_api_scores(self, client):
        """Test chart API endpoint for score distribution."""
        response = client.get("/ranking/api/charts/score_distribution")
        assert response.status_code == 200

    def test_chart_api_invalid(self, client):
        """Test chart API with invalid chart type."""
        response = client.get("/ranking/api/charts/invalid_type")
        assert response.status_code == 400
