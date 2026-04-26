"""CSV export and report functionality."""

import csv
import os
import json
from datetime import datetime
from config import CSV_COLUMNS, CSV_ENCODING
from validators import validate_row


def save_csv(rows, output_path):
    """Write parts list to CSV file."""
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)

    with open(output_path, "w", newline="", encoding=CSV_ENCODING) as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    return output_path


def split_and_save(rows, output_path, cost_summary=None, input_file=None, pdfplumber_count=0, vision_count=0, failed_pages=None):
    """Validate rows, split into clean/review CSVs, and generate report."""
    output_dir = os.path.dirname(output_path) if os.path.dirname(output_path) else "."
    output_base = os.path.basename(output_path).replace(".csv", "")
    os.makedirs(output_dir, exist_ok=True)

    clean_rows = []
    review_rows = []

    for row in rows:
        is_valid, errors = validate_row(row)

        if is_valid:
            clean_rows.append(row)
        else:
            row["validation_errors"] = "; ".join(errors) if errors else ""
            review_rows.append(row)

    clean_file = os.path.join(output_dir, f"{output_base}_clean.csv")
    with open(clean_file, "w", newline="", encoding=CSV_ENCODING) as f:
        writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(clean_rows)

    review_columns = CSV_COLUMNS + ["validation_errors"]
    review_file = os.path.join(output_dir, f"{output_base}_review.csv")
    with open(review_file, "w", newline="", encoding=CSV_ENCODING) as f:
        writer = csv.DictWriter(f, fieldnames=review_columns, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(review_rows)

    report = {
        "input_file": input_file or output_path,
        "output_clean_file": clean_file,
        "output_review_file": review_file,
        "total_rows": len(rows),
        "clean_rows": len(clean_rows),
        "review_rows": len(review_rows),
        "pdfplumber_rows": pdfplumber_count,
        "vision_rows": vision_count,
        "failed_pages": failed_pages or {},
        "cost_summary": cost_summary or {},
        "created_at": datetime.now().isoformat(),
    }

    report_file = os.path.join(output_dir, f"{output_base}_report.json")
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    return {
        "clean_file": clean_file,
        "review_file": review_file,
        "report_file": report_file,
        "clean_rows": len(clean_rows),
        "review_rows": len(review_rows),
        "total_rows": len(rows),
    }
