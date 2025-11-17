from odoo import _, api, fields, models


class ProductCategory(models.Model):
    _inherit = "product.category"

    is_blocked_return_pos_promotion = fields.Boolean(string="Blocked category from promotion")

    def _load_pos_data_fields(self, config_id):
        list_fields =  super()._load_pos_data_fields(config_id)
        list_fields += ['is_blocked_return_pos_promotion']
        return list_fields