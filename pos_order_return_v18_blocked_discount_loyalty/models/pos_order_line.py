from odoo import _, api, fields, models


class PosOrderLine(models.Model):
    _inherit = "pos.order.line"

    is_blocked_discount_loyalty = fields.Boolean(string="Returns blocked for loyalty discounts", index=True)
    is_blocked_reward = fields.Boolean(string="Free reward products cannot be returned", index=True)
    is_blocked_reward_limit = fields.Boolean(string="Reward products can be returned with limits", index=True)

    def _load_pos_data_fields(self, config_id):
        list_fields = super()._load_pos_data_fields(config_id=config_id)
        new_list_fields = [
            'is_blocked_discount_loyalty',
            'is_blocked_reward',
            'is_blocked_reward_limit'
        ]
        list_fields.extend(new_list_fields)
        return list_fields