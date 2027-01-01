
import pytesseract
import pymupdf
from PIL import Image
import io

# Configure Tesseract OCR
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


def extract_text_from_image(image):
    """Extract text from an invoice image."""

    text = pytesseract.image_to_string(
        image,
        lang="eng"
    )

    return text


def extract_text_from_pdf(pdf_file):
    """Extract text from digital and scanned PDFs."""

    pdf_document =  pymupdf.open(
        stream=pdf_file.read(),
        filetype="pdf"
    )

    extracted_text = ""

    for page in pdf_document:

        # Try extracting digital PDF text first
        page_text = page.get_text("text")

        if page_text.strip():

            extracted_text += page_text + "\n"

        else:
            # Convert scanned PDF page to image
            pix = page.get_pixmap(
                matrix=pymupdf.Matrix(2, 2)
            )

            image = Image.open(
                io.BytesIO(pix.tobytes("png"))
            )

            # Extract text using OCR
            page_text = extract_text_from_image(image)

            extracted_text += page_text + "\n"

    pdf_document.close()

    return extracted_text
