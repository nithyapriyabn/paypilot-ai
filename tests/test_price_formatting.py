"""Fix 9 - currency formatting, including correct INR representation."""

from agent.backend.tools.interface.tools import formatPrice


def test_inr_uses_rupee_symbol():
    assert formatPrice(1234.5, "INR") == "₹1,234.50"


def test_inr_uses_indian_digit_grouping():
    # Lakh/crore grouping: last three digits, then groups of two.
    assert formatPrice(123456.5, "INR") == "₹1,23,456.50"
    assert formatPrice(12345678.0, "INR") == "₹1,23,45,678.00"


def test_inr_small_amounts_are_unaffected_by_grouping():
    assert formatPrice(99.0, "INR") == "₹99.00"
    assert formatPrice(999.99, "INR") == "₹999.99"


def test_inr_negative_amount_keeps_sign_before_symbol_digits():
    assert formatPrice(-1234.5, "INR") == "₹-1,234.50"


def test_inr_lowercase_currency_code_is_handled():
    assert formatPrice(1234.5, "inr") == "₹1,234.50"


def test_existing_currencies_are_unchanged():
    assert formatPrice(1234.5, "USD") == "$1,234.50"
    assert formatPrice(1234.5, "EUR") == "€1,234.50"
    assert formatPrice(1234.5, "GBP") == "£1,234.50"


def test_unknown_currency_falls_back_to_code_suffix():
    assert formatPrice(1234.5, "JPY") == "1,234.50 JPY"


def test_empty_currency_code_omits_the_suffix():
    assert formatPrice(1234.5, "") == "1,234.50"
