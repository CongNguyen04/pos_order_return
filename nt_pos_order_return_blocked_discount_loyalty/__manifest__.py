# -*- coding: utf-8 -*-
{
    "name": "POS Order Return - Block Loyalty Discount",
    "summary": "Chặn hoàn đơn POS khi đơn hàng đã áp dụng các chương trình khuyến mãi hoặc loyalty.",
    "description": """
POS Order Return - Block Discount/Loyalty
=========================================

Module mở rộng cho Odoo POS:

- Không cho phép hoàn đơn nếu đơn hàng đã áp dụng các chương trình giảm giá, khuyến mãi hoặc loyalty.
- Tự động kiểm tra các loại chương trình như: giảm giá theo sản phẩm, giảm giá theo hoá đơn, loyalty reward, coupon, v.v.
- Ngăn chặn hoàn đơn nhằm đảm bảo tuân thủ chính sách bán hàng và tránh gian lận.
- Hiển thị thông báo rõ ràng cho nhân viên khi đơn hàng không đủ điều kiện hoàn trả.

Module phù hợp cho các mô hình bán lẻ muốn kiểm soát chặt việc hoàn hàng khi đơn đã được hưởng ưu đãi.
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
            "pos_order_return_v18_blocked_discount_loyalty/static/src/**/*",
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
