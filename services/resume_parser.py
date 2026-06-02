"""Resume parser service for extracting text and metadata from PDF/DOCX files."""

import logging
import os
import re

logger = logging.getLogger(__name__)


class ResumeParser:
    """Parses PDF and DOCX resumes to extract text and candidate information."""

    # Regex patterns for extraction
    EMAIL_PATTERN = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
    PHONE_PATTERN = re.compile(
        r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}"
    )
    EDUCATION_KEYWORDS = [
        "ph.d", "phd", "doctorate", "master's", "masters", "m.s.", "m.sc", "msc",
        "m.tech", "mtech", "mba", "bachelor's", "bachelors", "b.s.", "b.sc", "bsc",
        "b.tech", "btech", "b.e.", "be", "associate", "diploma", "certification",
        "computer science", "information technology", "engineering", "data science",
        "artificial intelligence", "machine learning", "mathematics", "statistics",
    ]
    EXPERIENCE_PATTERN = re.compile(
        r"(\d{1,2})\+?\s*(?:years?|yrs?)\s*(?:of)?\s*(?:experience|exp)?",
        re.IGNORECASE,
    )
    CERTIFICATION_KEYWORDS = [
        "aws certified", "azure certified", "google cloud certified", "gcp certified",
        "cisco certified", "ccna", "ccnp", "ccie", "comptia", "security+", "network+",
        "pmp", "scrum master", "csm", "cissp", "ceh", "oscp", "itil",
        "terraform certified", "kubernetes certified", "cka", "ckad",
        "oracle certified", "red hat certified", "rhce", "rhcsa",
        "data engineer", "machine learning engineer", "deep learning",
        "tensorflow developer", "pytorch", "hadoop", "spark",
    ]
    SECTION_HEADERS = {
        "education": ["education", "academic", "qualification", "degree"],
        "experience": ["experience", "employment", "work history", "professional"],
        "skills": ["skills", "technical skills", "competencies", "technologies"],
        "projects": ["projects", "project work", "academic projects", "personal projects"],
        "certifications": [
            "certifications", "certificates", "professional certifications",
            "licenses", "credentials",
        ],
    }

    def parse_file(self, filepath):
        """Parse a resume file and extract all information.

        Args:
            filepath: Path to the resume file (PDF or DOCX).

        Returns:
            dict with keys: raw_text, name, email, phone, education,
                  experience_years, certifications, projects.
        """
        ext = os.path.splitext(filepath)[1].lower()
        raw_text = ""

        try:
            if ext == ".pdf":
                raw_text = self._parse_pdf(filepath)
            elif ext == ".docx":
                raw_text = self._parse_docx(filepath)
            else:
                logger.warning("Unsupported file format: %s", ext)
                return self._empty_result()
        except Exception as e:
            logger.error("Error parsing file %s: %s", filepath, str(e))
            return self._empty_result()

        if not raw_text.strip():
            logger.warning("No text extracted from %s", filepath)
            return self._empty_result()

        result = {
            "raw_text": raw_text,
            "name": self._extract_name(raw_text),
            "email": self._extract_email(raw_text),
            "phone": self._extract_phone(raw_text),
            "education": self._extract_education(raw_text),
            "experience_years": self._extract_experience_years(raw_text),
            "certifications": self._extract_certifications(raw_text),
            "projects": self._extract_projects(raw_text),
        }

        logger.info("Successfully parsed resume: %s", os.path.basename(filepath))
        return result

    def _parse_pdf(self, filepath):
        """Extract text from a PDF file using pdfplumber with PyPDF2 fallback."""
        text = ""
        try:
            import pdfplumber

            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.warning("pdfplumber failed for %s: %s. Trying PyPDF2.", filepath, e)

        if not text.strip():
            try:
                from PyPDF2 import PdfReader

                reader = PdfReader(filepath)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            except Exception as e:
                logger.error("PyPDF2 also failed for %s: %s", filepath, e)

        return text

    def _parse_docx(self, filepath):
        """Extract text from a DOCX file."""
        try:
            from docx import Document

            doc = Document(filepath)
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            return "\n".join(paragraphs)
        except Exception as e:
            logger.error("Error parsing DOCX %s: %s", filepath, e)
            return ""

    def _extract_name(self, text):
        """Extract candidate name from the resume text.

        Heuristic: the first non-empty line that is short and looks like a name.
        """
        lines = text.strip().split("\n")
        for line in lines[:5]:
            line = line.strip()
            if not line:
                continue
            # Skip lines that look like contact info or section headers
            if self.EMAIL_PATTERN.search(line):
                continue
            if self.PHONE_PATTERN.search(line):
                continue
            if any(kw in line.lower() for kw in ["resume", "curriculum", "cv", "objective"]):
                continue
            # Name lines are typically short (2-5 words)
            words = line.split()
            if 1 <= len(words) <= 5 and all(w[0].isupper() or w[0] == '.' for w in words if w):
                # Filter out lines with too many numbers
                if not re.search(r"\d{3,}", line):
                    return line
        return "Unknown Candidate"

    def _extract_email(self, text):
        """Extract email address."""
        match = self.EMAIL_PATTERN.search(text)
        return match.group(0) if match else ""

    def _extract_phone(self, text):
        """Extract phone number."""
        match = self.PHONE_PATTERN.search(text)
        if match:
            phone = match.group(0).strip()
            # Validate: should have at least 7 digits
            digits = re.sub(r"\D", "", phone)
            if len(digits) >= 7:
                return phone
        return ""

    def _extract_education(self, text):
        """Extract education information."""
        text_lower = text.lower()
        found_education = []

        # Check for degree keywords
        degree_patterns = [
            (r"ph\.?d\.?|doctorate", "Ph.D."),
            (r"m\.?s\.?c?\.?|master'?s?|m\.?tech|mba", "Master's"),
            (r"b\.?s\.?c?\.?|bachelor'?s?|b\.?tech|b\.?e\.?", "Bachelor's"),
            (r"associate'?s?|diploma", "Associate/Diploma"),
        ]

        for pattern, degree_name in degree_patterns:
            if re.search(pattern, text_lower):
                found_education.append(degree_name)

        # Extract education section content
        edu_section = self._extract_section(text, "education")
        if edu_section:
            # Try to get institution/field info from section
            lines = edu_section.strip().split("\n")
            for line in lines[:4]:
                line = line.strip()
                if line and len(line) > 5 and not line.startswith(("-", "•", "*")):
                    if any(kw in line.lower() for kw in self.EDUCATION_KEYWORDS):
                        if line not in found_education:
                            found_education.append(line)

        if found_education:
            return " | ".join(found_education[:3])
        return "Not specified"

    def _extract_experience_years(self, text):
        """Extract years of experience."""
        matches = self.EXPERIENCE_PATTERN.findall(text)
        if matches:
            years = [int(m) for m in matches]
            return float(max(years))

        # Fallback: count date ranges
        date_ranges = re.findall(
            r"(20\d{2}|19\d{2})\s*[-–—to]+\s*(20\d{2}|19\d{2}|present|current|now)",
            text,
            re.IGNORECASE,
        )
        if date_ranges:
            total_years = 0
            for start, end in date_ranges:
                start_year = int(start)
                if end.lower() in ("present", "current", "now"):
                    end_year = 2026
                else:
                    end_year = int(end)
                total_years += max(0, end_year - start_year)
            return float(min(total_years, 40))

        return 0.0

    def _extract_certifications(self, text):
        """Extract certifications from resume text."""
        certs = []
        text_lower = text.lower()

        for cert_kw in self.CERTIFICATION_KEYWORDS:
            if cert_kw.lower() in text_lower:
                certs.append(cert_kw.title())

        # Also check the certifications section
        cert_section = self._extract_section(text, "certifications")
        if cert_section:
            lines = cert_section.strip().split("\n")
            for line in lines[:10]:
                line = line.strip().lstrip("-•* ")
                if line and len(line) > 3:
                    if line not in certs:
                        certs.append(line)

        return list(set(certs))[:10]

    def _extract_projects(self, text):
        """Extract project names from resume text."""
        projects = []
        proj_section = self._extract_section(text, "projects")
        if proj_section:
            lines = proj_section.strip().split("\n")
            for line in lines[:15]:
                line = line.strip().lstrip("-•* ")
                if line and 3 < len(line) < 200:
                    # Only take the first part (project title)
                    title = line.split("–")[0].split("-")[0].split(":")[0].strip()
                    if title and len(title) > 3:
                        projects.append(title)

        return projects[:8]

    def _extract_section(self, text, section_name):
        """Extract text belonging to a specific resume section."""
        headers = self.SECTION_HEADERS.get(section_name, [])
        lines = text.split("\n")
        section_text = []
        in_section = False

        for line in lines:
            line_lower = line.strip().lower()

            # Check if this line is a section header we're looking for
            if any(h in line_lower for h in headers) and len(line.strip()) < 50:
                in_section = True
                continue

            # Check if we've hit a different section header
            if in_section:
                is_other_header = False
                for other_section, other_headers in self.SECTION_HEADERS.items():
                    if other_section != section_name:
                        if any(h in line_lower for h in other_headers) and len(line.strip()) < 50:
                            is_other_header = True
                            break
                if is_other_header:
                    break
                if line.strip():
                    section_text.append(line)

        return "\n".join(section_text)

    def _empty_result(self):
        """Return an empty result dictionary."""
        return {
            "raw_text": "",
            "name": "Unknown",
            "email": "",
            "phone": "",
            "education": "Not specified",
            "experience_years": 0.0,
            "certifications": [],
            "projects": [],
        }
