"""Text-based PDF extraction via pdfplumber."""

import pdfplumber
from config import MIN_TEXT_LENGTH_FOR_EXTRACTION
from section_detector import detect_section


def is_scanned_page(page):
    """Detect if page is scanned (image) without extractable text."""
    text = page.extract_text() or ""
    tables = page.extract_tables()
    return len(text.strip()) < MIN_TEXT_LENGTH_FOR_EXTRACTION and len(tables) == 0


def extract_text_parts(pdf_path, patterns=None):
    """Extract parts from text-based PDF tables."""
    rows = []
    scanned_pages = []
    current_section = ""

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages):
            try:
                text = page.extract_text() or ""

                section = detect_section(text, patterns=patterns)
                if section:
                    current_section = section

                try:
                    tables = page.extract_tables()
                except Exception:
                    tables = None

                if tables:
                    for table in tables:
                        for row in table:
                            if not row or len(row) < 2:
                                continue
                            if row[0] == "No." or row[0] is None:
                                continue
                            if not row[1]:
                                continue

                            part = {
                                "section": current_section,
                                "no": row[0] or "",
                                "art_no": row[1] or "",
                                "description": row[2] or "" if len(row) > 2 else "",
                                "qty": row[3] or "" if len(row) > 3 else "",
                                "note": row[4] or "" if len(row) > 4 else "",
                                "source": "pdfplumber",
                            }
                            rows.append(part)
                else:
                    scanned_pages.append((page_num, current_section))
            except Exception:
                scanned_pages.append((page_num, current_section))

    return rows, scanned_pages
