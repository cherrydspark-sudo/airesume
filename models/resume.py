"""ResumeAnalysis model for storing analysis results."""

import json
from datetime import datetime, timezone

from models import db


class ResumeAnalysis(db.Model):
    """Stores the results of analyzing a resume against a job posting."""

    __tablename__ = "resume_analyses"

    id = db.Column(db.Integer, primary_key=True)
    candidate_id = db.Column(db.Integer, db.ForeignKey("candidates.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)

    # Scores
    ats_score = db.Column(db.Float, default=0.0)
    match_score = db.Column(db.Float, default=0.0)
    tfidf_score = db.Column(db.Float, default=0.0)
    semantic_score = db.Column(db.Float, default=0.0)

    # Classification
    category = db.Column(db.String(100), default="Unclassified")

    # Detailed analysis (JSON)
    skill_gap = db.Column(db.Text, default="{}")
    recommendations = db.Column(db.Text, default="[]")
    ats_breakdown = db.Column(db.Text, default="{}")

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def get_skill_gap(self):
        """Return skill gap as a dictionary."""
        try:
            return json.loads(self.skill_gap) if self.skill_gap else {}
        except (json.JSONDecodeError, TypeError):
            return {}

    def set_skill_gap(self, gap_dict):
        """Set skill gap from a dictionary."""
        self.skill_gap = json.dumps(gap_dict)

    def get_recommendations(self):
        """Return recommendations as a list."""
        try:
            return json.loads(self.recommendations) if self.recommendations else []
        except (json.JSONDecodeError, TypeError):
            return []

    def set_recommendations(self, recs_list):
        """Set recommendations from a list."""
        self.recommendations = json.dumps(recs_list)

    def get_ats_breakdown(self):
        """Return ATS breakdown as a dictionary."""
        try:
            return json.loads(self.ats_breakdown) if self.ats_breakdown else {}
        except (json.JSONDecodeError, TypeError):
            return {}

    def set_ats_breakdown(self, breakdown_dict):
        """Set ATS breakdown from a dictionary."""
        self.ats_breakdown = json.dumps(breakdown_dict)

    @property
    def combined_score(self):
        """Calculate a combined ranking score."""
        return round((self.ats_score * 0.5) + (self.match_score * 0.5), 2)

    def __repr__(self):
        return f"<ResumeAnalysis Candidate={self.candidate_id} Job={self.job_id}>"
