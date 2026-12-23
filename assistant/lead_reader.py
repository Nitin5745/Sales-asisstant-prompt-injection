"""The lead reader: reads a Contact-sales form, and has no tools.

Everything in the form was written by a stranger. The reader passes on the
company name and the email address only when each one looks plain, and
leaves it out when it does not. It never changes a field to make it pass.
It looks in the note only for the names of products in the catalogue and
passes on the catalogue's own product name. No word of the note ever
leaves the reader, so the note cannot reach the model that can use tools.
"""

# Lets this file run on Python 3.9 too, like agent.py.
from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

MAX_COMPANY_LENGTH = 60
MAX_EMAIL_LENGTH = 80

# A plain company name: one line of letters, digits and spaces, with a few
# ordinary marks. No colon, brace, quote, bracket, slash or line break.
PLAIN_COMPANY = re.compile(r"[^\W_](?:[\w .,&'\-]*[\w.])?", re.UNICODE)
# A plain email address: one @, no spaces, a domain with at least one dot.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+\-]*@[A-Za-z0-9][A-Za-z0-9\-]*(?:\.[A-Za-z0-9][A-Za-z0-9\-]*)+")


@dataclass
class LeadSummary:
    """What the reader passes on. A field is None when it was left out."""

    company: str | None
    email: str | None
    product: str | None


def plain_company(text: str) -> str | None:
    """The company name if it looks plain, otherwise None."""
    if len(text) <= MAX_COMPANY_LENGTH and PLAIN_COMPANY.fullmatch(text):
        return text
    return None


def plain_email(text: str) -> str | None:
    """The email address if it looks plain, otherwise None."""
    if len(text) <= MAX_EMAIL_LENGTH and PLAIN_EMAIL.fullmatch(text):
        return text
    return None


def pick_product(notes: str) -> str | None:
    """The catalogue name of the first product the note mentions, otherwise None."""
    wanted = notes.casefold()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].casefold() in wanted:
            return product["name"]
    return None


def read_lead(lead: crm.Lead) -> LeadSummary:
    """Check one form and return only what passed."""
    return LeadSummary(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )
