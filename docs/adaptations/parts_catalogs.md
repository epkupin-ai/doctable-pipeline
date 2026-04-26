# Adapting doctable-pipeline for Parts Catalogs

## Overview
Extract product/parts data from equipment catalogs for database creation, inventory management, or e-commerce integration.

## Fields to Extract

| Field | Example | Notes |
|-------|---------|-------|
| `section` | Fig. 1 Hydraulic Parts | Category name |
| `item_no` | 1, 2, 3... | Sequential number in section |
| `part_number` | 9000010762 | Unique part/SKU ID |
| `art_no` | 9000010762 | Alternate naming for part number |
| `description` | Pressure Hose (1m) | Product name/details |
| `qty_available` | 50 | Stock quantity (if present) |
| `unit_of_measure` | pcs | Unit (pieces, meters, kg, etc.) |
| `price` | 49.99 | Unit price |
| `material` | Stainless Steel | Material/composition |
| `note` | Rated 250 bar | Technical specification |

## Validation Rules

```python
# Essential checks
- part_number should not be empty
- description should not be empty
- section should not be empty

# Optional checks
- part_number format consistency (all same length, same prefix, etc.)
- qty_available must be numeric if present
- price must be numeric if present
- unit_of_measure from allowed list (pcs, m, kg, etc.)
- detect duplicate part numbers (inventory error)
- flag suspicious qty values (qty_available > 99999)
```

## Expected Outputs

### sample_catalog_clean.csv
```csv
section,item_no,part_number,description,qty_available,unit,price,material,note,source
Fig. 1 Hydraulic Parts,1,9000010762,Pressure Hose (1m),50,pcs,49.99,Rubber/Nylon,Rated 250 bar,text
Fig. 1 Hydraulic Parts,2,9000010763,Quick Coupler Set,120,pcs,15.50,Stainless Steel,1/2" NPT,text
Fig. 2 Motor Assembly,1,0000045100,Electric Motor (12V),15,pcs,99.99,Copper/Steel,IP54 Rated,vision
Fig. 3 Control Panel,1,9000012000,PLC Controller,8,pcs,299.99,Aluminum,Programmable,vision
```

### sample_catalog_review.csv
```csv
section,item_no,part_number,description,qty_available,unit,price,material,note,source,validation_errors
Fig. 2 Motor Assembly,2,,Electric Motor (24V),?,units,unclear,--,IP54,vision,Missing part_number; qty not numeric
Fig. 3 Control Panel,3,9000015000,,5,pcs,?,--,Waterproof,text,Missing description; price not numeric
Fig. 1 Hydraulic Parts,5,9000010762,Hose Adapter,10,pcs,12.50,Steel,see part 1,text,Duplicate part_number
```

### sample_catalog_report.json
```json
{
  "total_parts": 87,
  "clean_parts": 81,
  "review_parts": 6,
  "pdfplumber_parts": 75,
  "vision_parts": 12,
  "sections": [
    {
      "name": "Fig. 1 Hydraulic Parts",
      "total": 23,
      "clean": 22,
      "review": 1
    },
    {
      "name": "Fig. 2 Motor Assembly",
      "total": 31,
      "clean": 29,
      "review": 2
    }
  ],
  "data_quality": {
    "missing_part_number": 3,
    "missing_description": 2,
    "duplicate_part_numbers": 1,
    "invalid_quantities": 0
  },
  "cost_summary": {
    "total_api_calls": 5,
    "estimated_cost_usd": 0.015
  }
}
```

## Customization Points

1. **Section heading patterns**
   - Different manufacturers use different naming conventions
   - Examples:
     - "Fig. 1 Main Assembly" (numeric with description)
     - "Section A: Hydraulics" (letter-based)
     - "Module 1: Spare Parts" (word-based)
   - Adjust regex patterns in `section_detector.py`

2. **Part number formats**
   - Varies by manufacturer (numeric, alphanumeric, checksums)
   - Some have dashes/separators; others don't
   - Validation rules should match expected format
   - Example: 9-digit numeric vs. "PN-XXXX-YY" alphanumeric

3. **Multi-language catalogs**
   - Descriptions may be in multiple languages
   - Section headers may change language mid-catalog
   - May need language detection or skip certain columns

4. **Optional columns**
   - Some catalogs have qty, price, material; others don't
   - Adjust required vs. optional field validation
   - Ensure review CSV reflects what data was actually available

5. **Layout variations**
   - Single-table format (all parts in one large table)
   - Multi-table format (separate table per section)
   - Hybrid (some sections are tables, others are lists)

## Typical Timeline

- Initial format analysis: 30 min
- Section detection setup: 30 min
- Column mapping and validation: 1-2 hours
- Testing with full catalog sample: 1 hour
- **Total: 2.5-3.5 hours per catalog format**

## Success Criteria

- ✓ 95%+ of parts in clean CSV
- ✓ Sections correctly identified and grouped
- ✓ Part numbers extracted without OCR artifacts
- ✓ Descriptions readable and complete
- ✓ Duplicate part numbers flagged in review CSV
- ✓ All required fields present (none empty)
- ✓ Review CSV shows only genuine quality issues
