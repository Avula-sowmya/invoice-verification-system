
import re


def clean_amount(value):
    """Remove commas and currency symbols from amounts."""
    return value.replace(",", "").strip()


def extract_line_items(text):
    """
    Extract invoice line items from:
    1. Description, quantity, unit price and amount on one line.
    2. Description, quantity, unit price and amount on separate lines.
    3. OCR output where the line amount appears on the next line.
    """

    line_items = []
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    money = r"(?:INR|Rs\.?|₹)?\s*([\d,]+\.\d{2})"

    def add_item(description, quantity, unit_price, amount):
        line_items.append({
            "description": description.strip(),
            "quantity": float(quantity),
            "unit_price": clean_amount(unit_price),
            "amount": clean_amount(amount)
        })

    # Ignore headings and invoice totals.
    ignored_starts = (
        "description",
        "subtotal",
        "tax",
        "grand total",
        "total",
        "invoice items",
        "please quote",
        "note:",
        "training document"
    )

    i = 0

    while i < len(lines):
        line = lines[i]

        # Pattern 1:
        # Black toner cartridge 4 1,500.00 6,000.00
        full_pattern = re.match(
            rf"^(.+?)\s+(\d+(?:\.\d+)?)\s+{money}\s+{money}$",
            line,
            re.IGNORECASE
        )

        if full_pattern:
            description = full_pattern.group(1).strip()

            if not description.lower().startswith(ignored_starts):
                add_item(
                    description,
                    full_pattern.group(2),
                    full_pattern.group(3),
                    full_pattern.group(4)
                )

                i += 1
                continue

        # Pattern 2:
        # Description
        # Quantity
        # Unit price
        # Amount
        if i + 3 < len(lines):
            description = lines[i]
            quantity = lines[i + 1]

            unit_match = re.fullmatch(
                money, lines[i + 2], re.IGNORECASE
            )

            amount_match = re.fullmatch(
                money, lines[i + 3], re.IGNORECASE
            )

            if (
                not description.lower().startswith(ignored_starts)
                and re.fullmatch(r"\d+(?:\.\d+)?", quantity)
                and unit_match
                and amount_match
            ):
                add_item(
                    description,
                    quantity,
                    unit_match.group(1),
                    amount_match.group(1)
                )

                i += 4
                continue

        # Pattern 3:
        # Description and unit price on one line.
        # Amount on the next line.
        #
        # Example:
        # A4 copier paper — 500-sheet ream 250.00
        # 5,000.00
        split_pattern = re.match(
            rf"^(.+?)\s+{money}$",
            line,
            re.IGNORECASE
        )

        if split_pattern and i + 1 < len(lines):
            description = split_pattern.group(1).strip()
            unit_price = split_pattern.group(2)

            next_amount = re.fullmatch(
                money, lines[i + 1], re.IGNORECASE
            )

            if (
                next_amount
                and not description.lower().startswith(ignored_starts)
            ):
                price = float(clean_amount(unit_price))
                total = float(clean_amount(next_amount.group(1)))

                # Infer quantity only if the division is exact.
                if price > 0:
                    quantity = total / price

                    if abs(quantity - round(quantity)) < 0.000001:
                        add_item(
                            description,
                            round(quantity),
                            unit_price,
                            next_amount.group(1)
                        )

                        i += 2
                        continue

        i += 1

    return line_items


def extract_invoice_fields(text):
    """Extract important invoice information from invoice text."""

    fields = {}

    # Invoice number
    invoice_number = re.search(
        r"Invoice\s*Number\s*[:\-]?\s*\n?\s*([A-Z0-9\-\/]+)",
        text,
        re.IGNORECASE
    )

    # Invoice date
    invoice_date = re.search(
        r"Invoice\s*Date\s*[:\-]?\s*\n?\s*([\w\-\/]+)",
        text,
        re.IGNORECASE
    )

    # Due date
    due_date = re.search(
        r"Due\s*Date\s*[:\-]?\s*\n?\s*([\w\-\/]+)",
        text,
        re.IGNORECASE
    )

    # Vendor detection
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    vendor = None

    for line in lines:
        if (
            line.upper() not in [
                "SAMPLE SUPPLIER INVOICE",
                "SAMPLE SUPPLIER INVOICE 2",
                "SAMPLE SUPPLIER INVOICE 3",
                "SAMPLE SUPPLIER INVOICE 4"
            ]
            and "TRAINING DOCUMENT" not in line.upper()
            and not line.lower().startswith(
                (
                    "invoice",
                    "due date",
                    "purchase order",
                    "currency",
                    "payment terms",
                    "bill to"
                )
            )
            and not re.match(r"^\d", line)
            and line.upper() not in [
                "MISSING", "NONE", "N/A"
            ]
        ):
            vendor = line
            break

    # Reject placeholder invoice numbers.
    invoice_number_value = (
        invoice_number.group(1).strip()
        if invoice_number else None
    )

    if invoice_number_value and invoice_number_value.upper() in [
        "MISSING",
        "NONE",
        "NULL",
        "N/A",
        "NA",
        "UNKNOWN"
    ]:
        invoice_number_value = None

    def find_amount(pattern):
        match = re.search(pattern, text, re.IGNORECASE)
        return clean_amount(match.group(1)) if match else None

    # Financial fields
    subtotal = find_amount(
        r"Subtotal\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+\.\d{2})"
    )

    tax = find_amount(
        r"Tax\s*\([^)]*\)\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+\.\d{2})"
    )

    grand_total = find_amount(
        r"Grand\s*Total\s*[:\-]?\s*(?:INR|Rs\.?|₹)?\s*([\d,]+\.\d{2})"
    )

    fields["vendor"] = vendor

    fields["invoice_number"] = invoice_number_value

    fields["invoice_date"] = (
        invoice_date.group(1) if invoice_date else None
    )

    fields["due_date"] = (
        due_date.group(1) if due_date else None
    )

    fields["subtotal"] = subtotal
    fields["tax"] = tax
    fields["grand_total"] = grand_total

    fields["line_items"] = extract_line_items(text)

    return fields
