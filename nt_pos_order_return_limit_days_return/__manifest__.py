# -*- coding: utf-8 -*-
{
    "name": "POS Order Return - Limit Days Return",
    "summary": "Enforce time-limited product returns in Odoo POS based on company return policy",
    "description": """
        This extension empowers administrators to implement strict return deadlines in Odoo Point of Sale by setting a maximum number of days allowed for returns after the original purchase date. Orders exceeding the configured period are automatically blocked from return processing in the POS interface, with an immediate notification displayed to the cashier — ensuring compliance with company policies, reducing fraud risks, and preventing outdated returns.
        - Key features:
        • Simple configuration in POS settings: Define the return window (e.g., 7 days, 30 days) directly in the main Point of Sale configuration form — applies globally or per POS session
        • Automatic time validation: Compares the current date against the original order date; blocks returns if the elapsed time exceeds the limit
        • Clear user notification: Information when attempting to process an ineligible order (e.g., "Return not allowed: Order exceeds the [X]-day return policy period")
        • Seamless POS integration: Fully embedded in the return workflow — eligible orders process normally, ineligible ones are instantly rejected without backend intervention
        • Policy enforcement: Ideal for perishable goods, promotional items, or standard retail return windows to maintain consistent customer service
        • No disruption to valid returns: Only affects orders past the deadline; supports full or partial returns within the allowed period
        • Compatible with standard Odoo POS features and other return-related modules (e.g., blocked categories/products)
    """,
    "author": "Connecta",
    "website": "https://connecta.vn",
    "maintainer": "congnt",
    "category": "Point of Sale",
    "version": "18.0.1.0.0",
    "depends": ["base", "point_of_sale", "nt_pos_order_return"],
    "data": [
        "security/ir.model.access.csv",
        "views/res_config_setting.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "nt_pos_order_return_limit_days_return/static/src/**/*",
        ],
    },
    "images": [
        "static/description/banner_module_limit.png",
    ],
    "demo": [],
    "license": "OPL-1",
    "application": False,
    "installable": True,
    "auto_install": False,
    "price": 15.0,
    "currency": "USD",
}
