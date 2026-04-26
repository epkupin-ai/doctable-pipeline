"""Configuration and constants."""

# Claude Vision API
VISION_MODEL = "claude-haiku-4-5-20251001"
VISION_MAX_TOKENS = 2000
VISION_DPI = 150

# Section detection regex patterns
DEFAULT_SECTION_PATTERNS = [
    r'Fig\.?\s*[\d.]+[^\n]*',
]
SECTION_REGEX_FLAGS = 2

# Scanned page detection
MIN_TEXT_LENGTH_FOR_EXTRACTION = 30
MIN_TABLE_CELLS_FOR_CONTENT = 0

# CSV output
CSV_COLUMNS = ["section", "no", "art_no", "description", "qty", "note", "source"]
CSV_ENCODING = "utf-8-sig"

# Vision API fallback
USE_VISION_BY_DEFAULT = False
SKIP_ROWS_WITH_EMPTY_ARTNO = True

# Cost estimation
VISION_COST_PER_CALL_USD = 0.003
