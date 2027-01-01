\# Questions and Assumptions



\## 1. Questions Considered



1\. Should invoices with missing invoice numbers be processed?

2\. Should an invoice be flagged if its due date is earlier than its invoice date?

3\. How should the system handle incorrect subtotal, tax, or grand total values?

4\. How can duplicate invoices be identified?

5\. Should the system automatically approve invoices or request human review when errors are detected?

6\. What should happen when a PDF is scanned instead of containing selectable text?



\## 2. Assumptions



\- The application accepts PDF invoices.

\- Invoice amounts are assumed to be in INR unless otherwise specified.

\- Invoice number and vendor name are important for duplicate detection.

\- Subtotal plus tax should equal the grand total.

\- Due date should not be earlier than invoice date.

\- Missing required information should trigger a validation warning.

\- Duplicate invoices should be flagged for human review.

\- The application extracts information using PDF text extraction and Tesseract OCR for scanned pages.

\- Extracted values may not always be accurate, so users should verify important information manually.

\- The application is a prototype and does not connect to a real payment system.

\- No invoice should be automatically approved or paid based only on extraction results.



\## 3. Design Decisions



\- Python and Streamlit are used for the application.

\- PyMuPDF extracts text from digital PDFs.

\- Tesseract OCR handles scanned PDF pages.

\- Regular expressions extract invoice fields and line items.

\- SQLite stores invoice records and supports duplicate detection.

\- Validation rules identify missing fields, incorrect totals, and invalid date sequences.



\## 4. Limitations



\- Different invoice layouts may affect extraction accuracy.

\- OCR results depend on scan quality, orientation, and readability.

\- Complex tables and unusual number formats may require additional parsing logic.

\- Duplicate detection currently uses vendor name and invoice number.

\- Human review is necessary before any real payment decision.

