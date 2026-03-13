import re
import html


def clean_text(text: str) -> str:
    """Clean and normalize review text for NLP processing."""
    if not text or not isinstance(text, str):
        return ""

    # Decode HTML entities
    text = html.unescape(text)

    # Remove URLs
    text = re.sub(r'http\S+|www\.\S+', '', text)

    # Remove email addresses
    text = re.sub(r'\S+@\S+', '', text)

    # Remove special characters but keep punctuation useful for sentiment
    text = re.sub(r'[^\w\s\.\,\!\?\-\'\"]', ' ', text)

    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    # Remove very short texts
    if len(text.split()) < 3:
        return ""

    return text


def truncate_text(text: str, max_length: int = 512) -> str:
    """Truncate text to fit model input size."""
    words = text.split()
    if len(words) > max_length:
        return ' '.join(words[:max_length])
    return text


def normalize_rating(rating) -> float:
    """Normalize rating to 1-5 scale."""
    try:
        r = float(rating)
        if r > 5:
            return min(5.0, r / 2.0)
        return max(1.0, min(5.0, r))
    except (ValueError, TypeError):
        return 3.0
