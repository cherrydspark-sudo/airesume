"""Analysis routes — candidate detail, ATS breakdown, and skill gap views."""

import json
import logging

from flask import Blueprint, render_template, request

from models import db
from models.candidate import Candidate
from models.job import Job
from models.resume import ResumeAnalysis

logger = logging.getLogger(__name__)

analysis_bp = Blueprint("analysis", __name__, url_prefix="/analysis")


@analysis_bp.route("/")
def candidates():
    """List all candidates, optionally filtered by job."""
    job_id = request.args.get("job_id", type=int)
    sort_by = request.args.get("sort", "ats_score")
    category_filter = request.args.get("category", "all")

    jobs = Job.query.order_by(Job.created_at.desc()).all()

    query = db.session.query(ResumeAnalysis, Candidate).join(
        Candidate, ResumeAnalysis.candidate_id == Candidate.id
    )

    if job_id:
        query = query.filter(ResumeAnalysis.job_id == job_id)

    if category_filter != "all":
        query = query.filter(ResumeAnalysis.category == category_filter)

    # Sorting
    if sort_by == "match_score":
        query = query.order_by(ResumeAnalysis.match_score.desc())
    elif sort_by == "name":
        query = query.order_by(Candidate.name.asc())
    elif sort_by == "combined":
        query = query.order_by(
            (ResumeAnalysis.ats_score + ResumeAnalysis.match_score).desc()
        )
    else:
        query = query.order_by(ResumeAnalysis.ats_score.desc())

    results = query.all()

    # Get unique categories for filter
    categories = (
        db.session.query(ResumeAnalysis.category)
        .distinct()
        .all()
    )
    categories = [c[0] for c in categories if c[0]]

    candidates_data = []
    for analysis, candidate in results:
        candidates_data.append({
            "candidate": candidate,
            "analysis": analysis,
            "skills": candidate.get_skills_list(),
            "combined_score": analysis.combined_score,
        })

    selected_job = Job.query.get(job_id) if job_id else None

    return render_template(
        "analysis/candidates.html",
        candidates_data=candidates_data,
        jobs=jobs,
        selected_job=selected_job,
        job_id=job_id,
        sort_by=sort_by,
        categories=categories,
        category_filter=category_filter,
    )


@analysis_bp.route("/<int:candidate_id>")
def candidate_detail(candidate_id):
    """View detailed analysis for a specific candidate."""
    candidate = Candidate.query.get_or_404(candidate_id)
    job_id = request.args.get("job_id", type=int)

    # Get analysis for this candidate
    query = ResumeAnalysis.query.filter_by(candidate_id=candidate_id)
    if job_id:
        query = query.filter_by(job_id=job_id)

    analysis = query.first()

    if not analysis:
        # Get any analysis for this candidate
        analysis = ResumeAnalysis.query.filter_by(candidate_id=candidate_id).first()

    job = Job.query.get(analysis.job_id) if analysis else None

    # Prepare data for template
    skills = candidate.get_skills_list()
    certifications = candidate.get_certifications_list()
    projects = candidate.get_projects_list()

    ats_breakdown = analysis.get_ats_breakdown() if analysis else {}
    recommendations = analysis.get_recommendations() if analysis else []
    skill_gap = analysis.get_skill_gap() if analysis else {}

    # Chart data for ATS breakdown
    breakdown_labels = json.dumps(list(ats_breakdown.keys())) if ats_breakdown else "[]"
    breakdown_values = json.dumps(list(ats_breakdown.values())) if ats_breakdown else "[]"

    return render_template(
        "analysis/detail.html",
        candidate=candidate,
        analysis=analysis,
        job=job,
        skills=skills,
        certifications=certifications,
        projects=projects,
        ats_breakdown=ats_breakdown,
        recommendations=recommendations,
        skill_gap=skill_gap,
        breakdown_labels=breakdown_labels,
        breakdown_values=breakdown_values,
    )


@analysis_bp.route("/<int:candidate_id>/skill-gap")
def skill_gap_view(candidate_id):
    """View detailed skill gap analysis."""
    candidate = Candidate.query.get_or_404(candidate_id)
    job_id = request.args.get("job_id", type=int)

    query = ResumeAnalysis.query.filter_by(candidate_id=candidate_id)
    if job_id:
        query = query.filter_by(job_id=job_id)

    analysis = query.first()
    if not analysis:
        analysis = ResumeAnalysis.query.filter_by(candidate_id=candidate_id).first()

    job = Job.query.get(analysis.job_id) if analysis else None
    skill_gap = analysis.get_skill_gap() if analysis else {}

    return render_template(
        "analysis/skill_gap.html",
        candidate=candidate,
        analysis=analysis,
        job=job,
        skill_gap=skill_gap,
    )
