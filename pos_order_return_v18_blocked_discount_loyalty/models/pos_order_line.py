from odoo import _, api, fields, models


class PosOrderLine(models.Model):
    _inherit = "pos.order.line"

    is_blocked_discount_loyalty = fields.Boolean(string="Không thể hoàn do chương trình khuyễn mãi", index=True)
