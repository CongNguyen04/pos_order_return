from odoo import _, api, fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    is_enabled_exchange = fields.Boolean(
        string="Enable product exchange feature in POS",
        default=True,
        index=True,
    )