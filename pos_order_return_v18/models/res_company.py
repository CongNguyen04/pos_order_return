from odoo import _, api, fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    is_enabled_refund = fields.Boolean(
        string="Enable POS Refunds", default=True, index=True
    )
