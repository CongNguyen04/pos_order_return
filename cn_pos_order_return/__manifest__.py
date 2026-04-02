# -*- coding: utf-8 -*-
{
    "name": "All-in-One POS Order Return & Refund Order Management with Policy Enforcement",
    "summary": "A powerful all-in-one return order and refund order management solution for Odoo Point of Sale, enabling policy-driven returns, partial/full refunds, exchanges, and approval workflows with optimized performance and strict validation control.",
    "description": """
        This powerful extension transforms the default Odoo Point of Sale return workflow into a fully controlled, high-performance, and policy-compliant system. It combines multiple advanced features into a single unified solution, allowing businesses to manage returns, refunds, and exchanges with precision while preventing abuse and improving operational efficiency.
        Designed for real-world retail environments, the module supports everything from basic return handling to complex policy enforcement — including product/category restrictions, promotion-based blocking, return time limits, and real-time manager approvals.
        The system enhances usability with a modern and intuitive return interface, optimized order loading for large datasets, and streamlined discount visualization, ensuring cashiers can process returns quickly and accurately without backend access.
        Beyond returns, it introduces flexible product exchange capabilities with value-based rules to encourage up-selling while maintaining fairness. Additional performance-focused features such as hiding the order history list reduce system load and minimize user errors in high-volume environments.
        With seamless integration into the existing POS workflow, full compatibility with standard Odoo features, and extensive configurability per POS, this module is ideal for businesses seeking to enforce strict return policies, reduce fraud, and deliver a faster, more reliable checkout experience.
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
        "wizard/refund_reply_wizard.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "cn_pos_order_return/static/src/**/*",
        ],
        "web.assets_backend": [
            "cn_pos_order_return/static/src/backend/**/*",
        ],
    },
    "demo": [],
    "images": [
        "static/description/banner.png",
    ],
    "license": "OPL-1",
    "application": False,
    "installable": True,
    "auto_install": False,
    "price": 150.000,
    "currency": "USD",
}
