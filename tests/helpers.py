"""Shared test helpers for the Phase 0 stabilization tests."""

from typing import Any


class FakeToolContext:
    """Minimal stand-in for ADK's ToolContext.

    The tools under test only ever touch ``tool_context.state``, which behaves
    like a dict, so a plain dict is enough.
    """

    def __init__(self, state: dict[str, Any] | None = None):
        self.state: dict[str, Any] = state if state is not None else {}


def make_price(amount: float = 100.0, currency_code: str = "USD") -> dict[str, Any]:
    return {"amount": amount, "currency_code": currency_code}


def make_product_dict(
    product_id: str = "gid://shopify/Product/1",
    title: str = "Leather Tote",
    description: str = "A roomy leather tote.",
    amount: float = 4299.0,
    currency_code: str = "INR",
    image: str = "https://example.com/tote.png",
) -> dict[str, Any]:
    return {
        "id": product_id,
        "variant_id": "gid://shopify/ProductVariant/1",
        "title": title,
        "description": description,
        "price": make_price(amount, currency_code),
        "image": image,
    }


def make_state_cart_product(
    product_id: str = "gid://shopify/Product/1",
    title: str = "Leather Tote",
    quantity: int = 2,
    amount: float = 4299.0,
    currency_code: str = "INR",
) -> dict[str, Any]:
    return {
        "id": product_id,
        "variant_id": "gid://shopify/ProductVariant/1",
        "quantity": quantity,
        "title": title,
        "description": "A roomy leather tote.",
        "image_url": "https://example.com/tote.png",
        "price": make_price(amount, currency_code),
    }


def make_store_cart(
    checkout_url: str = "https://example.myshopify.com/checkout/abc",
    currency_code: str = "INR",
) -> dict[str, Any]:
    return {
        "checkout_url": checkout_url,
        "subtotal_amount": make_price(8598.0, currency_code),
        "tax_amount": make_price(1547.64, currency_code),
        "total_amount": make_price(10145.64, currency_code),
    }
