"""Application configuration module."""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration class."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "airesume-secret-key-2024-change-in-production")

    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'airesume.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File Upload
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    ALLOWED_EXTENSIONS = {"pdf", "docx"}

    # Logging
    LOG_FOLDER = os.path.join(BASE_DIR, "logs")
    LOG_LEVEL = "INFO"

    # ML Model Settings
    SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"
    SEMANTIC_WEIGHT = 0.7
    TFIDF_WEIGHT = 0.3

    # Skills database
    SKILLS_DB_PATH = os.path.join(BASE_DIR, "data", "skills_database.json")


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = True


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG = False


class TestingConfig(Config):
    """Testing configuration."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    WTF_CSRF_ENABLED = False


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}
