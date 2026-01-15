from odoo import _, api, fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    is_enabled_refund = fields.Boolean(
        string="Enable refund in POS", index=True, default=True
    )
