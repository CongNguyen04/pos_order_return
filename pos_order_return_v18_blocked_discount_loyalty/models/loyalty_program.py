from odoo import _, api, fields, models

class LoyaltyProgram(models.Model):
    _inherit = "loyalty.program"

    is_blocked_return_in_pos = fields.Boolean(
        string="Blocked loyalty and discount return in POS",
        help="Blocked loyalty and discount return in POS",
        index=True,
    )

    @api.model
    def _load_pos_data_fields(self, config_id):
        list_field = super()._load_pos_data_fields(config_id=config_id)
        list_field += ['is_blocked_return_in_pos']
        return list_field
