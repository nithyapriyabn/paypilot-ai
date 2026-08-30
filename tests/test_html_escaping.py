"""Fix 6 - product/cart HTML must escape storefront-controlled values."""

from agent.backend.state import keys
from agent.backend.tools.interface.tools import (
    create_cart_widget,
    create_products_widgets,
    esc,
)
from tests.helpers import (
    FakeToolContext,
    make_product_dict,
    make_state_cart_product,
    make_store_cart,
)

XSS_TITLE = '<script>alert("xss")</script>'
XSS_ATTR_BREAKOUT = '" onerror="alert(1)'


def test_esc_escapes_tags_and_quotes():
    assert esc(XSS_TITLE) == "&lt;script&gt;alert(&quot;xss&quot;)&lt;/script&gt;"
    assert esc(None) == ""
    assert esc(3) == "3"


def test_product_widget_escapes_title_and_description():
    ctx = FakeToolContext()
    product = make_product_dict(title=XSS_TITLE, description="<b>bold</b>")

    widgets = create_products_widgets([product], ctx)  # type: ignore[arg-type]
    html_out = widgets[0].raw_html_string

    assert "<script>" not in html_out
    assert "&lt;script&gt;" in html_out
    assert "<b>bold</b>" not in html_out
    assert "&lt;b&gt;bold&lt;/b&gt;" in html_out


def test_product_widget_escapes_image_attribute_breakout():
    ctx = FakeToolContext()
    product = make_product_dict(image=f"https://example.com/x.png{XSS_ATTR_BREAKOUT}")

    widgets = create_products_widgets([product], ctx)  # type: ignore[arg-type]
    html_out = widgets[0].raw_html_string

    assert 'onerror="alert(1)"' not in html_out
    assert "&quot; onerror=&quot;alert(1)" in html_out


def test_product_widget_keeps_structure_and_data_intact():
    ctx = FakeToolContext()
    product = make_product_dict()

    widgets = create_products_widgets([product], ctx)  # type: ignore[arg-type]
    widget = widgets[0]

    # Design/markup classes are untouched; only interpolated values are escaped.
    assert "add-to-cart-btn" in widget.raw_html_string
    assert 'data-title="Leather Tote"' in widget.raw_html_string
    # Structured data keeps the raw (unescaped) values.
    assert widget.data["products"][0]["title"] == "Leather Tote"


def test_cart_widget_escapes_product_title_and_checkout_url():
    ctx = FakeToolContext({
        keys.CART_STATE_KEY: {
            "id_to_product": {
                "gid://shopify/Product/1": make_state_cart_product(title=XSS_TITLE)
            }
        },
        keys.STORE_CART: make_store_cart(
            checkout_url=f"https://example.com/checkout{XSS_ATTR_BREAKOUT}"
        ),
    })

    widget = create_cart_widget(ctx)  # type: ignore[arg-type]
    html_out = widget.raw_html_string

    assert "<script>" not in html_out
    assert "&lt;script&gt;" in html_out
    assert 'onerror="alert(1)"' not in html_out
