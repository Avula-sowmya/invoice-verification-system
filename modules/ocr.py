
import os
import shutil
import pytesseract
import pymupdf
from PIL import Image
import io


# Configure Tesseract for Windows and Linux
tesseract_path = shutil.which("tesseract")

if tesseract_path:
    pytesseract.pytesseract.tesseract_cmd = tesseract_path

elif os.path.exists(r"C:\Program Files\Tesseract-OCR\tesseract.exe"):
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

else:
    raise RuntimeError(
        "Tesseract OCR is not installed or could not be found."
    )


def extract_text_from_image(image):
    """Extract text from an invoice image using OCR."""

    text = pytesseract.image_to_string(
        image,
        lang="eng"
    )

    return text


def extract_text_from_pdf(pdf_file):
    """Extract text from digital and scanned PDFs."""

    pdf_document = pymupdf.open(
        stream=pdf_file.read(),
        filetype="pdf"
    )

    extracted_text = ""

    try:
        for page in pdf_document:

            # Extract text directly from digital PDFs
            page_text = page.get_text("text")

            if page_text.strip():
                extracted_text += page_text + "\n"

            else:
                # Convert scanned PDF page into an image
                pix = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2)
                )

                image = Image.open(
                    io.BytesIO(pix.tobytes("png"))
                )

                # Extract text using Tesseract OCR
                page_text = extract_text_from_image(image)

                extracted_text += page_text + "\n"

    finally:
        pdf_document.close()

    return extracted_text
