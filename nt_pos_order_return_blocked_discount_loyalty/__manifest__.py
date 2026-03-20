# -*- coding: utf-8 -*-
{
    "name": "POS Order Return - Block Loyalty Discount",
    "summary": "Prevent returns for orders using specific promotions, discounts, or loyalty programs in Odoo POS",
    "description": """
        This native extension strengthens return policy enforcement in Odoo Point of Sale by allowing administrators to configure return restrictions directly within each Promotion Program. Choose from flexible blocking options to prevent abuse — such as refunding items to reclaim cash from redeemed points, vouchers, or promotional rewards — while preserving normal returns for unaffected items.
        - Key Features:
        • Granular per-promotion configuration: Enable return blocking directly in the Promotion Program form with 4 flexible options:
        • Option 1: Block specific products — Prevent returning lines tied to the promotion (e.g., discounted items); non-promotion lines remain returnable; clear warning in POS return dialog (e.g., "This item is blocked due to applied promotion")
        • Option 2: Block entire order — Completely disable returns for any order that used this promotion; immediate notification in the return dialog
        • Option 3: For "Buy X Get Y" promotions — Block returns of the free/gifted item (Y line) to prevent exploiting free rewards
        • Option 4: For "Buy X Get Y" with additional paid Y items — Allow partial return of extra Y items, but enforce limits (e.g., if 1 free + 2 paid Y, maximum 2 Y returnable instead of 3); intelligent quantity validation in POS
        • User-friendly feedback: Reason for unable to perform any actions in product lines
        • Seamless integration: Works natively with Odoo's Discount, Loyalty, Coupons, and Promotions without disrupting standard POS workflow
        • Ideal for protecting revenue on time-limited offers, loyalty redemptions, or buy-get promotions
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
        "loyalty",
        "pos_loyalty",
    ],
    "data": [
        "views/loyalty_program_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "nt_pos_order_return_blocked_discount_loyalty/static/src/**/*",
        ],
    },
    "demo": [],
    "images": [
        "static/description/banner_module_blocked_discount_loyalty.png",
    ],
    "license": "OPL-1",
    "application": False,
    "installable": True,
    "auto_install": False,
    "price": 15.0,
    "currency": "USD",
}
