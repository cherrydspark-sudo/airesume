"""AI Resume Screening System — Flask Application Entry Point."""

import logging
import os
import sys

from flask import Flask

from config import config_map


def create_app(config_name=None):
    """Create and configure the Flask application.

    Args:
        config_name: Configuration name ('development', 'production', 'testing').

    Returns:
        Configured Flask application instance.
    """
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(__name__)
    app.config.from_object(config_map.get(config_name, config_map["development"]))

    # Ensure required directories exist
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(app.config["LOG_FOLDER"], exist_ok=True)
    os.makedirs(os.path.join(app.instance_path), exist_ok=True)

    # Configure logging
    _configure_logging(app)

    # Initialize database
    from models import db

    db.init_app(app)

    with app.app_context():
        db.create_all()

    # Register blueprints
    _register_blueprints(app)

    app.logger.info("AI Resume Screening System initialized.")
    return app


def _configure_logging(app):
    """Set up application logging."""
    log_level = getattr(logging, app.config.get("LOG_LEVEL", "INFO"))
    log_file = os.path.join(app.config["LOG_FOLDER"], "app.log")

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # File handler
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(log_level)

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(log_level)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    # Suppress noisy loggers
    logging.getLogger("werkzeug").setLevel(logging.WARNING)
    logging.getLogger("sentence_transformers").setLevel(logging.WARNING)


def _register_blueprints(app):
    """Register all Flask blueprints."""
    from routes.analysis import analysis_bp
    from routes.dashboard import dashboard_bp
    from routes.jobs import jobs_bp
    from routes.ranking import ranking_bp
    from routes.upload import upload_bp

    app.register_blueprint(dashboard_bp)
    app.register_blueprint(jobs_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(ranking_bp)


# Create the application instance
app = create_app()

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("   AI Resume Screening System")
    print("   Starting server at http://127.0.0.1:5000")
    print("=" * 60 + "\n")
    app.run(host="127.0.0.1", port=5000, debug=True)
