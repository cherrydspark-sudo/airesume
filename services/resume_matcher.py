"""Resume matching service using TF-IDF + Cosine Similarity and Sentence Transformers."""

import logging

import numpy as np

logger = logging.getLogger(__name__)


class ResumeMatcher:
    """Matches resumes against job descriptions using TF-IDF and semantic similarity."""

    def __init__(self, model_name="all-MiniLM-L6-v2", semantic_weight=0.7, tfidf_weight=0.3):
        """Initialize the resume matcher.

        Args:
            model_name: Sentence Transformer model name.
            semantic_weight: Weight for semantic similarity (default 0.7).
            tfidf_weight: Weight for TF-IDF similarity (default 0.3).
        """
        self.model_name = model_name
        self.semantic_weight = semantic_weight
        self.tfidf_weight = tfidf_weight
        self.sentence_model = None
        self._load_sentence_transformer()

    def _load_sentence_transformer(self):
        """Load the Sentence Transformer model."""
        try:
            from sentence_transformers import SentenceTransformer

            self.sentence_model = SentenceTransformer(self.model_name)
            logger.info("Sentence Transformer '%s' loaded.", self.model_name)
        except Exception as e:
            logger.error("Failed to load Sentence Transformer: %s", e)
            self.sentence_model = None

    def calculate_tfidf_similarity(self, resume_text, job_description):
        """Calculate TF-IDF cosine similarity between resume and job description.

        Args:
            resume_text: Raw resume text.
            job_description: Job description text.

        Returns:
            float: Similarity score between 0 and 100.
        """
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.metrics.pairwise import cosine_similarity

            if not resume_text or not job_description:
                return 0.0

            vectorizer = TfidfVectorizer(
                stop_words="english",
                max_features=5000,
                ngram_range=(1, 2),
            )
            tfidf_matrix = vectorizer.fit_transform([resume_text, job_description])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return round(float(similarity * 100), 2)
        except Exception as e:
            logger.error("TF-IDF similarity error: %s", e)
            return 0.0

    def calculate_semantic_similarity(self, resume_text, job_description):
        """Calculate semantic similarity using Sentence Transformers.

        Args:
            resume_text: Raw resume text.
            job_description: Job description text.

        Returns:
            float: Similarity score between 0 and 100.
        """
        if not self.sentence_model:
            logger.warning("Sentence Transformer not available; returning 0.")
            return 0.0

        try:
            # Truncate texts to avoid memory issues
            resume_truncated = resume_text[:2000]
            job_truncated = job_description[:2000]

            embeddings = self.sentence_model.encode(
                [resume_truncated, job_truncated],
                convert_to_numpy=True,
                show_progress_bar=False,
            )

            # Cosine similarity
            similarity = np.dot(embeddings[0], embeddings[1]) / (
                np.linalg.norm(embeddings[0]) * np.linalg.norm(embeddings[1])
            )
            # Clamp to [0, 1] and convert to percentage
            similarity = max(0.0, min(1.0, float(similarity)))
            return round(similarity * 100, 2)
        except Exception as e:
            logger.error("Semantic similarity error: %s", e)
            return 0.0

    def match(self, resume_text, job_description):
        """Calculate the final match score combining TF-IDF and semantic similarity.

        Final score = (semantic_weight * semantic_score) + (tfidf_weight * tfidf_score)

        Args:
            resume_text: Raw resume text.
            job_description: Job description text.

        Returns:
            dict with keys: tfidf_score, semantic_score, match_score.
        """
        tfidf_score = self.calculate_tfidf_similarity(resume_text, job_description)
        semantic_score = self.calculate_semantic_similarity(resume_text, job_description)

        match_score = round(
            (self.semantic_weight * semantic_score) + (self.tfidf_weight * tfidf_score),
            2,
        )

        logger.info(
            "Match scores — TF-IDF: %.2f, Semantic: %.2f, Combined: %.2f",
            tfidf_score,
            semantic_score,
            match_score,
        )

        return {
            "tfidf_score": tfidf_score,
            "semantic_score": semantic_score,
            "match_score": match_score,
        }
