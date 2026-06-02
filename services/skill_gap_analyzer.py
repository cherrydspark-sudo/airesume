"""Skill gap analysis service."""

import logging

logger = logging.getLogger(__name__)


class SkillGapAnalyzer:
    """Analyzes the gap between required job skills and candidate skills."""

    def analyze(self, required_skills, candidate_skills):
        """Perform skill gap analysis.

        Args:
            required_skills: List of skills required for the job.
            candidate_skills: List of skills the candidate has.

        Returns:
            dict with keys: required_skills, detected_skills, missing_skills,
                  matching_skills, coverage_percentage, gap_details.
        """
        if not required_skills:
            return {
                "required_skills": [],
                "detected_skills": candidate_skills,
                "missing_skills": [],
                "matching_skills": candidate_skills,
                "coverage_percentage": 100.0,
                "gap_details": [],
            }

        required_lower = {s.lower().strip(): s for s in required_skills}
        candidate_lower = {s.lower().strip(): s for s in candidate_skills}

        matching = []
        missing = []
        gap_details = []

        for req_lower, req_original in required_lower.items():
            found = False
            matched_skill = None

            for cand_lower, cand_original in candidate_lower.items():
                # Exact match or substring match
                if req_lower == cand_lower or req_lower in cand_lower or cand_lower in req_lower:
                    found = True
                    matched_skill = cand_original
                    break

            if found:
                matching.append(req_original)
                gap_details.append({
                    "skill": req_original,
                    "status": "matched",
                    "candidate_skill": matched_skill,
                })
            else:
                missing.append(req_original)
                gap_details.append({
                    "skill": req_original,
                    "status": "missing",
                    "candidate_skill": None,
                })

        total_required = len(required_lower)
        coverage = round((len(matching) / total_required * 100), 1) if total_required else 100.0

        logger.info(
            "Skill gap: %d/%d matched (%.1f%% coverage)",
            len(matching),
            total_required,
            coverage,
        )

        return {
            "required_skills": list(required_lower.values()),
            "detected_skills": list(candidate_lower.values()),
            "missing_skills": missing,
            "matching_skills": matching,
            "coverage_percentage": coverage,
            "gap_details": gap_details,
        }
