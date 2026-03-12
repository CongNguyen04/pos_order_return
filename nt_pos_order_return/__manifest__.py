# -*- coding: utf-8 -*-
{
    "name": "POS Order Return",
    "summary": "Quản lý hoàn trả đơn hàng trong POS",
    "description": """
        POS Order Return
        ================
        Module mở rộng cho Odoo POS:
        - Cho phép hoàn trả đơn hàng trực tiếp từ POS.
        - Quản lý số lượng hàng hoàn trả.
        - Hỗ trợ quy trình xác nhận hoàn đơn.
    """,
    "author": "Connecta",
    "website": "https://connecta.vn",
    "maintainer": "congnt",
    "category": "Point of Sale",
    "version": "18.0.1.0.0",
    "depends": [
        "base",
        "point_of_sale",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/res_config_setting_view.xml",
        "views/pos_config_view.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_order_return_v18/static/src/**/*",
        ],
    },
    "demo": [],
    "images": [
        "static/description/background.png",
    ],
    "license": "OPL-1",
    "application": False,
    "installable": True,
    "auto_install": False,
    "price": "15.0",
    "currency": "USD",
}
