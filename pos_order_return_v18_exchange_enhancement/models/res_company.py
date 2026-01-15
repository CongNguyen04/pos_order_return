from odoo import _, api, fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    is_enabled_exchange = fields.Boolean(
        string="Bật tắt tính năng đổi hàng trên POS",
        default=True,
        index=True,
    )