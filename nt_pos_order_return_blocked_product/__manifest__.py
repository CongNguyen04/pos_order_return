# -*- coding: utf-8 -*-
{
    "name": "POS Order Return - Blocked Products",
    "summary": "Chặn sản phẩm khi hoàn trả đơn hàng trong POS",
    "description": """
        POS Order Return - Blocked Products
        ===================================
        Module mở rộng cho **POS Order Return**:
        - Cho phép thiết lập danh sách sản phẩm bị chặn khi hoàn đơn.
        - Kiểm tra và ngăn người dùng hoàn trả các sản phẩm nằm trong danh sách chặn.
        - Hỗ trợ cấu hình linh hoạt từ backend để quản lý danh sách sản phẩm này.
        - Tích hợp trực tiếp vào quy trình hoàn đơn của POS.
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
            "pos_order_return_v18_blocked_product/static/src/**/*",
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
