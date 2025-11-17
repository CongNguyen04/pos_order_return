from odoo import _, api, fields, models

class ResCompany(models.Model):
    _inherit = "res.company"

    blocked_discount_loyalty_return_order_pos = fields.Many2many(
        "loyalty.program",
        "company_blocked_discount_loyalty_pos_rel",
        "company_id",
        "program_id",
        string="Blocked discount loyalty for POS Return",
    )
