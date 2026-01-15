from odoo import _, api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    is_enabled_exchange = fields.Boolean(
        related="company_id.is_enabled_exchange",
        readonly=False,
        string="Bật tắt tính năng đổi hàng trên POS",
        default=True,
        index=True,
    )
