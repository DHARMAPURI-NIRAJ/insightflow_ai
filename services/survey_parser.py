"""Survey file parser service."""

import os
from utils.data_preprocessor import parse_csv_survey, parse_excel_survey


def parse_survey_file(filepath: str) -> list[dict]:
    """
    Parse uploaded survey file (CSV or Excel).
    Returns list of feedback record dicts.
    """
    ext = os.path.splitext(filepath)[1].lower()

    if ext == '.csv':
        return parse_csv_survey(filepath)
    elif ext in ('.xlsx', '.xls'):
        return parse_excel_survey(filepath)
    else:
        raise ValueError(f"Unsupported file type: {ext}. Use CSV or Excel.")
