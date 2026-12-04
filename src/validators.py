"""
PayPulse™ Enterprise Currency & Payment Validation Module
Author: Sam Junior (Junior Backend Developer)
"""
from typing import Set

SUPPORTED_CURRENCIES: Set[str] = {"INR", "USD", "EUR", "GBP"}

def validate_currency(currency_code: str) -> bool:
    """
    Validates if the provided ISO-4217 currency is supported by the gateway.
    Returns True if supported, False otherwise.
    """
    if not currency_code or not isinstance(currency_code, str):
        return False
    return currency_code.upper() in SUPPORTED_CURRENCIES
