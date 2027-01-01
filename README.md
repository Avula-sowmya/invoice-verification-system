\# Invoice Verification System



A Python and Streamlit application that extracts invoice information from PDF documents and checks for common invoice errors before human review.



\## Features



\- Upload PDF invoices.

\- Extract text from digital PDFs using PyMuPDF.

\- Use Tesseract OCR for scanned PDF pages.

\- Extract vendor name, invoice number, invoice date, due date, line items, subtotal, tax, and grand total.

\- Validate required invoice fields.

\- Check whether subtotal plus tax matches the grand total.

\- Identify invalid invoice date sequences.

\- Detect duplicate invoices using SQLite.

\- Display validation results and extracted invoice information.



\## Technology Stack



\- Python

\- Streamlit

\- PyMuPDF

\- Tesseract OCR

\- Pytesseract

\- Pillow

\- Pandas

\- SQLite



\## Project Structure



```text

invoice-verification-system/

Γö£ΓöÇΓöÇ app.py

Γö£ΓöÇΓöÇ requirements.txt

Γö£ΓöÇΓöÇ README.md

Γö£ΓöÇΓöÇ QUESTIONS\_AND\_ASSUMPTIONS.md

Γö£ΓöÇΓöÇ verification\_log.md

Γö£ΓöÇΓöÇ .gitignore

Γö£ΓöÇΓöÇ modules/

Γöé   Γö£ΓöÇΓöÇ \_\_init\_\_.py

Γöé   Γö£ΓöÇΓöÇ ocr.py

Γöé   Γö£ΓöÇΓöÇ extraction.py

Γöé   Γö£ΓöÇΓöÇ validation.py

Γöé   ΓööΓöÇΓöÇ duplicate\_check.py

Γö£ΓöÇΓöÇ test\_invoices/

Γö£ΓöÇΓöÇ uploads/

ΓööΓöÇΓöÇ database/

```



\## Installation



1\. Clone the repository:



```bash

git clone https://github.com/Avula-sowmya/invoice-verification-system.git

cd invoice-verification-system

```



2\. Create a virtual environment:



```bash

python -m venv .venv

```



3\. Activate it on Windows:



```powershell

.venv\\Scripts\\Activate.ps1

```



4\. Install dependencies:



```bash

python -m pip install -r requirements.txt

```



5\. Install Tesseract OCR and ensure its executable path is configured in `modules/ocr.py`.



\## Run the Application



```bash

streamlit run app.py

```



Open the local URL displayed in your terminal.



\## Testing



Five synthetic invoice scenarios were tested:



1\. Valid invoice.

2\. Missing invoice number.

3\. Incorrect grand total.

4\. Due date earlier than invoice date.

5\. Duplicate invoice.



See \[verification\_log.md](verification\_log.md) for test details.



\## Important Note



This is a prototype for invoice verification and human review. It does not automatically approve invoices or make payments. Extracted information should be checked by a person before financial processing.



All sample invoices used for testing are fictional.



