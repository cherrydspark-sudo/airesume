"""Job management routes — CRUD for job openings."""

import logging

from flask import Blueprint, flash, redirect, render_template, request, url_for

from models import db
from models.job import Job
from models.resume import ResumeAnalysis

logger = logging.getLogger(__name__)

jobs_bp = Blueprint("jobs", __name__, url_prefix="/jobs")


@jobs_bp.route("/")
def list_jobs():
    """List all job openings."""
    status_filter = request.args.get("status", "all")
    query = Job.query.order_by(Job.created_at.desc())

    if status_filter != "all":
        query = query.filter_by(status=status_filter)

    jobs = query.all()

    # Get candidate count per job
    job_stats = {}
    for job in jobs:
        count = ResumeAnalysis.query.filter_by(job_id=job.id).count()
        avg_score = 0
        if count > 0:
            result = (
                db.session.query(db.func.avg(ResumeAnalysis.ats_score))
                .filter_by(job_id=job.id)
                .scalar()
            )
            avg_score = round(result or 0, 1)
        job_stats[job.id] = {"candidates": count, "avg_score": avg_score}

    return render_template(
        "jobs/list.html",
        jobs=jobs,
        job_stats=job_stats,
        status_filter=status_filter,
    )


@jobs_bp.route("/create", methods=["GET", "POST"])
def create_job():
    """Create a new job opening."""
    if request.method == "POST":
        try:
            title = request.form.get("title", "").strip()
            department = request.form.get("department", "").strip()
            description = request.form.get("description", "").strip()
            required_skills = request.form.get("required_skills", "").strip()
            min_experience = request.form.get("min_experience", "0")
            min_education = request.form.get("min_education", "Bachelor's")
            location = request.form.get("location", "Remote").strip()

            # Validation
            if not title:
                flash("Job title is required.", "danger")
                return render_template("jobs/create.html")
            if not description:
                flash("Job description is required.", "danger")
                return render_template("jobs/create.html")
            if not required_skills:
                flash("Required skills are needed.", "danger")
                return render_template("jobs/create.html")

            job = Job(
                title=title,
                department=department or "General",
                description=description,
                required_skills=required_skills,
                min_experience=int(min_experience) if min_experience else 0,
                min_education=min_education,
                location=location,
                status="active",
            )
            db.session.add(job)
            db.session.commit()

            flash(f'Job "{title}" created successfully!', "success")
            logger.info("Job created: %s (ID: %d)", title, job.id)
            return redirect(url_for("jobs.list_jobs"))

        except Exception as e:
            db.session.rollback()
            logger.error("Error creating job: %s", e)
            flash("Error creating job. Please try again.", "danger")
            return render_template("jobs/create.html")

    return render_template("jobs/create.html")


@jobs_bp.route("/<int:job_id>")
def job_detail(job_id):
    """View job details with associated candidates."""
    job = Job.query.get_or_404(job_id)
    analyses = (
        ResumeAnalysis.query.filter_by(job_id=job_id)
        .order_by(ResumeAnalysis.ats_score.desc())
        .all()
    )

    # Get candidate data for each analysis
    candidates_data = []
    for analysis in analyses:
        candidate = analysis.candidate
        candidates_data.append({
            "candidate": candidate,
            "analysis": analysis,
            "combined_score": analysis.combined_score,
        })

    return render_template(
        "jobs/detail.html",
        job=job,
        candidates_data=candidates_data,
    )


@jobs_bp.route("/<int:job_id>/delete", methods=["POST"])
def delete_job(job_id):
    """Delete a job opening."""
    try:
        job = Job.query.get_or_404(job_id)
        title = job.title
        db.session.delete(job)
        db.session.commit()
        flash(f'Job "{title}" deleted.', "info")
        logger.info("Job deleted: %s (ID: %d)", title, job_id)
    except Exception as e:
        db.session.rollback()
        logger.error("Error deleting job %d: %s", job_id, e)
        flash("Error deleting job.", "danger")

    return redirect(url_for("jobs.list_jobs"))


@jobs_bp.route("/<int:job_id>/toggle-status", methods=["POST"])
def toggle_status(job_id):
    """Toggle job status between active and closed."""
    try:
        job = Job.query.get_or_404(job_id)
        job.status = "closed" if job.status == "active" else "active"
        db.session.commit()
        flash(f'Job status updated to "{job.status}".', "info")
    except Exception as e:
        db.session.rollback()
        logger.error("Error toggling job status: %s", e)
        flash("Error updating job status.", "danger")

    return redirect(url_for("jobs.job_detail", job_id=job_id))
