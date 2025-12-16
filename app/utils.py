from datetime import datetime
from typing import Optional


def format_timestamp(dt: datetime) -> str:
    """Format datetime to ISO string."""
    return dt.isoformat() if dt else None


def truncate_text(text: Optional[str], max_length: int = 100) -> str:
    """Truncate text for preview."""
    if not text:
        return ""
    return text[:max_length] + "..." if len(text) > max_length else text
