# -*- coding: utf-8 -*-
{
    "name": "POS Order Return",
    "summary": "Efficient product returns and partial refunds directly in Odoo POS with optimized loading and simplified discount display",
    "description": """
        This native Odoo Point of Sale extension streamlines the return process, allowing cashiers to handle full or partial returns and refunds seamlessly within the POS interface — without switching to the backend. It delivers superior performance through optimized order loading, a cleaner and more intuitive return dialog, and consolidated discount visualization for faster, error-free processing.
        Key Features:
        • Optimized order loading mechanism to minimize performance impact, even with large order histories
        • Modern, user-friendly return dialog with clear layout for quick selection of items and quantities
        • Consolidated discount display: all line-level discounts are converted and shown as a single final discount rate per product — no need to scan multiple discount lines
        • Support full or partial returns/refunds with automatic recalculation of amounts and compatible payment methods
        • Intuitive integration into the existing POS workflow for minimal training required
        • Full compatibility with standard Odoo POS features, including receipt printing and multi-payment handling
    """,
    "author": "Connecta",
    "website": "https://connecta.vn",
    "maintainer": "congnt",
    "category": "Point of Sale",
    "version": "18.0.1.0.0",
    "depends": [
        "base",
        "bus",
        "hr",
        "web",
        "mail",
        "product",
        "pos_loyalty",
        "point_of_sale",
    ],
    "data": [
        "security/pos_notification_security.xml",
        "security/ir.model.access.csv",
        "views/product_product_view.xml",
        "views/product_category_views.xml",
        "views/loyalty_program_views.xml",
        "views/res_config_setting_view.xml",
        "views/pos_config_view.xml",
        "views/pos_notification_views.xml",
        "views/pos_order_view.xml",
        "views/res_users_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "nt_pos_order_return/static/src/**/*",
        ],
        "web.assets_backend": [
            "nt_pos_order_return/static/src/backend/**/*",
        ],
    },
    "demo": [],
    "images": [
        "static/description/banner_module_base.png",
    ],
    "license": "OPL-1",
    "application": False,
    "installable": True,
    "auto_install": False,
    "price": 35.0,
    "currency": "USD",
}
