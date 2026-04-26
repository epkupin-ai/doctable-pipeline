# Case Study: Noblelift Spare Parts Extraction

## The Problem

A parts distributor had 3 PDF catalogs (Noblelift equipment spare parts) with 334+ parts each. Entering this into a spreadsheet by hand would take:

- 1-2 days of manual data entry
- Typos and transcription errors
- Inconsistent formatting
- No structured way to track which parts needed review

---

## The Solution

Automated extraction pipeline that:
1. Reads the PDF (both typed pages and scanned images)
2. Extracts part numbers, descriptions, quantities
3. Validates each row (checks for missing data)
4. Separates clean data from rows needing manual review
5. Generates a report showing what was done

---

## How It Works (Step-by-Step)

**Step 1: Text Extraction**
- pdfplumber reads pages and finds tables automatically
- Detects section headings ("Fig. 1 Spare Parts", "Fig. 2 Load Roller", etc.)
- Extracts columns: part number, description, quantity, notes

**Step 2: Scanned Pages**
- When a page has no extractable text, Claude Vision API reads it as an image
- Same extraction logic applies
- Result is tagged with `source: vision`

**Step 3: Data Validation**
- Check: Does every row have a part number?
- Check: Is description not empty?
- Check: Is quantity a valid number?
- Rows that fail go to "review" CSV

**Step 4: Output**
- `catalog_clean.csv` — rows that passed all checks, ready to import
- `catalog_review.csv` — rows with issues (empty fields, odd values)
- `catalog_report.json` — metrics: total rows, clean count, review count, cost

---

## Real Results

**Input:** Noblelift PTE12 spare parts catalog (5 sections, PDF, 23 pages)

**Output:**

| Metric | Count |
|--------|-------|
| Total rows extracted | 334 |
| Clean (validated) | 310 |
| Needs review | 24 |
| From text extraction | 315 rows |
| From vision API | 19 rows |
| Time to process | ~45 seconds |
| API cost | ~$0.06 |

**Review list (sample issues):**
- 8 rows: missing part number
- 7 rows: unclear description (abbreviation not expanded)
- 5 rows: quantity field has text instead of number
- 4 rows: duplicate entries

**Time saved:**
- Manual entry: 4-5 hours
- Automated: 45 seconds + 30 minutes review = ~1 hour total
- **Savings: ~4 hours**

---

## What the Output Looks Like

**catalog_clean.csv** (ready to use):
```csv
section,no,art_no,description,qty,note,source
Fig. 1 Spare Parts for Frame,1,9000010762,Chassis,1,,text
Fig. 1 Spare Parts for Frame,2,9000010763,Support bracket,2,Steel,text
Fig. 2 Load Roller,1,0000023005,Lock nut,2,M10,text
Fig. 5 Hydraulic parts,3,9000011648,Inner cylinder,1,,vision
```

**catalog_review.csv** (needs attention):
```csv
section,no,art_no,description,qty,note,source,validation_errors
Fig. 3 Motor Assembly,5,,Electric motor (12V),1,Model unclear,vision,Missing art_no
Fig. 4 Control board,2,9000015000,,2,Description missing,vision,Missing description
```

**catalog_report.json** (metadata):
```json
{
  "input_file": "PTE12.pdf",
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

---

## When to Use This

✓ Spare parts catalogs (industrial equipment, vehicles, appliances)  
✓ Product lists (price lists, inventory sheets)  
✓ Technical PDFs with structured tables (spec sheets, BOMs)  
✓ Any PDF where you need structured data, not just document text

✗ NOT for: novels, essays, narrative documents, forms

---

## Key Benefits

| Benefit | Impact |
|---------|--------|
| Speed | 4+ hours saved per catalog |
| Accuracy | Validation catches data errors automatically |
| Visibility | Clear list of what needs manual review |
| Cost | Cheap API calls (~$0.03-0.10 per catalog) |
| Reusability | Same pipeline works for different catalogs |

---

## Limitations to Know

1. **PDF quality matters** — blurry scans or unusual layouts may confuse extraction
2. **Manual review needed** — validated rows are usually good, but complex cases need a human eye
3. **Structured data only** — works best on tables and lists, not narrative prose
4. **AI fallback has a cost** — Vision API calls are cheap but not free (~$0.003 per page)
5. **Custom sections** — if your PDF uses non-standard section labels, detector may need tuning

---

## Takeaway

This tool automates the boring parts (reading, organizing, validating) and gives you a clear list of what needs human review. For a 300+ part catalog, it cuts processing time from hours to minutes.
