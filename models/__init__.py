"""Database models package."""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from models.job import Job  # noqa: E402, F401
from models.candidate import Candidate  # noqa: E402, F401
from models.resume import ResumeAnalysis  # noqa: E402, F401
