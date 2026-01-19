# -*- coding: utf-8 -*-
from odoo import _, api, fields, models


class PosConfig(models.Model):
    _inherit = "pos.config"

    enable_exchange_pos = fields.Boolean(
        string="Enable product exchange feature in POS", default=True, index=True
    )
    exchange_allow_equal_or_higher = fields.Boolean(
        string="Allow Exchange with Equal or Higher Price", index=True, default=True
    )
