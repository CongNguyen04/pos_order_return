# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class ResCompany(models.Model):
    _inherit = "res.company"

    blocked_category_return_order_pos = fields.Many2many(
        "product.category",
        "company_blocked_category_pos_rel",
        "company_id",
        "category_id",
        string="Non-Returnable Product Categories",
    )
