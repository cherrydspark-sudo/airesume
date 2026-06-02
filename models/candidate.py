"""Candidate model for storing parsed candidate information."""

import json
from datetime import datetime, timezone

from models import db


class Candidate(db.Model):
    """Represents a candidate whose resume has been uploaded and parsed."""

    __tablename__ = "candidates"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), default="Unknown")
    email = db.Column(db.String(200), default="")
    phone = db.Column(db.String(50), default="")
    education = db.Column(db.String(500), default="")
    experience_years = db.Column(db.Float, default=0.0)
    skills = db.Column(db.Text, default="[]")  # JSON array of skills
    certifications = db.Column(db.Text, default="[]")  # JSON array
    projects = db.Column(db.Text, default="[]")  # JSON array
    resume_filename = db.Column(db.String(300), nullable=False)
    raw_text = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    analyses = db.relationship("ResumeAnalysis", backref="candidate", lazy=True, cascade="all, delete-orphan")

    def get_skills_list(self):
        """Return skills as a Python list."""
        try:
            return json.loads(self.skills) if self.skills else []
        except (json.JSONDecodeError, TypeError):
            return []

    def set_skills_list(self, skills_list):
        """Set skills from a Python list."""
        self.skills = json.dumps(skills_list)

    def get_certifications_list(self):
        """Return certifications as a Python list."""
        try:
            return json.loads(self.certifications) if self.certifications else []
        except (json.JSONDecodeError, TypeError):
            return []

    def set_certifications_list(self, certs_list):
        """Set certifications from a Python list."""
        self.certifications = json.dumps(certs_list)

    def get_projects_list(self):
        """Return projects as a Python list."""
        try:
            return json.loads(self.projects) if self.projects else []
        except (json.JSONDecodeError, TypeError):
            return []

    def set_projects_list(self, projects_list):
        """Set projects from a Python list."""
        self.projects = json.dumps(projects_list)

    def __repr__(self):
        return f"<Candidate {self.name}>"
