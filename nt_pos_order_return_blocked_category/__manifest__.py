# -*- coding: utf-8 -*-
{
    "name": "POS Order Return - Blocked Category",
    "summary": "Chặn hoàn trả sản phẩm thuộc danh mục bị giới hạn trong POS",
    "description": """
        POS Order Return - Blocked Category
        ===================================
        Module mở rộng cho **POS Order Return**:
        - Cho phép cấu hình danh mục sản phẩm bị chặn không được hoàn trả.
        - Ngăn nhân viên POS hoàn trả các sản phẩm thuộc danh mục bị giới hạn.
        - Hỗ trợ quản lý chính sách hoàn trả chi tiết hơn.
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
            "pos_order_return_v18_blocked_category/static/src/**/*",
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
