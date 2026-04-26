"""Section heading detection."""

import re
import logging
from config import DEFAULT_SECTION_PATTERNS, SECTION_REGEX_FLAGS

logger = logging.getLogger(__name__)


def detect_section(text, patterns=None):
    """Extract section heading from page text."""
    if patterns is None:
        patterns = DEFAULT_SECTION_PATTERNS

    flags = SECTION_REGEX_FLAGS
    for pattern in patterns:
        m = re.search(pattern, text, flags)
        if m:
            section = m.group(0).strip()
            logger.debug(f"Section matched pattern '{pattern}': {section}")
            return section

    logger.debug(f"No section pattern matched ({len(patterns)} patterns tried)")
    return ""
