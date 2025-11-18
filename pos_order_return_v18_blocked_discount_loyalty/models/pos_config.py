from odoo import _, api, fields, models


class PosConfig(models.Model):
    _inherit = 'pos.config'

    blocked_product_ids = fields.Many2many(
        'product.product',
        string='Blocked product loyalty program for return',
        index=True
    )
    blocked_category_ids = fields.Many2many(
        'product.category',
        string='Blocked category loyalty program for return',
        index=True
    )
