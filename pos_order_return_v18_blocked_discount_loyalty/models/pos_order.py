from odoo import _, api, fields, models
import logging

_logger = logging.getLogger(__name__)


class PosOrder(models.Model):
    _inherit = "pos.order"

    is_blocked_discount_loyalty = fields.Boolean(
        string="Không thể hoàn do chương trình khuyễn mãi", index=True
    )

    def write(self, vals):
        super().write(vals)
        state = vals.get("state", None)
        if state:
            for order in self:
                lines = order.lines
                line_rewards = lines.filtered(lambda l: l.is_reward_line)
                line_orders = lines.filtered(lambda l: l.is_reward_line != True)
                if len(line_rewards) > 0:
                    product_ids = []
                    for reward in line_rewards:
                        program_id = reward.reward_id.program_id
                        is_blocked_product = program_id.is_blocked_product_return_in_pos
                        is_blocked_order = program_id.is_blocked_order_return_in_pos
                        if is_blocked_product:
                            product_ids.extend(reward.discount_product_ids.ids)
                        elif is_blocked_order:
                            if not self.is_blocked_discount_loyalty:
                                order.write({"is_blocked_discount_loyalty": True})
                    if len(product_ids) > 0:
                        order_line_ids = line_orders.filtered(lambda l: l.discount_product_id.id in product_ids)
                        if len(order_line_ids) > 0:
                            order_line_ids.write({"is_blocked_discount_loyalty": True})
