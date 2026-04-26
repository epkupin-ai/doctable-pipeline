# Adapting doctable-pipeline for Bank Statements

## Overview
Extract transactions from PDF bank statements for accounting integration, reconciliation, or data import into accounting software.

## Fields to Extract

| Field | Example | Notes |
|-------|---------|-------|
| `date` | 2025-04-15 | Transaction date |
| `description` | Direct Deposit - Employer ABC | Transaction narrative |
| `debit` | 0.00 | Amount out (if separate from credit) |
| `credit` | 2500.00 | Amount in (if separate from debit) |
| `amount` | ±2500.00 | Single amount column (if combined) |
| `balance` | 5234.56 | Running account balance |
| `reference` | CHK-1234 | Check number or reference |

## Validation Rules

```python
# Essential checks
- date must match YYYY-MM-DD format
- amount/credit/debit must be numeric (no currency symbols)
- balance must be numeric
- description should not be empty

# Optional checks
- balance should not decrease unexpectedly (anomaly flag)
- duplicate amounts within 1 minute suggest duplicate entry
- debit + credit both > 0 is unusual (flag for review)
```

## Expected Outputs

### sample_transactions_clean.csv
```csv
date,description,amount,balance,reference,source
2025-04-15,Direct Deposit - Employer ABC,2500.00,5234.56,DEP-4891,text
2025-04-14,Grocery Store Purchase,-125.43,2734.56,POS-5123,text
2025-04-12,Transfer to Savings,-1000.00,2860.00,TRN-2809,vision
```

### sample_transactions_review.csv
```csv
date,description,amount,balance,reference,source,validation_errors
2025-04-13,Unknown,-500,3860,--,vision,Missing description; Unusual amount format
2025-04-11,Wire OUT,?,2360.00,WIRE-001,vision,Amount is not numeric
```

### sample_transactions_report.json
```json
{
  "total_rows": 87,
  "clean_rows": 82,
  "review_rows": 5,
  "pdfplumber_rows": 75,
  "vision_rows": 12,
  "anomalies": {
    "balance_decreases": 2,
    "duplicate_amounts": 1,
    "unclear_descriptions": 3
  }
}
```

## Customization Points

1. **Multi-bank formats**
   - Different banks use different layouts
   - May need bank-specific regex patterns in `section_detector.py`
   - Example: Chase vs. BOA vs. Wells Fargo have different column orders

2. **Date normalization**
   - Banks use different date formats (MM/DD/YYYY vs DD/MM/YYYY)
   - Validate and convert to standard format in `validators.py`

3. **Amount handling**
   - Some statements show (debit, credit) columns; others show single amount with sign
   - Adjust CSV output columns and parsing logic in `pipeline.py`

4. **Currency symbols**
   - Scan quality may leave artifacts ($, €, £) in amount fields
   - Use regex to clean before numeric validation

## Typical Timeline

- Initial format analysis: 30 min
- Validation rule adjustments: 1-2 hours
- Testing with 2-3 sample statements: 30 min
- **Total: 2-3 hours per bank**

## Success Criteria

- ✓ 95%+ of transactions in clean CSV
- ✓ Review CSV shows only genuine data quality issues (not false positives)
- ✓ Running balance stays consistent (no arithmetic errors)
- ✓ All dates normalized to YYYY-MM-DD
