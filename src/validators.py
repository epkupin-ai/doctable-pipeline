"""Data validation utilities."""

import re


def validate_row(row):
    """Validate a row and return validation status and errors."""
    errors = []

    if not row or not isinstance(row, dict):
        return False, ["Row is empty or not a dict"]

    art_no = str(row.get("art_no", "")).strip()
    if not art_no or art_no.lower() == "none":
        errors.append("Missing art_no")

    description = str(row.get("description", "")).strip()
    if not description or description.lower() == "none":
        errors.append("Missing description")

    qty = row.get("qty", "").strip() if isinstance(row.get("qty"), str) else str(row.get("qty", "")).strip()
    if qty and qty.lower() != "none":
        if not re.match(r"^\d+(\.\d+)?$", qty):
            errors.append(f"Invalid quantity: {qty}")

    section = str(row.get("section", "")).strip()
    if not section or section.lower() == "none":
        errors.append("Missing section")

    is_valid = len(errors) == 0
    return is_valid, errors


def filter_header_row(row):
    """Check if row is a table header (should be skipped)."""
    if not row:
        return False
    first_cell = str(row[0]).strip() if row[0] else ""
    return first_cell.upper() in ["NO.", "NO", "NUMBER", "#"]
