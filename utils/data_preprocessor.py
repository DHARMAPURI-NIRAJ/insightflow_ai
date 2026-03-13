import pandas as pd
import numpy as np
from datetime import datetime


def parse_csv_survey(filepath: str) -> list[dict]:
    """Parse CSV survey file and return list of feedback dicts."""
    try:
        df = pd.read_csv(filepath, encoding='utf-8')
    except UnicodeDecodeError:
        df = pd.read_csv(filepath, encoding='latin-1')

    return _process_survey_df(df, filepath)


def parse_excel_survey(filepath: str) -> list[dict]:
    """Parse Excel survey file and return list of feedback dicts."""
    df = pd.read_excel(filepath)
    return _process_survey_df(df, filepath)


def _process_survey_df(df: pd.DataFrame, filename: str) -> list[dict]:
    """Process survey dataframe into standardized records."""
    # Normalize column names
    df.columns = [c.lower().strip().replace(' ', '_') for c in df.columns]

    # Map possible column names
    col_map = {
        'feedback': ['feedback', 'review', 'comment', 'comments', 'text', 'review_text', 'description'],
        'rating': ['rating', 'score', 'stars', 'rate'],
        'customer_name': ['customer_name', 'name', 'customer', 'reviewer', 'reviewer_name', 'user'],
        'product_name': ['product_name', 'product', 'item', 'service'],
        'date': ['date', 'survey_date', 'review_date', 'created_at', 'timestamp']
    }

    resolved = {}
    for key, candidates in col_map.items():
        for c in candidates:
            if c in df.columns:
                resolved[key] = c
                break

    if 'feedback' not in resolved:
        raise ValueError("No feedback/review column found in uploaded file.")

    records = []
    for _, row in df.iterrows():
        feedback = str(row.get(resolved['feedback'], '')).strip()
        if not feedback or feedback.lower() in ('nan', 'none', ''):
            continue

        record = {
            'feedback': feedback,
            'customer_name': str(row.get(resolved.get('customer_name', ''), 'Anonymous')).strip(),
            'rating': _safe_float(row.get(resolved.get('rating', ''), None)),
            'product_name': str(row.get(resolved.get('product_name', ''), '')).strip(),
            'survey_date': str(row.get(resolved.get('date', ''), '')).strip(),
            'filename': filename.split('/')[-1]
        }
        records.append(record)

    return records


def _safe_float(val) -> float | None:
    try:
        f = float(val)
        return f if not np.isnan(f) else None
    except (ValueError, TypeError):
        return None


def aggregate_ratings(reviews: list) -> dict:
    """Aggregate rating statistics from reviews."""
    ratings = [r.rating for r in reviews if r.rating is not None]
    if not ratings:
        return {'avg': 0, 'count': 0, 'distribution': {}}

    dist = {str(i): ratings.count(i) + ratings.count(float(i)) for i in range(1, 6)}

    return {
        'avg': round(sum(ratings) / len(ratings), 2),
        'count': len(ratings),
        'distribution': dist
    }
