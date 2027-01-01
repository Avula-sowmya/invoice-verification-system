
import streamlit as st
import io
import pandas as pd

from decimal import Decimal
from PIL import Image

from modules.ocr import (
    extract_text_from_image,
    extract_text_from_pdf
)

from modules.extraction import extract_invoice_fields
from modules.validation import validate_invoice
from modules.duplicate_check import check_duplicate, save_invoice


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Smart Invoice Verification",
    page_icon="📄",
    layout="wide"
)


# --------------------------------------------------
# SESSION STATE INITIALIZATION
# --------------------------------------------------

if "invoice_data" not in st.session_state:
    st.session_state.invoice_data = None

if "raw_text" not in st.session_state:
    st.session_state.raw_text = None

if "validation_result" not in st.session_state:
    st.session_state.validation_result = None

if "duplicate" not in st.session_state:
    st.session_state.duplicate = False

if "uploaded_file_name" not in st.session_state:
    st.session_state.uploaded_file_name = None

if "saved_message" not in st.session_state:
    st.session_state.saved_message = False


# --------------------------------------------------
# APPLICATION TITLE
# --------------------------------------------------

st.title("📄 Smart Invoice Verification System")

st.write(
    "AI-assisted invoice extraction and verification "
    "for accounts teams."
)

st.divider()


# --------------------------------------------------
# FILE UPLOAD
# --------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload Supplier Invoice",
    type=["pdf", "png", "jpg", "jpeg"]
)


if uploaded_file is not None:

    st.success("Invoice uploaded successfully!")

    st.write("File:", uploaded_file.name)

    # Reset old results when a new file is uploaded
    file_identifier = (
        uploaded_file.name,
        uploaded_file.size
    )

    if st.session_state.uploaded_file_name != file_identifier:

        st.session_state.invoice_data = None
        st.session_state.raw_text = None
        st.session_state.validation_result = None
        st.session_state.duplicate = False
        st.session_state.saved_message = False

        st.session_state.uploaded_file_name = file_identifier


    # --------------------------------------------------
    # EXTRACT AND VERIFY BUTTON
    # --------------------------------------------------

    if st.button("Extract and Verify Invoice"):

        try:

            with st.spinner("Processing invoice..."):

                # Extract text from PDF
                if uploaded_file.name.lower().endswith(".pdf"):

                    raw_text = extract_text_from_pdf(
                        io.BytesIO(
                            uploaded_file.getvalue()
                        )
                    )

                # Extract text from image
                else:

                    image = Image.open(
                        io.BytesIO(
                            uploaded_file.getvalue()
                        )
                    )

                    raw_text = extract_text_from_image(image)


                if not raw_text.strip():

                    st.warning("No readable text found.")

                    st.stop()


                # Extract invoice details
                invoice_data = extract_invoice_fields(
                    raw_text
                )


                # Validate invoice details
                validation_result = validate_invoice(
                    invoice_data
                )


                # Check duplicate invoice
                duplicate = False

                if (
                    invoice_data.get("vendor")
                    and invoice_data.get("invoice_number")
                ):

                    duplicate = check_duplicate(
                        invoice_data["vendor"],
                        invoice_data["invoice_number"]
                    )


                # Store extracted information
                st.session_state.raw_text = raw_text

                st.session_state.invoice_data = invoice_data

                st.session_state.validation_result = validation_result

                st.session_state.duplicate = duplicate

                st.session_state.saved_message = False


        except Exception as error:

            st.error(
                f"Processing error: {error}"
            )


# --------------------------------------------------
# DISPLAY EXTRACTED RESULTS
# --------------------------------------------------

