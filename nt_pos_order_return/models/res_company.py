from odoo import _, api, fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    is_enabled_refund = fields.Boolean(
        string="Enable POS Refunds", default=True, index=True
    )
    hide_list_order_pos = fields.Boolean(string='Hide list order in pos', default=False)

    @api.model
    def _load_pos_data_fields(self, config_id):
        list_fields = super()._load_pos_data_fields(config_id)
        list_fields += ['hide_list_order_pos']
        return list_fields
