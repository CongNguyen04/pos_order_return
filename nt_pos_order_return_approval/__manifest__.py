{
    "name": "POS Order Return Approval Real-Time Manager Authorization Workflow",
    "version": "18.0.1.0.0",
    "category": "Point of Sale",
    "summary": "Real-time manager approval workflow for POS returns and refunds via notifications",
    "description": """
        This advanced extension introduces a secure, real-time approval process for product returns and refunds in Odoo Point of Sale. Cashiers must submit return requests for manager review before processing — preventing unauthorized refunds and ensuring policy compliance. Approvals and rejections are delivered instantly via WebSocket notifications, with full audit trails stored for reporting, analysis, and improved store management.
        - Key features:
        • Realtime approval request: Cashier selects order/items → clicks "Request Approval" → instant notification sent to configured manager(s) via backend dashboard
        • Manager actions: Approve (allows cashier to proceed with refund) or Reject (with mandatory reason/comment) — both actions trigger immediate popup/notification in the POS dialog
        • Granular configuration: Enable/disable per POS configuration; define approval roles/users via access rights (e.g., specific manager groups or individual users)
        • Clear cashier feedback: On approval — status updates and cashier can complete the return; On rejection — displays rejection reason (e.g., "Rejected: Exceeds policy") and blocks further action on that request
        • Audit logging: All requests, approvals, rejections, reasons, timestamps, cashier, approver are recorded in dedicated model/logs for easy tracking and reporting
        • Statistical insights: View number of return requests, approval/rejection rates, top approvers, frequent requesters — supports better oversight and policy refinement
        • Seamless POS integration: Fully embedded in the return workflow; no page refresh needed thanks to WebSocket technology
        • High security & compliance: Ideal for high-value items, promotional returns, or environments requiring strict refund control
    """,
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
            "nt_pos_order_return_approval/static/src/**/*",
        ],
        "web.assets_backend": [
            "nt_pos_order_return_approval/static/src/backend/**/*",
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
        "static/description/banner_module_approval.png",
    ],
    "installable": True,
    "application": False,
    "license": "OPL-1",
    "price": 15.0,
    "currency": "USD",
}
