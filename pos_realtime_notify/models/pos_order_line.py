from odoo import _, api, fields, models


class PosOrderLine(models.Model):
    _inherit = "pos.order.line"

    notification_id = fields.Many2one(
        "pos.notification", string="Thông báo", ondelete="set null", index=True
    )
