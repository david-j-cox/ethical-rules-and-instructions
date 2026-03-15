import secrets
import hashlib
import time


def generate_participant_code() -> str:
    """Generate a unique, anonymous participant code."""
    raw = f"{time.time_ns()}-{secrets.token_hex(8)}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16].upper()


def generate_completion_code(study_key: str = "") -> str:
    """Generate a unique completion code for Prolific."""
    token = secrets.token_hex(4).upper()
    prefix = study_key.upper()[:6] if study_key else "DONE"
    return f"{prefix}-{token}"
