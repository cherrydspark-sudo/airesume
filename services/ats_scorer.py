"""ATS (Applicant Tracking System) scoring engine."""

import logging
import re

logger = logging.getLogger(__name__)


class ATSScorer:
    """Calculates ATS scores based on multiple criteria with improvement recommendations."""

    # Weight distribution for ATS score components
    WEIGHTS = {
        "keyword_match": 0.30,
        "skill_coverage": 0.25,
        "education": 0.15,
        "experience": 0.15,
        "completeness": 0.15,
    }

    EDUCATION_LEVELS = {
        "ph.d": 100,
        "phd": 100,
        "doctorate": 100,
        "master": 90,
        "m.s.": 90,
        "m.sc": 90,
        "mba": 85,
        "m.tech": 90,
        "bachelor": 75,
        "b.s.": 75,
        "b.sc": 75,
        "b.tech": 75,
        "b.e.": 75,
        "associate": 50,
        "diploma": 40,
    }

    def calculate_ats_score(self, candidate_data, job_data):
        """Calculate the ATS score for a candidate against a job.

        Args:
            candidate_data: dict with keys: raw_text, skills (list), education,
                          experience_years, email, phone, certifications, projects.
            job_data: dict with keys: description, required_skills (list),
                     min_experience, min_education.

        Returns:
            dict with keys: ats_score, breakdown, recommendations.
        """
        breakdown = {}
        recommendations = []

        # 1. Keyword Match Score (30%)
        keyword_score = self._keyword_match_score(
            candidate_data.get("raw_text", ""),
            job_data.get("description", ""),
        )
        breakdown["keyword_match"] = round(keyword_score, 1)

        # 2. Skill Coverage Score (25%)
        skill_score, missing_skills = self._skill_coverage_score(
            candidate_data.get("skills", []),
            job_data.get("required_skills", []),
        )
        breakdown["skill_coverage"] = round(skill_score, 1)

        if missing_skills:
            recommendations.append(
                f"Add these missing skills to your resume: {', '.join(missing_skills[:5])}"
            )

        # 3. Education Score (15%)
        edu_score = self._education_score(
            candidate_data.get("education", ""),
            job_data.get("min_education", "Bachelor's"),
        )
        breakdown["education"] = round(edu_score, 1)

        if edu_score < 60:
            recommendations.append(
                "Consider highlighting relevant education, degrees, or certifications."
            )

        # 4. Experience Score (15%)
        exp_score = self._experience_score(
            candidate_data.get("experience_years", 0),
            job_data.get("min_experience", 0),
        )
        breakdown["experience"] = round(exp_score, 1)

        if exp_score < 60:
            recommendations.append(
                "Emphasize years of experience and quantifiable achievements."
            )

        # 5. Completeness Score (15%)
        completeness_score = self._completeness_score(candidate_data)
        breakdown["completeness"] = round(completeness_score, 1)

        if completeness_score < 70:
            recommendations.append(
                "Ensure your resume includes email, phone, education, skills, and projects sections."
            )

        # Calculate weighted total
        ats_score = (
            keyword_score * self.WEIGHTS["keyword_match"]
            + skill_score * self.WEIGHTS["skill_coverage"]
            + edu_score * self.WEIGHTS["education"]
            + exp_score * self.WEIGHTS["experience"]
            + completeness_score * self.WEIGHTS["completeness"]
        )
        ats_score = round(min(100, max(0, ats_score)), 1)

        # Add general recommendations based on overall score
        if ats_score < 40:
            recommendations.append(
                "Your resume needs significant improvement. Tailor it to the job description."
            )
        elif ats_score < 60:
            recommendations.append(
                "Your resume is a moderate match. Focus on aligning skills and keywords."
            )
        elif ats_score < 80:
            recommendations.append(
                "Good match! Consider adding more relevant project examples."
            )

        if not candidate_data.get("certifications"):
            recommendations.append(
                "Adding relevant certifications can strengthen your profile."
            )

        logger.info("ATS Score: %.1f", ats_score)
        return {
            "ats_score": ats_score,
            "breakdown": breakdown,
            "recommendations": recommendations,
        }

    def _keyword_match_score(self, resume_text, job_description):
        """Score based on keyword overlap between resume and job description."""
        if not resume_text or not job_description:
            return 0.0

        # Extract meaningful words (non-stopwords, 3+ chars)
        stopwords = {
            "the", "and", "for", "are", "but", "not", "you", "all", "can",
            "had", "her", "was", "one", "our", "out", "has", "have", "been",
            "will", "with", "this", "that", "from", "they", "were", "been",
            "would", "there", "their", "what", "about", "which", "when",
            "make", "like", "time", "just", "know", "take", "people", "into",
            "year", "your", "good", "some", "could", "them", "than", "other",
        }

        def extract_keywords(text):
            words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())
            return set(w for w in words if w not in stopwords)

        resume_keywords = extract_keywords(resume_text)
        job_keywords = extract_keywords(job_description)

        if not job_keywords:
            return 0.0

        overlap = resume_keywords & job_keywords
        score = (len(overlap) / len(job_keywords)) * 100
        return min(100, score)

    def _skill_coverage_score(self, candidate_skills, required_skills):
        """Score based on how many required skills the candidate has."""
        if not required_skills:
            return 80.0, []

        candidate_skills_lower = {s.lower().strip() for s in candidate_skills}
        required_skills_lower = [s.lower().strip() for s in required_skills]

        matched = 0
        missing = []

        for skill in required_skills_lower:
            # Check for exact or partial match
            found = False
            for cs in candidate_skills_lower:
                if skill in cs or cs in skill:
                    found = True
                    break
            if found:
                matched += 1
            else:
                missing.append(skill)

        score = (matched / len(required_skills_lower)) * 100 if required_skills_lower else 0
        return min(100, score), missing

    def _education_score(self, education_text, min_education):
        """Score based on education level."""
        if not education_text:
            return 30.0

        edu_lower = education_text.lower()
        candidate_level = 0

        for keyword, level in self.EDUCATION_LEVELS.items():
            if keyword in edu_lower:
                candidate_level = max(candidate_level, level)

        if candidate_level == 0:
            return 40.0

        # Compare with required minimum
        min_edu_lower = min_education.lower() if min_education else "bachelor"
        required_level = 75  # Default to bachelor's level

        for keyword, level in self.EDUCATION_LEVELS.items():
            if keyword in min_edu_lower:
                required_level = level
                break

        if candidate_level >= required_level:
            return 100.0
        else:
            return max(30, (candidate_level / required_level) * 100)

    def _experience_score(self, candidate_years, min_years):
        """Score based on years of experience."""
        if min_years <= 0:
            return 80.0 if candidate_years > 0 else 50.0

        if candidate_years >= min_years:
            # Bonus for exceeding requirements (up to 100)
            return min(100, 80 + (candidate_years - min_years) * 5)
        else:
            return max(20, (candidate_years / min_years) * 80)

    def _completeness_score(self, candidate_data):
        """Score based on resume completeness."""
        checks = {
            "has_email": bool(candidate_data.get("email")),
            "has_phone": bool(candidate_data.get("phone")),
            "has_education": bool(
                candidate_data.get("education")
                and candidate_data["education"] != "Not specified"
            ),
            "has_skills": bool(candidate_data.get("skills")),
            "has_experience": candidate_data.get("experience_years", 0) > 0,
            "has_certifications": bool(candidate_data.get("certifications")),
            "has_projects": bool(candidate_data.get("projects")),
            "has_sufficient_text": len(candidate_data.get("raw_text", "")) > 200,
        }

        completed = sum(1 for v in checks.values() if v)
        return (completed / len(checks)) * 100
