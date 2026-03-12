# -*- coding: utf-8 -*-
{
    "name": "POS Order Return & Exchange Management",
    "summary": "Handle product returns and exchanges directly in Odoo POS",
    "description": """
This module enhances Odoo Point of Sale by adding advanced
return and exchange functionalities.

Key features:
- Return POS orders partially or fully
- Exchange returned products with new products
- Automatically create exchange orders from returned orders
- Maintain correct accounting and POS order linkage
- Designed for Odoo 18 POS architecture

This module focuses on improving in-store return and exchange
flows while keeping POS operations fast and reliable.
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
            "pos_order_return_v18_exchange_enhancement/static/src/**/*",
        ],
    },
    "images": [
        "static/description/background.png",
    ],
    "installable": True,
    "application": False,
    "price": "15.0",
    "currency": "USD",
}
