# -*- coding: utf-8 -*-
{
    "name": "POS Order Return & Exchange Management",
    "summary": "Enhanced product exchange with flexible value-based conditions directly in Odoo POS",
    "description": """
        This extension advances Odoo Point of Sale by introducing configurable product exchange capabilities alongside returns. Administrators can enforce exchange rules requiring the new items' total value to be equal to or greater than the returned items' value (ensuring total exchange order > 0), promoting fair exchanges and potential up-sells. The feature is fully toggleable per POS configuration — deactivate it anytime to revert to standard return/refund behavior.
        - Key features:
        • Flexible exchange mode: Replace returned items with new products of equal or higher total value directly in the POS return/exchange dialog
        • Value-based condition enforcement: New exchange cart must have total amount ≥ returned value (prevents down-value exchanges); system validates and blocks invalid attempts with clear notification (e.g., "Exchange total must be at least equal to returned value")
        • Per-POS configuration: Enable/disable exchange rules independently on each POS config — ideal for different store policies or testing
        • Seamless integration: Built on top of the return workflow; cashiers select return items, then add exchange products in the same intuitive interface
        • Automatic recalculation: Handles price differences (customer pays extra if higher value; no refund if equal) with compatible payment methods
        • No backend access required: Full process handled in POS for faster service and better customer experience
        • Compatible with standard Odoo POS features, including multi-payment, receipts, and other return enhancements
    """,
    "author": "Connecta",
    "website": "https://connecta.vn",
    "maintainer": "congnt",
    "category": "Point of Sale",
    "version": "18.0.1.0.0",
    "license": "OPL-1",
    "depends": [
        "base",
        "nt_pos_order_return",
        "point_of_sale",
    ],
    "data": ["views/pos_config_views.xml", "views/res_config_settings_view.xml"],
    "assets": {
        "point_of_sale._assets_pos": [
            "nt_pos_order_return_exchange_enhancement/static/src/**/*",
        ],
    },
    "images": [
        "static/description/banner_module_exchange.png",
    ],
    "installable": True,
    "application": False,
    "price": 15.0,
    "currency": "USD",
}
