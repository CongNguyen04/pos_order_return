# -*- coding: utf-8 -*-
{
    "name": "POS Order Return - Limit Days Return",
    "summary": "Giới hạn số ngày được phép hoàn trả đơn hàng trong POS",
    "description": """
        POS Limit Days Return
        =====================
        Module mở rộng cho Odoo POS:
        - Cho phép cấu hình số ngày tối đa được phép hoàn trả đơn hàng.
        - Tự động từ chối hoàn trả nếu quá hạn.
        - Quản lý chính sách hoàn hàng chặt chẽ, hạn chế gian lận.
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
            "pos_order_return_v18_limit_days_return/static/src/**/*",
        ],
    },
    "images": [
        "static/description/background.png",
    ],
    "demo": [],
    "license": "OPL-1",
    "application": False,
    "installable": True,
    "auto_install": False,
    "price": "15.0",
    "currency": "USD",
}
