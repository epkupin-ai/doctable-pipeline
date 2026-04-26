# Extract Structured Data from PDF Tables (Clean CSV + Review Report)

Turn messy PDF tables into structured data — with validation and full visibility into errors.

⭐ **Example use cases:** bank statements, invoices, parts catalogs

**Use this when you need reliable data extraction from PDFs — not just OCR output.**

---

## What It Does

This tool extracts structured data from PDF tables (including scanned documents), validates every row, and separates reliable data from uncertain results.

Instead of silently returning incorrect OCR output, it gives you:
- a clean dataset ready to use
- a review file showing exactly what needs attention
- a report explaining what happened

This makes it safe to use in real workflows where data quality matters.

---

## Example

**Input:** PDF with table (334 parts across 5 sections)

Typical result: ~90–95% of rows are usable immediately, the rest are clearly flagged.

**Output:**

`output_clean.csv`
```csv
section,no,art_no,description,qty,note,source
Motor Parts,1,9000010762,Chassis,1,,text
Motor Parts,2,9000010763,Support bracket,2,Steel M10,text
```

`output_review.csv`
```csv
section,no,art_no,description,qty,note,source,validation_errors
Control Board,5,9000015000,,2,,text,Missing description
```

`output_report.json`
```json
{
  "total_rows": 334,
  "clean_rows": 310,
  "review_rows": 24,
  "pdfplumber_rows": 315,
  "vision_rows": 19,
  "cost_summary": {
    "total_api_calls": 12,
    "estimated_cost_usd": 0.036
  }
}
```

**See full sample files:**
- [examples/sample_output/sample_clean.csv](examples/sample_output/sample_clean.csv)
- [examples/sample_output/sample_review.csv](examples/sample_output/sample_review.csv)
- [examples/sample_output/sample_report.json](examples/sample_output/sample_report.json)

---

## Features

✓ Automatic table detection — no config needed  
✓ Text extraction (fast) + Vision AI fallback (scanned pages)  
✓ Row validation — flags missing data, bad formats, duplicates  
✓ Clean/review split — import clean, review 7% that need checking  
✓ Cost tracking — shows what you spent on API calls  

---

## Why This Approach

Most PDF extraction tools return raw data and expect you to trust it.

This pipeline is different:
- Every row is validated
- Problematic rows are separated automatically
- You see exactly what needs review

Result:
You don't have to manually verify everything — only the uncertain 5–10%.

---

## How It Works

1. **Extract** — reads PDF tables (text or Vision API for scans)
2. **Validate** — checks each row for missing/invalid data
3. **Split** — good rows → clean.csv, problem rows → review.csv
4. **Report** — JSON summary with metrics + cost

---

## Use Cases

- Bank statements → extract transactions for accounting/import  
- Invoices → convert line items into structured spreadsheets  
- Parts catalogs → build product databases from PDFs  
- Government PDFs → extract structured tables at scale  

Works best when:
- data is in tables
- layout is semi-structured
- accuracy matters (not just raw OCR)

---

## For Clients

This repository shows a working extraction pipeline that can be adapted to your documents.

Typical workflow:
1. You provide sample PDFs
2. I adapt extraction + validation rules
3. You receive clean data + review file

Most adaptations take a few hours, not days.

---

## Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/doctable-pipeline.git
cd doctable-pipeline
pip install -r requirements.txt

# Text extraction only
python run.py input.pdf

# Include scanned pages (uses Vision API)
python run.py input.pdf --vision
```

**Output files:** `output_clean.csv`, `output_review.csv`, `output_report.json`

---

## Real Example: Noblelift Spare Parts

| Metric | Value |
|--------|-------|
| Pages | 23 |
| Total rows | 334 |
| Clean (validated) | 310 (93%) |
| Needs review | 24 (7%) |
| Time | 45 sec extract + 30 min review = **1 hour** |
| Manual entry | 4–5 hours |
| Cost | $0.06 |

---

## Adaptation Examples

### Bank Statements
Adapt the pipeline to extract:
- transaction date, description, debit/credit, balance  
- normalize formats across different banks  
- flag missing or inconsistent entries  

Result: clean transaction CSV + flagged anomalies for review

---

### Invoices
Adapt extraction for:
- line items (description, quantity, price)  
- totals and invoice numbers  
- inconsistent layouts across suppliers  

Result: structured invoice data + highlighted issues (missing price, unclear text)

---

### Parts Catalogs
Adapt for:
- part numbers, descriptions, quantities  
- section grouping (categories)  
- duplicate or malformed entries  

Result: ready-to-import product dataset with validation

---

## Costs

Vision API: ~$0.003/page (scanned only)  
Text extraction: free (pdfplumber)

**100-page PDF (30% scanned):** ~$0.03 total

---

## Customization

Edit `src/config.py` to:
- Add/remove validation rules
- Change "missing field" logic
- Set min/max values for quantities
- Enforce specific formats

---

## What's Included / What's Not

✓ Automated extraction from structured tables  
✓ Validation + audit trail (every row flagged with reason)  
✓ Works with any table format

✗ NOT for narratives, unstructured text, or forms

---

## Extensibility

This pipeline is designed to be adapted quickly to specific document types.

Typical customization time:
- new PDF format → 1–3 hours
- validation rules → 30–60 minutes

---

## Limitations

- Works best with structured tables (not free-form text)
- Complex layouts may require custom rules
- OCR accuracy depends on scan quality

All limitations are visible in the review file — nothing is hidden.

---

## License

MIT
