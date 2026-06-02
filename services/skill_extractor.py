"""Skill extractor service using SpaCy NLP and a configurable skills database."""

import json
import logging
import os
import re

logger = logging.getLogger(__name__)


class SkillExtractor:
    """Extracts skills from resume text using NLP and pattern matching."""

    def __init__(self, skills_db_path=None):
        """Initialize the skill extractor.

        Args:
            skills_db_path: Path to the JSON skills database file.
        """
        self.nlp = None
        self.skills_db = {}
        self.all_skills = set()

        self._load_spacy()
        if skills_db_path and os.path.exists(skills_db_path):
            self._load_skills_database(skills_db_path)
        else:
            self._load_default_skills()

    def _load_spacy(self):
        """Load SpaCy NLP model."""
        try:
            import spacy

            self.nlp = spacy.load("en_core_web_sm")
            logger.info("SpaCy model loaded successfully.")
        except OSError:
            logger.warning("SpaCy model 'en_core_web_sm' not found. Using basic extraction.")
            self.nlp = None
        except Exception as e:
            logger.error("Error loading SpaCy: %s", e)
            self.nlp = None

    def _load_skills_database(self, path):
        """Load skills from JSON file."""
        try:
            with open(path, "r", encoding="utf-8") as f:
                self.skills_db = json.load(f)

            for category, skills_list in self.skills_db.items():
                for skill in skills_list:
                    self.all_skills.add(skill.lower())

            logger.info(
                "Loaded %d skills across %d categories.",
                len(self.all_skills),
                len(self.skills_db),
            )
        except Exception as e:
            logger.error("Error loading skills database: %s", e)
            self._load_default_skills()

    def _load_default_skills(self):
        """Load a default set of skills."""
        self.skills_db = {
            "programming_languages": [
                "Python", "Java", "JavaScript", "C++", "C#", "Go", "Rust", "Ruby",
                "Swift", "Kotlin", "TypeScript", "PHP", "R", "Scala", "Perl",
                "MATLAB", "Julia", "Dart", "Lua", "Haskell",
            ],
            "web_frameworks": [
                "React", "Angular", "Vue.js", "Django", "Flask", "Spring Boot",
                "Express.js", "Node.js", "FastAPI", "Ruby on Rails", "ASP.NET",
                "Next.js", "Svelte", "Laravel", "Gin",
            ],
            "databases": [
                "MySQL", "PostgreSQL", "MongoDB", "Redis", "Elasticsearch",
                "SQLite", "Oracle", "SQL Server", "Cassandra", "DynamoDB",
                "Firebase", "Neo4j", "InfluxDB", "MariaDB",
            ],
            "cloud_platforms": [
                "AWS", "Azure", "GCP", "Google Cloud", "Heroku", "DigitalOcean",
                "IBM Cloud", "Oracle Cloud", "Alibaba Cloud", "Vercel", "Netlify",
            ],
            "devops_tools": [
                "Docker", "Kubernetes", "Jenkins", "GitLab CI", "GitHub Actions",
                "Terraform", "Ansible", "Chef", "Puppet", "CircleCI",
                "ArgoCD", "Helm", "Prometheus", "Grafana", "Nagios",
            ],
            "ai_ml": [
                "TensorFlow", "PyTorch", "Scikit-Learn", "Keras", "OpenCV",
                "NLTK", "SpaCy", "Hugging Face", "XGBoost", "LightGBM",
                "Pandas", "NumPy", "SciPy", "Matplotlib", "Seaborn",
                "Transformers", "BERT", "GPT", "LLM", "RAG",
                "Computer Vision", "NLP", "Deep Learning", "Machine Learning",
                "Neural Networks", "Reinforcement Learning", "GANs",
            ],
            "data_engineering": [
                "Apache Spark", "Hadoop", "Kafka", "Airflow", "dbt",
                "Snowflake", "BigQuery", "Redshift", "Databricks", "Hive",
                "Presto", "Flink", "Storm", "NiFi", "ETL",
            ],
            "cybersecurity": [
                "Penetration Testing", "SIEM", "Firewall", "IDS/IPS",
                "Vulnerability Assessment", "Encryption", "PKI", "OAuth",
                "OWASP", "SOC", "Threat Intelligence", "Malware Analysis",
                "Forensics", "Wireshark", "Metasploit", "Burp Suite", "Nmap",
            ],
            "soft_skills": [
                "Leadership", "Communication", "Problem Solving", "Teamwork",
                "Critical Thinking", "Project Management", "Agile", "Scrum",
                "Time Management", "Adaptability", "Mentoring",
            ],
        }
        for category, skills_list in self.skills_db.items():
            for skill in skills_list:
                self.all_skills.add(skill.lower())

    def extract_skills(self, text):
        """Extract skills from resume text.

        Args:
            text: Raw resume text.

        Returns:
            dict with keys: skills (list), categorized_skills (dict), skill_count (int).
        """
        if not text:
            return {"skills": [], "categorized_skills": {}, "skill_count": 0}

        text_lower = text.lower()
        detected_skills = set()
        categorized = {}

        # Method 1: Pattern matching against skills database
        for category, skills_list in self.skills_db.items():
            cat_skills = []
            for skill in skills_list:
                skill_lower = skill.lower()
                # Use word boundary matching for short skill names
                if len(skill_lower) <= 3:
                    pattern = r"\b" + re.escape(skill_lower) + r"\b"
                    if re.search(pattern, text_lower):
                        detected_skills.add(skill)
                        cat_skills.append(skill)
                else:
                    if skill_lower in text_lower:
                        detected_skills.add(skill)
                        cat_skills.append(skill)
            if cat_skills:
                categorized[category] = cat_skills

        # Method 2: SpaCy NER-based extraction (supplementary)
        if self.nlp and text:
            try:
                # Process a limited portion of text
                doc = self.nlp(text[:10000])
                for ent in doc.ents:
                    if ent.label_ in ("ORG", "PRODUCT"):
                        ent_lower = ent.text.lower().strip()
                        if ent_lower in self.all_skills:
                            detected_skills.add(ent.text.strip())
            except Exception as e:
                logger.warning("SpaCy extraction error: %s", e)

        skills_list = sorted(list(detected_skills))
        return {
            "skills": skills_list,
            "categorized_skills": categorized,
            "skill_count": len(skills_list),
        }
