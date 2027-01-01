
from decimal import Decimal, InvalidOperation
from datetime import datetime


def validate_invoice(invoice_data):
    """Validate extracted invoice fields and financial totals."""

    checks = []

    # 1. Check required fields
    required_fields = [
        "vendor",
        "invoice_number",
        "invoice_date",
        "due_date",
        "subtotal",
        "tax",
        "grand_total"
    ]

    for field in required_fields:
        if not invoice_data.get(field):
            checks.append({
                "check": f"Missing {field}",
                "status": "FAIL",
                "message": f"{field} was not extracted."
            })

    # 2. Validate invoice dates
    def parse_date(value):
        formats = ["%d-%b-%Y", "%d-%m-%Y", "%Y-%m-%d"]

        for date_format in formats:
            try:
                return datetime.strptime(value, date_format).date()
            except ValueError:
                continue

        return None

    invoice_date = invoice_data.get("invoice_date")
    due_date = invoice_data.get("due_date")

    if invoice_date and due_date:
        parsed_invoice_date = parse_date(invoice_date)
        parsed_due_date = parse_date(due_date)

        if not parsed_invoice_date or not parsed_due_date:
            checks.append({
                "check": "Date format",
                "status": "FAIL",
                "message": "One or both dates could not be interpreted."
            })

        elif parsed_due_date < parsed_invoice_date:
            checks.append({
                "check": "Date sequence",
                "status": "FAIL",
                "message": "Due date is earlier than invoice date."
            })

        else:
            checks.append({
                "check": "Date sequence",
                "status": "PASS",
                "message": "Invoice and due dates are valid."
            })

    # 3. Validate financial calculations
    try:
        subtotal = Decimal(str(invoice_data["subtotal"]))
        tax = Decimal(str(invoice_data["tax"]))
        grand_total = Decimal(str(invoice_data["grand_total"]))

        if not all(value.is_finite() for value in
                   [subtotal, tax, grand_total]):
            raise InvalidOperation

        if any(value < 0 for value in
               [subtotal, tax, grand_total]):
            raise InvalidOperation

        calculated_total = subtotal + tax

        if calculated_total == grand_total:
            checks.append({
                "check": "Total calculation",
                "status": "PASS",
                "message": "Subtotal + tax matches grand total."
            })

        else:
            checks.append({
                "check": "Total calculation",
                "status": "FAIL",
                "message": (
                    f"Expected {calculated_total}, "
                    f"but invoice shows {grand_total}."
                )
            })

    except (InvalidOperation, ValueError, TypeError, KeyError):
        checks.append({
            "check": "Total calculation",
            "status": "FAIL",
            "message": "Financial values are missing or invalid."
        })

    # 4. Determine review status
    has_errors = any(
        check["status"] == "FAIL"
        for check in checks
    )

    review_status = (
        "NEEDS ATTENTION"
        if has_errors
        else "READY FOR HUMAN REVIEW"
    )

    return {
        "checks": checks,
        "review_status": review_status
    }
