import logging
import os

def setup_logging():
    """Set up logging for the application."""
    log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('app.log')
        ]
    )
    logger = logging.getLogger(__name__)
    return logger

logger = setup_logging()

def validate_email(email):
    """Basic email validation."""
    return '@' in email and '.' in email

def validate_required_fields(data, required_fields):
    """Check if all required fields are present and not empty."""
    for field in required_fields:
        if field not in data or not data[field].strip():
            return False, f"Field '{field}' is required"
    return True, None
