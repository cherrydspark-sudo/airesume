"""Job model for storing job openings."""

from datetime import datetime, timezone

from models import db


class Job(db.Model):
    """Represents a job opening created by a recruiter."""

    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    required_skills = db.Column(db.Text, nullable=False)  # Comma-separated skills
    min_experience = db.Column(db.Integer, default=0)
    min_education = db.Column(db.String(100), default="Bachelor's")
    location = db.Column(db.String(200), default="Remote")
    status = db.Column(db.String(20), default="active")  # active, closed, draft
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    analyses = db.relationship("ResumeAnalysis", backref="job", lazy=True, cascade="all, delete-orphan")

    def get_required_skills_list(self):
        """Return required skills as a list."""
        if not self.required_skills:
            return []
        return [s.strip().lower() for s in self.required_skills.split(",") if s.strip()]

    def __repr__(self):
        return f"<Job {self.title}>"
