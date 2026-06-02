"""Resume classifier using Random Forest to categorize resumes."""

import logging

import numpy as np

logger = logging.getLogger(__name__)


class ResumeClassifier:
    """Classifies resumes into predefined categories using ML."""

    CATEGORIES = [
        "AI/ML",
        "Data Science",
        "Software Engineering",
        "Cloud Computing",
        "DevOps",
        "Cyber Security",
    ]

    # Keyword profiles for each category (used for training data generation)
    CATEGORY_KEYWORDS = {
        "AI/ML": [
            "machine learning", "deep learning", "neural network", "tensorflow",
            "pytorch", "keras", "nlp", "natural language processing", "computer vision",
            "reinforcement learning", "gans", "transformers", "bert", "gpt",
            "convolutional", "recurrent", "lstm", "attention mechanism", "fine-tuning",
            "hugging face", "model training", "inference", "mlops", "feature engineering",
            "artificial intelligence", "ai model", "llm", "large language model",
        ],
        "Data Science": [
            "data science", "data analysis", "statistics", "pandas", "numpy",
            "matplotlib", "seaborn", "tableau", "power bi", "jupyter",
            "exploratory data analysis", "hypothesis testing", "regression",
            "classification", "clustering", "a/b testing", "data visualization",
            "scikit-learn", "r programming", "sql", "data mining", "predictive",
            "analytics", "dashboard", "reporting", "business intelligence",
        ],
        "Software Engineering": [
            "software engineer", "full stack", "frontend", "backend", "react",
            "angular", "vue", "node.js", "express", "django", "flask", "spring",
            "java", "javascript", "typescript", "api", "rest", "graphql",
            "microservices", "design patterns", "agile", "scrum", "git",
            "ci/cd", "testing", "debugging", "code review", "software development",
            "web development", "mobile development", "android", "ios",
        ],
        "Cloud Computing": [
            "aws", "azure", "gcp", "google cloud", "cloud", "ec2", "s3",
            "lambda", "cloud formation", "cloud architecture", "serverless",
            "iaas", "paas", "saas", "migration", "cloud security",
            "vpc", "load balancer", "auto scaling", "cloud native",
            "multi-cloud", "hybrid cloud", "cloud storage", "cdn",
        ],
        "DevOps": [
            "devops", "docker", "kubernetes", "jenkins", "ci/cd", "pipeline",
            "terraform", "ansible", "helm", "prometheus", "grafana", "monitoring",
            "infrastructure as code", "iac", "configuration management",
            "continuous integration", "continuous deployment", "site reliability",
            "sre", "linux", "shell scripting", "automation", "orchestration",
            "nginx", "apache", "load balancing", "containerization",
        ],
        "Cyber Security": [
            "cyber security", "penetration testing", "ethical hacking", "siem",
            "firewall", "intrusion detection", "vulnerability", "encryption",
            "security audit", "compliance", "iso 27001", "nist", "soc",
            "incident response", "threat intelligence", "malware", "forensics",
            "owasp", "network security", "application security", "zero trust",
            "identity management", "access control", "pki", "cryptography",
        ],
    }

    def __init__(self):
        """Initialize the classifier and train it."""
        self.model = None
        self.vectorizer = None
        self._train_model()

    def _train_model(self):
        """Train the Random Forest classifier on synthetic keyword profiles."""
        try:
            from sklearn.ensemble import RandomForestClassifier
            from sklearn.feature_extraction.text import TfidfVectorizer

            # Generate synthetic training data
            texts = []
            labels = []

            for category, keywords in self.CATEGORY_KEYWORDS.items():
                # Create multiple synthetic documents per category
                for i in range(20):
                    # Randomly select subset of keywords to create variation
                    np.random.seed(i + hash(category) % 10000)
                    n_keywords = max(5, len(keywords) // 2)
                    selected = np.random.choice(keywords, size=min(n_keywords, len(keywords)), replace=False)
                    doc = " ".join(selected) + " " + " ".join(keywords)
                    texts.append(doc)
                    labels.append(category)

            self.vectorizer = TfidfVectorizer(
                max_features=3000,
                stop_words="english",
                ngram_range=(1, 2),
            )
            X = self.vectorizer.fit_transform(texts)

            self.model = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=10,
            )
            self.model.fit(X, labels)

            logger.info("Resume classifier trained successfully.")
        except Exception as e:
            logger.error("Failed to train classifier: %s", e)
            self.model = None

    def classify(self, resume_text):
        """Classify a resume into a category.

        Args:
            resume_text: Raw text of the resume.

        Returns:
            dict with keys: category, confidence, all_scores.
        """
        if not self.model or not self.vectorizer:
            return self._fallback_classify(resume_text)

        try:
            X = self.vectorizer.transform([resume_text])
            predicted = self.model.predict(X)[0]
            probabilities = self.model.predict_proba(X)[0]

            all_scores = {}
            for cat, prob in zip(self.model.classes_, probabilities):
                all_scores[cat] = round(float(prob * 100), 1)

            confidence = round(float(max(probabilities) * 100), 1)

            logger.info("Classified as: %s (confidence: %.1f%%)", predicted, confidence)
            return {
                "category": predicted,
                "confidence": confidence,
                "all_scores": all_scores,
            }
        except Exception as e:
            logger.error("Classification error: %s", e)
            return self._fallback_classify(resume_text)

    def _fallback_classify(self, resume_text):
        """Fallback keyword-based classification when ML model is unavailable."""
        if not resume_text:
            return {
                "category": "Unclassified",
                "confidence": 0.0,
                "all_scores": {},
            }

        text_lower = resume_text.lower()
        scores = {}

        for category, keywords in self.CATEGORY_KEYWORDS.items():
            count = sum(1 for kw in keywords if kw in text_lower)
            scores[category] = count

        if scores:
            best_category = max(scores, key=scores.get)
            total = sum(scores.values()) or 1
            confidence = round((scores[best_category] / total) * 100, 1)

            all_scores = {}
            for cat, score in scores.items():
                all_scores[cat] = round((score / total) * 100, 1)

            return {
                "category": best_category,
                "confidence": confidence,
                "all_scores": all_scores,
            }

        return {
            "category": "Software Engineering",
            "confidence": 50.0,
            "all_scores": {cat: 0.0 for cat in self.CATEGORIES},
        }
