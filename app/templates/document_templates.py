"""
document_templates.py
---------------------
Template-based extraction configuration.
Each document type has a list of fields to extract.
The LLM uses these field names to know what to look for in the OCR text.

Design Pattern: Template Method — each doc type has a fixed "template" of fields.
"""

from typing import Dict, List               # type hints


# ── Field Templates ───────────────────────────────────────────────────────────
# Each key is a document type; value is a list of fields to extract.
# The LLM is told to extract exactly these fields from the OCR text.

DOCUMENT_TEMPLATES: Dict[str, List[str]] = {

    # Aadhaar Card fields
    "aadhaar": [
        "name",             # Full name on the card
        "aadhaar_number",   # 12-digit Aadhaar number
        "date_of_birth",    # DOB in DD/MM/YYYY format
        "gender",           # Male / Female / Other
        "address",          # Full address printed on card
    ],

    # Driving Licence fields
    "driving": [
        "name",             # Holder's full name
        "licence_number",   # DL number
        "date_of_birth",    # DOB
        "issue_date",       # Date licence was issued
        "expiry_date",      # Date licence expires
        "vehicle_class",    # e.g. LMV, MCWG
        "address",          # Address on licence
    ],

    # Passport fields
    "passport": [
        "surname",          # Last name
        "given_names",      # First and middle names
        "passport_number",  # Passport number
        "nationality",      # Nationality code (e.g. IND)
        "date_of_birth",    # DOB
        "sex",              # M / F
        "place_of_birth",   # City/country of birth
        "date_of_issue",    # Passport issue date
        "date_of_expiry",   # Passport expiry date
    ],

    # Invoice fields
    "invoice": [
        "invoice_number",   # Unique invoice ID
        "invoice_date",     # Date of invoice
        "vendor_name",      # Company/person who issued invoice
        "customer_name",    # Company/person billed
        "total_amount",     # Total amount due
        "tax_amount",       # Tax (GST/VAT etc.)
        "items",            # List of items (description)
    ],
}


def get_template(document_type: str) -> List[str]:
    """
    Return the list of fields to extract for a given document type.

    Args:
        document_type: one of 'aadhaar', 'driving', 'passport', 'invoice'

    Returns:
        List of field names to extract from the document.

    Raises:
        ValueError: if the document type is not supported.
    """
    # Convert to lowercase to handle case-insensitive input
    doc_type = document_type.lower()

    if doc_type not in DOCUMENT_TEMPLATES:
        # Raise a clear error so the caller knows what went wrong
        raise ValueError(
            f"Unsupported document type: '{document_type}'. "
            f"Supported types: {list(DOCUMENT_TEMPLATES.keys())}"
        )

    return DOCUMENT_TEMPLATES[doc_type]
