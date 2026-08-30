"""Fix 4 - `create_cart_widget` must never dereference a `None` store cart."""

from agent.backend.state import keys
from agent.backend.tools.interface.tools import create_cart_widget
from agent.backend.types.types import WidgetType
from tests.helpers import FakeToolContext, make_state_cart_product, make_store_cart


def test_empty_state_and_no_store_cart_returns_empty_cart_widget():
    ctx = FakeToolContext()
    widget = create_cart_widget(ctx)  # type: ignore[arg-type]

    assert widget.type == WidgetType.CART
    assert "Your cart is empty." in widget.raw_html_string


def test_items_in_state_but_no_store_cart_does_not_raise():
    # This is the case that previously raised AttributeError on None.
    ctx = FakeToolContext({
        keys.CART_STATE_KEY: {
            "id_to_product": {"gid://shopify/Product/1": make_state_cart_product()}
        }
    })

    widget = create_cart_widget(ctx)  # type: ignore[arg-type]

    assert widget.type == WidgetType.CART
    # Line items are still shown...
    assert "Leather Tote" in widget.raw_html_string
    # ...but no totals and no checkout link, because there is no store cart.
    assert "Proceed to Checkout" not in widget.raw_html_string
    assert widget.data["checkout_url"] is None
    assert widget.data["totals_available"] is False
    assert widget.data["item_count"] == 1


def test_store_cart_present_renders_totals_and_checkout_link():
    ctx = FakeToolContext({
        keys.CART_STATE_KEY: {
            "id_to_product": {"gid://shopify/Product/1": make_state_cart_product()}
        },
        keys.STORE_CART: make_store_cart(),
    })

    widget = create_cart_widget(ctx)  # type: ignore[arg-type]

    assert widget.type == WidgetType.CART
    assert "Proceed to Checkout" in widget.raw_html_string
    assert "https://example.myshopify.com/checkout/abc" in widget.raw_html_string
    assert widget.data["checkout_url"] == "https://example.myshopify.com/checkout/abc"
    assert widget.data["total_amount"] == 10145.64
    # INR totals render with the rupee symbol and Indian grouping.
    assert "₹10,145.64" in widget.raw_html_string


def test_store_cart_without_tax_renders_zero_tax():
    store_cart = make_store_cart()
    store_cart["tax_amount"] = None
    ctx = FakeToolContext({
        keys.CART_STATE_KEY: {
            "id_to_product": {"gid://shopify/Product/1": make_state_cart_product()}
        },
        keys.STORE_CART: store_cart,
    })

    widget = create_cart_widget(ctx)  # type: ignore[arg-type]

    assert widget.data["tax_amount"] == 0
    assert "₹0.00" in widget.raw_html_string
