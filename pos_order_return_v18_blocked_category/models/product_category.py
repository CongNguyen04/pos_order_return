from odoo import _, api, fields, models


class ProductCategory(models.Model):
    _inherit = "product.category"

    is_blocked_return_pos = fields.Boolean(
        string="Non-Returnable Product Categories",
        help="Non-Returnable Product Categories",
        index=True,
    )

    @api.model
    def _load_pos_data_fields(self, config_id):
        fields_list = super()._load_pos_data_fields(config_id=config_id)
        fields_list += ['is_blocked_return_pos']
        return fields_list

