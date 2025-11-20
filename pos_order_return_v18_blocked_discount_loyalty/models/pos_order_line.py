from odoo import _, api, fields, models


class PosOrderLine(models.Model):
    _inherit = "pos.order.line"

    is_blocked_discount_loyalty = fields.Boolean(string="Không thể hoàn do chương trình khuyễn mãi", index=True)
    is_blocked_reward = fields.Boolean(string="Không hoàn sản phẩm tặng", index=True)
    is_blocked_reward_limit = fields.Boolean(string="Có hoàn sản phẩm tặng nhưng giới hạn", index=True)

    def _load_pos_data_fields(self, config_id):
        list_fields = super()._load_pos_data_fields(config_id=config_id)
        new_list_fields = [
            'is_blocked_discount_loyalty',
            'is_blocked_reward',
            'is_blocked_reward_limit'
        ]
        list_fields.extend(new_list_fields)
        return list_fields