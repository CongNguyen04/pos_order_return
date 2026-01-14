# -*- coding: utf-8 -*-
{
    'name': "POS Order Return - Hide List with Search",

    'summary': "Ẩn danh sách đơn hàng hoàn trả, cho phép tìm kiếm đơn theo nhu cầu",

    'description': """
    POS Order Return - Hide List with Search
    ========================================
    Module mở rộng cho **POS Order Return**:
    - Thêm cấu hình trong POS Config cho phép bật/tắt danh sách đơn hàng hoàn trả.
    - Khi danh sách bị ẩn, người dùng vẫn có thể tìm kiếm đơn hàng hoàn trả theo:
    * Mã đơn hàng
    * Thông tin liên quan khác
    - Giúp đơn giản hóa giao diện POS, nhưng vẫn đảm bảo tra cứu đơn khi cần.
    """,

    'author': "Connecta",
    'website': "https://connecta.vn",

    'category': 'POS Order Return/Hide List with Search',
    'version': '18.0.1.0.0',

    'depends': [
        'base',
        'pos_order_return_v18',
        'point_of_sale',
    ],

    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
        'views/res_config_setting_view.xml',
    ],

    'assets': {
        'point_of_sale._assets_pos': [
            'pos_order_return_v18_hide_list/static/src/**/*',
        ],
    },

    'demo': [],
    'license': 'LGPL-3',
    'application': False,
    'installable': True,
    'auto_install': False,
}
