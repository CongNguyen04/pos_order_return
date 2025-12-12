# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    blocked_product_return_order_in_pos = fields.Many2many(
        "product.product",
        "company_blocked_product_pos_rel",
        "company_id",
        "product_id",
        string="Blocked Product for POS Return",
    )
