# -*- coding: utf-8 -*-
{
    "name": "POS Order Return - Hide List with Search",
    "summary": "Hide the default order history list in Odoo POS to improve speed and prevent selection errors",
    "description": """
        This extension cleans up the Odoo Point of Sale interface by optionally hiding the entire order history list view by default. Cashiers must actively search for past orders using specific criteria (receipt number, customer name, date, cashier, etc.) before any orders are displayed — reducing clutter, improving loading performance with high order volumes, and minimizing the risk of accidentally selecting the wrong order during returns.
        - Key features:
        • Global toggle in POS configuration: Enable/disable the "Hide Order History List" option from the main POS settings — applies to all sessions
        • Hidden by default when activated: The full order list is concealed on the return/refund screen to keep the interface clean and fast
        • Search-required access: Orders only appear after the cashier enters a valid search query (e.g., receipt number, customer name, order date, cashier name, or other filters)
        • Enhanced accuracy: Eliminates scrolling through long lists and reduces human error when selecting orders for return or exchange
        • No impact on core functionality: Searching and returning still work seamlessly once the correct order is found
        • Ideal for busy retail environments with high transaction volumes — faster POS response and cleaner workflow
        • Full compatibility with standard Odoo POS return process and other return-related modules
    """,
    "author": "Connecta",
    "website": "https://connecta.vn",
    "maintainer": "congnt",
    "category": "Point of Sale",
    "version": "18.0.1.0.0",
    "depends": [
        "base",
        "nt_pos_order_return",
        "point_of_sale",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/res_config_setting_view.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "nt_pos_order_return_hide_list/static/src/**/*",
        ],
    },
    "images": [
        "static/description/banner_module_hide.png",
    ],
    "demo": [],
    "license": "OPL-1",
    "application": False,
    "installable": True,
    "auto_install": False,
    "price": 15.0,
    "currency": "USD",
}
