# Adapting doctable-pipeline for Invoices

## Overview
Extract line items from PDF invoices for order processing, revenue tracking, or integration with accounting/ERP systems.

## Fields to Extract

| Field | Example | Notes |
|-------|---------|-------|
| `invoice_number` | INV-2025-001234 | Unique invoice ID |
| `invoice_date` | 2025-04-15 | Invoice issue date |
| `vendor` | Supplier Corp LLC | Company name |
| `line_item_no` | 1, 2, 3... | Row number in invoice |
| `description` | Widget A (Blue, Size M) | Product description |
| `quantity` | 5.00 | Number of units |
| `unit_price` | 49.99 | Price per unit |
| `total_price` | 249.95 | Quantity × Unit price |
| `tax_rate` | 0.08 | Tax percentage |
| `tax_amount` | 20.00 | Total tax |
| `subtotal` | 249.95 | Pre-tax total |
| `grand_total` | 269.95 | Final amount due |

## Validation Rules

```python
# Essential checks
- invoice_number should not be empty
- description should not be empty
- quantity must be numeric and > 0
- unit_price and total_price must be numeric
- total_price ≈ quantity × unit_price (within rounding error)

# Optional checks
- line item count matches invoice header
- subtotal ≈ sum of line items
- grand_total ≈ subtotal + tax (within 1 cent)
- duplicate line_item_no values (processing error)
```

## Expected Outputs

### sample_invoice_items_clean.csv
```csv
invoice_number,invoice_date,vendor,line_item_no,description,quantity,unit_price,total_price,tax_amount,grand_total,source
INV-2025-001234,2025-04-15,Supplier Corp,1,Widget A,5.00,49.99,249.95,20.00,269.95,text
INV-2025-001234,2025-04-15,Supplier Corp,2,Gasket Kit,10.00,12.50,125.00,10.00,269.95,text
INV-2025-001235,2025-04-14,Tech Vendor Inc,1,Software License (Year),1.00,1299.00,1299.00,0.00,1299.00,vision
```

### sample_invoice_items_review.csv
```csv
invoice_number,invoice_date,vendor,line_item_no,description,quantity,unit_price,total_price,tax_amount,grand_total,source,validation_errors
INV-2025-001234,2025-04-15,Supplier Corp,3,,10,unclear,--,10,279.95,vision,Missing description; unit_price not numeric
INV-2025-001236,2025-04-13,Unknown Vendor,1,Extra Widget,,15.00,?,?,--,text,Quantity missing; total_price does not match calculation
```

### sample_invoice_items_report.json
```json
{
  "total_invoices": 12,
  "total_line_items": 45,
  "clean_items": 42,
  "review_items": 3,
  "pdfplumber_items": 38,
  "vision_items": 7,
  "math_errors": {
    "total_mismatch": 1,
    "subtotal_mismatch": 2
  },
  "cost_summary": {
    "total_api_calls": 4,
    "estimated_cost_usd": 0.012
  }
}
```

## Customization Points

1. **Multi-format invoices**
   - Different suppliers use different layouts
   - May need vendor-specific extraction rules
   - Example: Itemized invoices vs. summary invoices

2. **Varying column structures**
   - Some invoices have separate Debit/Credit; others show net amount
   - Some include tax in line total; others add tax at end
   - Adjust CSV columns and validation logic accordingly

3. **Currency and symbols**
   - Invoices from different countries use different currency symbols (€, £, $, ¥)
   - Scanned PDFs may have OCR artifacts
   - Use regex to strip symbols before numeric validation

4. **Tax calculation**
   - Tax rates vary by country (VAT, GST, Sales Tax)
   - Some invoices show tax per line; others as single total
   - May need country/jurisdiction-specific rounding rules

## Typical Timeline

- Initial format analysis: 30 min
- Extraction rule setup: 2-3 hours
- Math validation implementation: 1 hour
- Testing with 5-10 samples: 1 hour
- **Total: 4-5 hours per invoice format**

## Success Criteria

- ✓ 95%+ of line items in clean CSV
- ✓ Math errors (total ≠ qty × price) clearly flagged
- ✓ All amounts normalized to numeric format
- ✓ Grand total calculations verified
- ✓ Review CSV shows only genuine issues (not false positives from rounding)
