# -*- coding: utf-8 -*-
{
    "name": "POS Order Return - Blocked Category",
    "summary": "Prevent returns for specific product categories directly in Odoo POS",
    "description": """
        This extension enhances control over product returns in Odoo Point of Sale by allowing administrators to designate entire product categories as non-returnable. Once configured, items from blocked categories appear in the return dialog for reference but cannot be selected or processed — preventing unauthorized or policy-violating refunds while maintaining a seamless cashier experience.
        Key Features:
        • Flexible configuration: Set non-returnable status globally via POS configuration settings or directly on individual product categories
        • Non-returnable checkbox ("Non-returnable") added to product category form for quick setup
        • In the POS return dialog: Products from blocked categories are displayed (grayed out or marked) but cannot be selected/added to the return list. And that line contains notification for the reason why it’s unable to perform any actions.
        • Prevents policy abuse: Ideal for restricting returns on perishable goods, promotional items, or special categories without backend intervention during checkout
        • Full compatibility with standard Odoo POS return workflow and other return-related modules
    """,
    "author": "Connecta",
    "website": "https://connecta.vn",
    "maintainer": "congnt",
    "category": "Point of Sale",
    "version": "18.0.1.0.0",
    "depends": [
        "base",
        "point_of_sale",
        "nt_pos_order_return",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/product_category_views.xml",
        "views/res_config_setting_view.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "nt_pos_order_return_blocked_category/static/src/**/*",
        ],
    },
    "demo": [],
    "images": [
        "static/description/banner_module_blocked_category.png",
    ],
    "license": "OPL-1",
    "application": False,
    "installable": True,
    "auto_install": False,
    "price": 15.0,
    "currency": "USD",
}
