"""Dashboard routes — main landing page with analytics."""

import json
import logging

from flask import Blueprint, render_template

from models import db
from models.candidate import Candidate
from models.job import Job
from models.resume import ResumeAnalysis

logger = logging.getLogger(__name__)

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def index():
    """Render the main dashboard with statistics and charts."""
    try:
        total_jobs = Job.query.count()
        active_jobs = Job.query.filter_by(status="active").count()
        total_candidates = Candidate.query.count()
        total_analyses = ResumeAnalysis.query.count()

        # Average scores
        avg_ats = 0
        avg_match = 0
        if total_analyses > 0:
            scores = db.session.query(
                db.func.avg(ResumeAnalysis.ats_score),
                db.func.avg(ResumeAnalysis.match_score),
            ).first()
            avg_ats = round(scores[0] or 0, 1)
            avg_match = round(scores[1] or 0, 1)

        # Category distribution
        categories = (
            db.session.query(ResumeAnalysis.category, db.func.count(ResumeAnalysis.id))
            .group_by(ResumeAnalysis.category)
            .all()
        )
        category_labels = [c[0] for c in categories] if categories else []
        category_counts = [c[1] for c in categories] if categories else []

        # Recent candidates
        recent_candidates = (
            Candidate.query.order_by(Candidate.created_at.desc()).limit(5).all()
        )

        # Score distribution data for charts
        analyses = ResumeAnalysis.query.all()
        ats_scores = [a.ats_score for a in analyses]
        match_scores = [a.match_score for a in analyses]

        return render_template(
            "dashboard.html",
            total_jobs=total_jobs,
            active_jobs=active_jobs,
            total_candidates=total_candidates,
            total_analyses=total_analyses,
            avg_ats=avg_ats,
            avg_match=avg_match,
            category_labels=json.dumps(category_labels),
            category_counts=json.dumps(category_counts),
            recent_candidates=recent_candidates,
            ats_scores=json.dumps(ats_scores),
            match_scores=json.dumps(match_scores),
        )
    except Exception as e:
        logger.error("Dashboard error: %s", e)
        return render_template(
            "dashboard.html",
            total_jobs=0,
            active_jobs=0,
            total_candidates=0,
            total_analyses=0,
            avg_ats=0,
            avg_match=0,
            category_labels="[]",
            category_counts="[]",
            recent_candidates=[],
            ats_scores="[]",
            match_scores="[]",
        )
