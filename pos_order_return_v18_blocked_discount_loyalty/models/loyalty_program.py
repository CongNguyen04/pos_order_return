from odoo import _, api, fields, models


class LoyaltyProgram(models.Model):
    _inherit = "loyalty.program"

    is_blocked_return_in_pos = fields.Boolean(
        string="Blocked loyalty and discount return in POS",
        help="Blocked loyalty and discount return in POS",
        index=True,
    )
    is_blocked_product_return_in_pos = fields.Boolean(
        string="Chặn sản phẩm",
        default=False,
        index=True,
        help="Chặn sản phẩm không hoàn trên POS",
    )
    is_blocked_order_return_in_pos = fields.Boolean(
        string="Chặn đơn hàng",
        default=False,
        index=True,
        help="Chặn đơn hàng không hoàn trên POS",
    )
    is_blocked_product_reward = fields.Boolean(
        string="Chặn sản phẩm tặng",
        default=False,
        index=True,
        help="Chặn sản phẩm tặng không hoàn trên POS",
    )
    is_blocked_product_reward_limit = fields.Boolean(
        string="Chặn sản phẩm tặng có giới hạn",
        default=False,
        index=True,
        help="Chặn sản phẩm tặng có giới hạn không hoàn trên POS",
    )

    @api.model
    def _load_pos_data_fields(self, config_id):
        list_field = super()._load_pos_data_fields(config_id=config_id)
        new_list_fields = [
            "is_blocked_return_in_pos",
            "is_blocked_product_return_in_pos",
            "is_blocked_order_return_in_pos",
        ]
        list_field.extend(new_list_fields)
        return list_field

    @api.onchange("is_blocked_product_return_in_pos")
    def onchange_is_blocked_product_return_in_pos(self):
        if self.is_blocked_product_return_in_pos:
            self.is_blocked_order_return_in_pos = False
            self.is_blocked_product_reward = False
            self.is_blocked_product_reward_limit = False

    @api.onchange("is_blocked_order_return_in_pos")
    def onchange_is_blocked_order_return_in_pos(self):
        if self.is_blocked_order_return_in_pos:
            self.is_blocked_product_return_in_pos = False
            self.is_blocked_product_reward = False
            self.is_blocked_product_reward_limit = False

    @api.onchange('is_blocked_product_reward')
    def onchange_is_blocked_product_reward(self):
        if self.is_blocked_product_reward:
            self.is_blocked_order_return_in_pos = False
            self.is_blocked_product_return_in_pos = False
            self.is_blocked_product_reward_limit = False

    @api.onchange('is_blocked_product_reward_limit')
    def onchange_is_blocked_product_reward_limit(self):
        if self.is_blocked_product_reward_limit:
            self.is_blocked_order_return_in_pos = False
            self.is_blocked_product_return_in_pos = False
            self.is_blocked_product_reward = False
  