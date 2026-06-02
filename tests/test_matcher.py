"""Unit tests for resume matcher service."""

import pytest

from services.resume_matcher import ResumeMatcher


@pytest.fixture
def matcher():
    """Create a ResumeMatcher instance (without loading the Sentence Transformer)."""
    m = ResumeMatcher.__new__(ResumeMatcher)
    m.model_name = "all-MiniLM-L6-v2"
    m.semantic_weight = 0.7
    m.tfidf_weight = 0.3
    m.sentence_model = None  # Skip model loading for fast tests
    return m


class TestResumeMatcher:
    """Tests for the ResumeMatcher class."""

    def test_tfidf_similarity_identical(self, matcher):
        """Test TF-IDF with identical texts produces high similarity."""
        text = "Python developer with machine learning and deep learning experience"
        score = matcher.calculate_tfidf_similarity(text, text)
        assert score >= 90

    def test_tfidf_similarity_different(self, matcher):
        """Test TF-IDF with completely different texts."""
        text1 = "Python machine learning tensorflow keras deep learning"
        text2 = "Cooking recipes Italian cuisine pasta spaghetti"
        score = matcher.calculate_tfidf_similarity(text1, text2)
        assert score < 30

    def test_tfidf_similarity_empty(self, matcher):
        """Test TF-IDF with empty inputs."""
        assert matcher.calculate_tfidf_similarity("", "some text") == 0.0
        assert matcher.calculate_tfidf_similarity("some text", "") == 0.0

    def test_semantic_similarity_no_model(self, matcher):
        """Test semantic similarity returns 0 when model is not loaded."""
        score = matcher.calculate_semantic_similarity("text1", "text2")
        assert score == 0.0

    def test_match_combined_score(self, matcher):
        """Test combined match score calculation."""
        result = matcher.match(
            "Python developer with experience in machine learning",
            "Looking for a Python developer skilled in machine learning",
        )
        assert "tfidf_score" in result
        assert "semantic_score" in result
        assert "match_score" in result
        assert result["match_score"] >= 0

    def test_match_weights(self, matcher):
        """Test that match score respects configured weights."""
        # With no semantic model, semantic_score = 0
        result = matcher.match(
            "Python machine learning developer",
            "Python machine learning developer",
        )
        # match_score should be 0.3 * tfidf + 0.7 * 0
        assert result["match_score"] == round(0.3 * result["tfidf_score"], 2)
