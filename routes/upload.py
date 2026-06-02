"""Resume upload routes — handles file upload, parsing, and analysis pipeline."""

import json
import logging
import os

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename

from models import db
from models.candidate import Candidate
from models.job import Job
from models.resume import ResumeAnalysis
from services.ats_scorer import ATSScorer
from services.resume_classifier import ResumeClassifier
from services.resume_matcher import ResumeMatcher
from services.resume_parser import ResumeParser
from services.skill_extractor import SkillExtractor
from services.skill_gap_analyzer import SkillGapAnalyzer

logger = logging.getLogger(__name__)

upload_bp = Blueprint("upload", __name__, url_prefix="/upload")

# Initialize services (lazy)
_parser = None
_skill_extractor = None
_matcher = None
_ats_scorer = None
_classifier = None
_gap_analyzer = None


def _get_services():
    """Lazily initialize all AI/ML services."""
    global _parser, _skill_extractor, _matcher, _ats_scorer, _classifier, _gap_analyzer

    if _parser is None:
        _parser = ResumeParser()
    if _skill_extractor is None:
        skills_db_path = current_app.config.get("SKILLS_DB_PATH")
        _skill_extractor = SkillExtractor(skills_db_path)
    if _matcher is None:
        _matcher = ResumeMatcher(
            model_name=current_app.config.get("SENTENCE_TRANSFORMER_MODEL", "all-MiniLM-L6-v2"),
            semantic_weight=current_app.config.get("SEMANTIC_WEIGHT", 0.7),
            tfidf_weight=current_app.config.get("TFIDF_WEIGHT", 0.3),
        )
    if _ats_scorer is None:
        _ats_scorer = ATSScorer()
    if _classifier is None:
        _classifier = ResumeClassifier()
    if _gap_analyzer is None:
        _gap_analyzer = SkillGapAnalyzer()

    return _parser, _skill_extractor, _matcher, _ats_scorer, _classifier, _gap_analyzer


def allowed_file(filename):
    """Check if a file has an allowed extension."""
    allowed = current_app.config.get("ALLOWED_EXTENSIONS", {"pdf", "docx"})
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed


@upload_bp.route("/", methods=["GET", "POST"])
def upload_resumes():
    """Handle resume upload and processing."""
    jobs = Job.query.filter_by(status="active").order_by(Job.created_at.desc()).all()

    if request.method == "POST":
        job_id = request.form.get("job_id")
        if not job_id:
            flash("Please select a job opening.", "danger")
            return render_template("upload.html", jobs=jobs)

        job = Job.query.get(job_id)
        if not job:
            flash("Selected job not found.", "danger")
            return render_template("upload.html", jobs=jobs)

        files = request.files.getlist("resumes")
        if not files or all(f.filename == "" for f in files):
            flash("Please select at least one resume file.", "danger")
            return render_template("upload.html", jobs=jobs)

        # Ensure upload folder exists
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_folder, exist_ok=True)

        # Initialize services
        parser, skill_extractor, matcher, ats_scorer, classifier, gap_analyzer = _get_services()

        success_count = 0
        error_count = 0

        for file in files:
            if file.filename == "":
                continue

            if not allowed_file(file.filename):
                flash(f'Invalid file type: {file.filename}. Only PDF and DOCX allowed.', "warning")
                error_count += 1
                continue

            try:
                # Secure and save the file
                filename = secure_filename(file.filename)
                filepath = os.path.join(upload_folder, filename)

                # Handle duplicate filenames
                base, ext = os.path.splitext(filename)
                counter = 1
                while os.path.exists(filepath):
                    filename = f"{base}_{counter}{ext}"
                    filepath = os.path.join(upload_folder, filename)
                    counter += 1

                file.save(filepath)
                logger.info("File saved: %s", filename)

                # Step 1: Parse resume
                parsed = parser.parse_file(filepath)
                if not parsed.get("raw_text"):
                    flash(f'Could not extract text from {filename}.', "warning")
                    error_count += 1
                    continue

                # Step 2: Extract skills
                skill_result = skill_extractor.extract_skills(parsed["raw_text"])
                extracted_skills = skill_result.get("skills", [])

                # Step 3: Create candidate record
                candidate = Candidate(
                    name=parsed.get("name", "Unknown"),
                    email=parsed.get("email", ""),
                    phone=parsed.get("phone", ""),
                    education=parsed.get("education", "Not specified"),
                    experience_years=parsed.get("experience_years", 0),
                    resume_filename=filename,
                    raw_text=parsed.get("raw_text", ""),
                )
                candidate.set_skills_list(extracted_skills)
                candidate.set_certifications_list(parsed.get("certifications", []))
                candidate.set_projects_list(parsed.get("projects", []))

                db.session.add(candidate)
                db.session.flush()  # Get the candidate ID

                # Step 4: Match resume against job
                match_result = matcher.match(parsed["raw_text"], job.description)

                # Step 5: Calculate ATS score
                candidate_data = {
                    "raw_text": parsed["raw_text"],
                    "skills": extracted_skills,
                    "education": parsed.get("education", ""),
                    "experience_years": parsed.get("experience_years", 0),
                    "email": parsed.get("email", ""),
                    "phone": parsed.get("phone", ""),
                    "certifications": parsed.get("certifications", []),
                    "projects": parsed.get("projects", []),
                }
                job_data = {
                    "description": job.description,
                    "required_skills": job.get_required_skills_list(),
                    "min_experience": job.min_experience,
                    "min_education": job.min_education,
                }
                ats_result = ats_scorer.calculate_ats_score(candidate_data, job_data)

                # Step 6: Classify resume
                classification = classifier.classify(parsed["raw_text"])

                # Step 7: Skill gap analysis
                gap_result = gap_analyzer.analyze(
                    job.get_required_skills_list(),
                    extracted_skills,
                )

                # Step 8: Create analysis record
                analysis = ResumeAnalysis(
                    candidate_id=candidate.id,
                    job_id=job.id,
                    ats_score=ats_result["ats_score"],
                    match_score=match_result["match_score"],
                    tfidf_score=match_result["tfidf_score"],
                    semantic_score=match_result["semantic_score"],
                    category=classification["category"],
                )
                analysis.set_skill_gap(gap_result)
                analysis.set_recommendations(ats_result["recommendations"])
                analysis.set_ats_breakdown(ats_result["breakdown"])

                db.session.add(analysis)
                db.session.commit()
                success_count += 1

                logger.info(
                    "Processed: %s → ATS: %.1f, Match: %.1f, Category: %s",
                    filename,
                    ats_result["ats_score"],
                    match_result["match_score"],
                    classification["category"],
                )

            except Exception as e:
                db.session.rollback()
                logger.error("Error processing %s: %s", file.filename, str(e))
                flash(f'Error processing {file.filename}: {str(e)}', "danger")
                error_count += 1

        if success_count > 0:
            flash(
                f"Successfully processed {success_count} resume(s)!",
                "success",
            )
        if error_count > 0:
            flash(f"{error_count} file(s) had errors.", "warning")

        return redirect(url_for("analysis.candidates", job_id=job_id))

    return render_template("upload.html", jobs=jobs)
