"""Claude Vision API for scanned PDF pages."""

import base64
import json
import re
import time
import fitz
from config import VISION_MODEL, VISION_MAX_TOKENS, VISION_DPI
from logger import setup_logger

try:
    import anthropic
except (ImportError, ModuleNotFoundError):
    anthropic = None


VISION_PROMPT = """This is a page from a parts catalog or data table PDF.
Extract all items from the table on this page.
Return ONLY a JSON array, no explanation. Each item:
{
  "no": "1",
  "art_no": "9000010762",
  "description": "Chassis",
  "qty": "1",
  "note": ""
}
If there is no table on this page, return an empty array [].
"""


def page_to_base64(fitz_doc, page_num, logger=None):
    """Convert PDF page to base64-encoded PNG."""
    if logger is None:
        logger = setup_logger()

    try:
        fitz_page = fitz_doc[page_num]
        pix = fitz_page.get_pixmap(dpi=VISION_DPI)
        b64_data = base64.standard_b64encode(pix.tobytes("png")).decode()
        return b64_data, None
    except Exception as e:
        error_msg = f"Failed to convert page to image: {str(e)[:100]}"
        logger.error(f"Page {page_num + 1}: {error_msg}")
        return None, error_msg


def extract_via_vision(img_b64, page_num=None, logger=None, max_retries=3, base_delay=2, cost_tracker=None):
    """Send page image to Claude Vision API and extract parts."""
    if logger is None:
        logger = setup_logger()

    if anthropic is None:
        return [], "Anthropic SDK not found: run pip install anthropic"

    json_retried = False

    for attempt in range(max_retries):
        if attempt > 0:
            delay = base_delay * (2 ** (attempt - 1))
            logger.warning(f"Page {page_num + 1}: retry {attempt}/{max_retries - 1}, waiting {delay}s")
            time.sleep(delay)

        try:
            client = anthropic.Anthropic()
            response = client.messages.create(
                model=VISION_MODEL,
                max_tokens=VISION_MAX_TOKENS,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": img_b64}},
                        {"type": "text", "text": VISION_PROMPT},
                    ]
                }]
            )

            if not response.content or not response.content[0].text:
                error_msg = "Empty response from Claude"
                logger.warning(f"Page {page_num + 1}: {error_msg}")
                if cost_tracker is not None:
                    cost_tracker.record_api_call(success=False, is_retry=(attempt > 0))
                if attempt == max_retries - 1:
                    return [], error_msg
                continue

            text = response.content[0].text.strip()

            m = re.search(r'\[.*\]', text, re.DOTALL)
            if not m:
                logger.debug(f"Page {page_num + 1}: No table found")
                if cost_tracker is not None:
                    cost_tracker.record_api_call(success=True, is_retry=(attempt > 0))
                return [], None

            try:
                parts = json.loads(m.group(0))
                logger.debug(f"Page {page_num + 1}: Extracted {len(parts)} rows via Vision (attempt {attempt + 1})")
                if cost_tracker is not None:
                    cost_tracker.record_api_call(success=True, is_retry=(attempt > 0))
                return parts, None
            except json.JSONDecodeError as e:
                error_msg = f"Invalid JSON from Claude: {str(e)[:100]}"
                logger.warning(f"Page {page_num + 1}: {error_msg}")
                if cost_tracker is not None:
                    cost_tracker.record_api_call(success=False, is_retry=(attempt > 0))
                if json_retried or attempt == max_retries - 1:
                    return [], error_msg
                json_retried = True
                continue

        except Exception as e:
            error_msg = f"Claude Vision API error: {str(e)[:150]}"
            logger.warning(f"Page {page_num + 1}: {error_msg} (attempt {attempt + 1}/{max_retries})")
            if cost_tracker is not None:
                cost_tracker.record_api_call(success=False, is_retry=(attempt > 0))
            if attempt == max_retries - 1:
                logger.error(f"Page {page_num + 1}: all {max_retries} attempts failed")
                return [], error_msg

    return [], "Max retries exceeded"


def extract_scanned_pages(pdf_path, scanned_pages, logger=None, cost_tracker=None):
    """Process scanned pages with Vision API."""
    if logger is None:
        logger = setup_logger()

    rows = []
    failed_pages = {}

    try:
        fitz_doc = fitz.open(pdf_path)
    except Exception as e:
        logger.error(f"Failed to open PDF for Vision processing: {e}")
        for page_num, _ in scanned_pages:
            failed_pages[page_num] = f"Cannot open PDF: {str(e)[:100]}"
        return rows, failed_pages

    for page_num, section in scanned_pages:
        img_b64, conv_error = page_to_base64(fitz_doc, page_num, logger)
        if img_b64 is None:
            failed_pages[page_num] = conv_error
            continue

        parts, vision_error = extract_via_vision(img_b64, page_num, logger, cost_tracker=cost_tracker)
        if vision_error is not None:
            failed_pages[page_num] = vision_error
            continue

        for p in parts:
            part = {
                "section": section,
                "no": p.get("no", ""),
                "art_no": p.get("art_no", ""),
                "description": p.get("description", ""),
                "qty": p.get("qty", ""),
                "note": p.get("note", ""),
                "source": "claude-vision",
            }
            rows.append(part)

    fitz_doc.close()
    return rows, failed_pages