if st.session_state.invoice_data is not None:

    invoice_data = st.session_state.invoice_data

    validation_result = st.session_state.validation_result

    duplicate = st.session_state.duplicate


    # --------------------------------------------------
    # EXTRACTED INVOICE DETAILS
    # --------------------------------------------------

    st.divider()

    st.subheader("Extracted Invoice Details")

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            "**Vendor:**",
            invoice_data.get("vendor") or "Not found"
        )

        st.write(
            "**Invoice Number:**",
            invoice_data.get("invoice_number") or "Not found"
        )

        st.write(
            "**Invoice Date:**",
            invoice_data.get("invoice_date") or "Not found"
        )

        st.write(
            "**Due Date:**",
            invoice_data.get("due_date") or "Not found"
        )


    with col2:

        st.write(
            "**Subtotal:**",
            invoice_data.get("subtotal") or "Not found"
        )

        st.write(
            "**Tax:**",
            invoice_data.get("tax") or "Not found"
        )

        st.write(
            "**Grand Total:**",
            invoice_data.get("grand_total") or "Not found"
        )


    # --------------------------------------------------
    # LINE ITEM EXTRACTION
    # --------------------------------------------------

    st.divider()

    st.subheader("Extracted Invoice Line Items")

    line_items = invoice_data.get("line_items", [])

    if line_items:

        # Convert extracted items into a DataFrame
        line_items_df = pd.DataFrame(line_items)

        st.dataframe(
            line_items_df,
            use_container_width=True,
            hide_index=True
        )


        # Calculate total of all line items
        line_items_total = sum(
            (
                Decimal(str(item["amount"]))
                for item in line_items
            ),
            Decimal("0.00")
        )


        st.metric(
            "Calculated Line Items Total",
            f"₹{line_items_total:,.2f}"
        )


        # Compare line-item total with subtotal
        if invoice_data.get("subtotal"):

            try:

                subtotal = Decimal(
                    str(invoice_data["subtotal"])
                )

                if line_items_total == subtotal:

                    st.success(
                        "Line-item total matches invoice subtotal."
                    )

                else:

                    st.warning(
                        f"Line-item total (₹{line_items_total:,.2f}) "
                        f"does not match invoice subtotal "
                        f"(₹{subtotal:,.2f}). Please review manually."
                    )

            except Exception:

                st.warning(
                    "Could not compare line-item total "
                    "with invoice subtotal."
                )

    else:

        st.warning(
            "No line items were extracted. "
            "Please review the original invoice."
        )


    # --------------------------------------------------
    # INVOICE VALIDATION
    # --------------------------------------------------

    st.divider()

    st.subheader("Invoice Verification")

    status = validation_result["review_status"]

    if status == "READY FOR HUMAN REVIEW":

        st.success(status)

    else:

        st.warning(status)


    for check in validation_result["checks"]:

        if check["status"] == "PASS":

            st.success(
                check["check"] + ": " + check["message"]
            )

        else:

            st.error(
                check["check"] + ": " + check["message"]
            )


    st.info(
        "Final payment approval must be performed "
        "by an authorized human reviewer."
    )


    # --------------------------------------------------
    # DUPLICATE INVOICE DETECTION
    # --------------------------------------------------

    st.divider()

    st.subheader("Duplicate Invoice Check")

    if duplicate:

        st.error(
            "Possible duplicate invoice detected!"
        )

        st.warning(
            "An invoice with this vendor and invoice number "
            "already exists in the database. "
            "Please review before processing."
        )

    else:

        st.success(
            "No matching invoice found in the database."
        )


        # Check mandatory fields before saving
        required_fields_available = all(
            invoice_data.get(field)
            for field in [
                "vendor",
                "invoice_number",
                "invoice_date",
                "grand_total"
            ]
        )


        if not required_fields_available:

            st.warning(
                "Invoice cannot be saved because "
                "some required fields are missing."
            )


        elif st.button(
            "Save Invoice to Database",
            key="save_invoice"
        ):

            try:

                saved = save_invoice(invoice_data)

                if saved:

                    st.success(
                        "Invoice saved successfully!"
                    )

                    st.write(
                        "Saved vendor:",
                        invoice_data["vendor"]
                    )

                    st.write(
                        "Saved invoice number:",
                        invoice_data["invoice_number"]
                    )

                    st.session_state.duplicate = True

                    st.session_state.saved_message = True

                else:

                    st.warning(
                        "Invoice already exists in the database."
                    )

                    st.session_state.duplicate = True

            except Exception as error:

                st.error(
                    f"Database saving error: {error}"
                )


    # --------------------------------------------------
    # ORIGINAL OCR TEXT
    # --------------------------------------------------

    st.divider()

    with st.expander("View Original Extracted Text"):

        st.text_area(
            "OCR Output",
            st.session_state.raw_text,
            height=300
        )


# --------------------------------------------------
# END OF APPLICATION
# --------------------------------------------------
