"""Ranking routes — leaderboard and chart data API endpoints."""

import json
import logging

from flask import Blueprint, jsonify, render_template, request

from models import db
from models.candidate import Candidate
from models.job import Job
from models.resume import ResumeAnalysis

logger = logging.getLogger(__name__)

ranking_bp = Blueprint("ranking", __name__, url_prefix="/ranking")


@ranking_bp.route("/")
def leaderboard():
    """Display candidate leaderboard ranked by combined score."""
    job_id = request.args.get("job_id", type=int)
    jobs = Job.query.order_by(Job.created_at.desc()).all()

    query = db.session.query(ResumeAnalysis, Candidate).join(
        Candidate, ResumeAnalysis.candidate_id == Candidate.id
    )

    if job_id:
        query = query.filter(ResumeAnalysis.job_id == job_id)

    # Order by combined score (ATS * 0.5 + Match * 0.5) descending
    query = query.order_by(
        (ResumeAnalysis.ats_score * 0.5 + ResumeAnalysis.match_score * 0.5).desc()
    )

    results = query.all()

    leaderboard_data = []
    for rank, (analysis, candidate) in enumerate(results, 1):
        job = Job.query.get(analysis.job_id)
        leaderboard_data.append({
            "rank": rank,
            "candidate": candidate,
            "analysis": analysis,
            "job": job,
            "combined_score": analysis.combined_score,
            "skills_count": len(candidate.get_skills_list()),
        })

    selected_job = Job.query.get(job_id) if job_id else None

    # Chart data
    chart_names = json.dumps([d["candidate"].name for d in leaderboard_data[:10]])
    chart_ats = json.dumps([d["analysis"].ats_score for d in leaderboard_data[:10]])
    chart_match = json.dumps([d["analysis"].match_score for d in leaderboard_data[:10]])
    chart_combined = json.dumps([d["combined_score"] for d in leaderboard_data[:10]])

    return render_template(
        "ranking.html",
        leaderboard_data=leaderboard_data,
        jobs=jobs,
        selected_job=selected_job,
        job_id=job_id,
        chart_names=chart_names,
        chart_ats=chart_ats,
        chart_match=chart_match,
        chart_combined=chart_combined,
    )


@ranking_bp.route("/api/charts/<chart_type>")
def chart_data(chart_type):
    """API endpoint returning JSON data for Chart.js charts."""
    job_id = request.args.get("job_id", type=int)

    try:
        if chart_type == "category_distribution":
            query = db.session.query(
                ResumeAnalysis.category, db.func.count(ResumeAnalysis.id)
            )
            if job_id:
                query = query.filter_by(job_id=job_id)
            results = query.group_by(ResumeAnalysis.category).all()

            return jsonify({
                "labels": [r[0] for r in results],
                "data": [r[1] for r in results],
            })

        elif chart_type == "score_distribution":
            query = ResumeAnalysis.query
            if job_id:
                query = query.filter_by(job_id=job_id)
            analyses = query.all()

            ranges = ["0-20", "21-40", "41-60", "61-80", "81-100"]
            ats_counts = [0] * 5
            for a in analyses:
                idx = min(4, int(a.ats_score // 20))
                ats_counts[idx] += 1

            return jsonify({"labels": ranges, "data": ats_counts})

        elif chart_type == "skill_frequency":
            query = Candidate.query
            candidates = query.all()

            skill_count = {}
            for c in candidates:
                for skill in c.get_skills_list():
                    skill_count[skill] = skill_count.get(skill, 0) + 1

            # Top 15 skills
            sorted_skills = sorted(skill_count.items(), key=lambda x: x[1], reverse=True)[:15]

            return jsonify({
                "labels": [s[0] for s in sorted_skills],
                "data": [s[1] for s in sorted_skills],
            })

        return jsonify({"error": "Unknown chart type"}), 400

    except Exception as e:
        logger.error("Chart data error: %s", e)
        return jsonify({"error": str(e)}), 500
