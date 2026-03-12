{
    "name": "POS Realtime Notification System",
    "version": "18.0.1.0.0",
    "category": "Point of Sale",
    "summary": "Realtime notifications in POS + mass send from backend",
    "author": "Connecta",
    "maintainer": "congnt",
    "website": "https://connecta.vn",
    "depends": [
        "base",
        "point_of_sale",
        "nt_pos_order_return",
        "bus",
        "hr",
        "web",
        "mail",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "pos_realtime_notify/static/src/**/*",
        ],
        "web.assets_backend": [
            "pos_realtime_notify/static/src/backend/**/*",
        ],
    },
    "data": [
        "security/pos_notification_security.xml",
        "security/ir.model.access.csv",
        "views/pos_notification_views.xml",
        "views/res_users_views.xml",
        "views/pos_config_view.xml",
        "views/pos_order_view.xml",
        "views/res_config_setting.xml",
        "wizard/refund_reply_wizard.xml",
    ],
    "images": [
        "static/description/background.png",
    ],
    "installable": True,
    "application": False,
    "license": "OPL-1",
    "price": "15.0",
    "currency": "USD",
}
