# Project Structure

```
doctable-pipeline/
├── src/
│   ├── __init__.py          # Package marker
│   ├── config.py            # Constants (models, DPI, columns, costs)
│   ├── logger.py            # Logging setup
│   ├── pipeline.py          # Main orchestrator (extract_pdf)
│   ├── pdf_text.py          # pdfplumber extraction (typed PDFs)
│   ├── vision.py            # Claude Vision API (scanned pages)
│   ├── validators.py        # Data validation rules
│   ├── writer.py            # CSV export + JSON report
│   ├── cost_tracker.py      # Track Vision API costs
│   └── section_detector.py  # Detect section headings
│
├── examples/
│   └── output/
│       ├── sample_clean.csv      # Example: valid rows
│       ├── sample_review.csv     # Example: rows with errors
│       └── sample_report.json    # Example: metrics & cost
│
├── docs/
│   └── CASE_STUDY.md       # Real-world example (Noblelift)
│
├── run.py                  # CLI entry point
├── requirements.txt        # Dependencies
├── README.md              # Client-facing docs
├── LICENSE                # MIT
├── .gitignore             # Git ignore list
└── PROJECT_STRUCTURE.md   # This file
```

## Key Files

### Entry Point
- **run.py** — CLI tool. Usage: `python run.py input.pdf [--vision]`

### Pipeline
- **pipeline.py** — Orchestrates extraction (text → vision → validate → export)
- **pdf_text.py** — Extract from text-based PDFs (fast, free)
- **vision.py** — Fallback for scanned pages (uses Claude Vision API)
- **validators.py** — Check rows for missing/invalid data
- **writer.py** — Split clean/review and generate JSON report
- **cost_tracker.py** — Track API spending

### Config
- **config.py** — Model, DPI, CSV columns, cost estimates, patterns
- **section_detector.py** — Find section headings (e.g., "Fig. 1")
- **logger.py** — Setup logging to file + console

## How to Run

```bash
# Setup
pip install -r requirements.txt

# Extract (text only)
python run.py catalog.pdf

# Extract (with Vision fallback for scans)
python run.py catalog.pdf --vision

# Custom output location
python run.py catalog.pdf -o results/my_catalog.csv
```

## Output Files

For input `catalog.pdf`:

- **catalog_clean.csv** — Valid rows (import directly)
- **catalog_review.csv** — Rows with validation errors (with reason)
- **catalog_report.json** — Metrics: total, clean, review, cost

## Customization

Edit `src/config.py` to adjust:
- Section detection patterns
- Validation rules (what counts as "missing")
- CSV columns and encoding
- Vision API model and cost estimate
