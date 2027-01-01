\# Invoice Verification System – Verification Log



\## Test Environment

\- Application: Invoice Verification System

\- Framework: Python and Streamlit

\- OCR: Tesseract

\- Database: SQLite

\- Test date: 31 December 2026



\## Test Results



\### Test 1 – Valid Invoice

\- File: sample\_supplier\_invoice\_001.pdf

\- Vendor: Northstar Office Supplies (Fictional)

\- Invoice Number: NS-2026-001

\- Subtotal: INR 12,200.00

\- Tax: INR 2,196.00

\- Grand Total: INR 14,396.00

\- Expected: Invoice fields and calculations should be extracted correctly.

\- Actual: Fields and line items were extracted. Subtotal plus tax matched the grand total.

\- Result: PASS



\### Test 2 – Missing Invoice Number

\- File: invoice\_002\_missing\_number.pdf

\- Vendor: Sunrise Stationery Supplies (Fictional)

\- Invoice Number: Intentionally missing

\- Expected: Application should identify the missing invoice number.

\- Actual: Invoice number was displayed as Not found. Missing invoice\_number validation was triggered.

\- Result: PASS



\### Test 3 – Incorrect Grand Total

\- File: invoice\_003\_incorrect\_grand\_total.pdf

\- Vendor: Metro Office Products (Fictional)

\- Subtotal: INR 5,000.00

\- Tax: INR 900.00

\- Expected Grand Total: INR 5,900.00

\- Actual Grand Total: INR 6,200.00

\- Expected: Total calculation should fail.

\- Actual: Application reported: Expected 5900.00, but invoice shows 6200.00.

\- Result: PASS



\### Test 4 – Invalid Due Date

\- File: create\_invoice\_004.pdf

\- Vendor: Bright Star Technologies (Fictional)

\- Invoice Date: 25-Dec-2026

\- Due Date: 20-Dec-2026

\- Expected: Application should detect that the due date is earlier than the invoice date.

\- Actual: Date sequence validation reported that the due date is earlier than the invoice date.

\- Result: PASS



\### Test 5 – Duplicate Invoice

\- File: sample\_supplier\_invoice\_001.pdf (uploaded again)

\- Vendor: Northstar Office Supplies (Fictional)

\- Invoice Number: NS-2026-001

\- Expected: Application should detect an existing invoice with the same vendor and invoice number.

\- Actual: Possible duplicate invoice detected. Application requested review before processing.

\- Result: PASS

## Test 6: Scanned PDF OCR and Line-Item Extraction

\- **File:** scanned_invoice_001.pdf

\- **Test type:** Image-based scanned invoice.

\- **Expected result:**
\- - Extract invoice details using OCR.
\- - Extract all three line items.
\- - Calculate line-item subtotal correctly.

\- **Actual result:**
\- - Vendor and invoice details extracted successfully.
\- - All three line items extracted.
\- - Calculated line-item total: INR 12,200.00.
\- - Invoice subtotal: INR 12,200.00.
\- - Line-item subtotal check: PASS.
\- - Duplicate warning displayed as expected because the original invoice was already saved.

\- **Observation:**
\- Initial OCR output did not preserve the original table layout. The parser was updated to handle split line-item rows. The A4 \- paper quantity was inferred as 20 using the amount divided by unit price (5,000 / 250), rather than directly read by OCR.

\- **Result:** PASS

\- **Limitation:** Inferred quantities and OCR-extracted values should be checked by a human before invoice processing.


\## Observations and Limitations

\- The application successfully detected missing invoice information, incorrect totals, invalid date sequences, and duplicate invoices in these tests.

\- The first invoice was saved in the SQLite database and used to test duplicate detection.

\- OCR and extraction accuracy can vary depending on PDF quality and formatting.

\- These tests used synthetic invoices. Real supplier invoices may require additional validation and human review.



\## Overall Result

All five test scenarios produced their expected outcomes. The application flags issues for human review rather than automatically approving invoices.

