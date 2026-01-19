from odoo import _, api, fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    is_enabled_refund = fields.Boolean(
        string=_("Enable POS Refunds"), index=True, default=True
    )
