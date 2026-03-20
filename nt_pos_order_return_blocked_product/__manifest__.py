# -*- coding: utf-8 -*-
{
    "name": "POS Order Return - Blocked Products",
    "summary": "Block individual products from being returned directly in Odoo POS",
    "description": """
       This extension provides granular control over product returns in Odoo Point of Sale by allowing administrators to mark specific products as non-returnable directly from the product form. Blocked products remain visible in the return dialog for reference but cannot be selected or processed, with an immediate notification to the cashier — helping enforce return policies and reduce abuse on sensitive or promotional items.
        Key Features:
        • Simple backend configuration: Add a "Non-returnable" checkbox directly on the product form view for individual flagging
        • In the POS return dialog: Non-returnable products are displayed (e.g., grayed out or clearly marked) but cannot be added to the return list or adjusted. And that line contains notification for the reason why it’s unable to perform any actions.
        • Prevents policy violations: Ideal for restricting returns on perishable goods, clearance items, customized products, or items with special promotions
        • No impact on normal sales workflow — only affects the return process
        • Seamless integration with standard Odoo POS return interface and compatible with other return enhancement modules
    """,
    "author": "Connecta",
    "website": "https://connecta.vn",
    "maintainer": "congnt",
    "category": "Point of Sale",
    "version": "18.0.1.0.0",
    "depends": [
        "base",
        "product",
        "point_of_sale",
        "nt_pos_order_return",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/product_product_views.xml",
        "views/res_config_setting_view.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "nt_pos_order_return_blocked_product/static/src/**/*",
        ],
    },
    "images": [
        "static/description/banner_module_blocked_product.png",
    ],
    "demo": [],
    "license": "OPL-1",
    "application": False,
    "installable": True,
    "auto_install": False,
    "price": 15.0,
    "currency": "USD",
}
