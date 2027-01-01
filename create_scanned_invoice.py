import pymupdf

input_pdf = "test_invoices/sample_supplier_invoice_001.pdf"
output_pdf = "test_invoices/scanned_invoice_001.pdf"

source = pymupdf.open(input_pdf)
scanned = pymupdf.open()

for page in source:
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))
    image_pdf = scanned.new_page(
        width=page.rect.width,
        height=page.rect.height
    )
    image_pdf.insert_image(image_pdf.rect, pixmap=pix)

scanned.save(output_pdf)
source.close()
scanned.close()

print("Scanned-style invoice created:", output_pdf)