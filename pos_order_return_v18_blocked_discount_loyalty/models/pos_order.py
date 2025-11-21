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
                if line_rewards:
                    product_ids = []
                    line_reward_blocked_order =  line_rewards.filtered(lambda l: l.reward_id.program_id.is_blocked_order_return_in_pos)
                    line_reward_blocked_product =  line_rewards.filtered(
                        lambda l: l.reward_id.program_id.is_blocked_product_return_in_pos or
                        l.reward_id.program_id.is_blocked_product_reward or 
                        l.reward_id.program_id.is_blocked_product_reward_limit
                    )
                    if line_reward_blocked_order:
                        order.write({"is_blocked_discount_loyalty": True})
                    elif line_reward_blocked_product: 
                        product_ids_blocked = []
                        product_ids_blocked_reward = []
                        product_ids_blocked_reward_limit = []
                        for reward in line_reward_blocked_product:
                            program_id = reward.reward_id.program_id
                            if program_id.program_type == 'buy_x_get_y':
                                trigger_ids = program_id.trigger_product_ids.ids
                                reward_ids = reward.reward_id.reward_product_ids.ids
                                if program_id.is_blocked_product_return_in_pos:
                                    if trigger_ids: 
                                        product_ids_blocked.extend(trigger_ids)
                                    if reward_ids:
                                        product_ids_blocked.extend(reward_ids)
                                elif program_id.is_blocked_product_reward:
                                    if reward_ids:
                                        product_ids_blocked_reward.extend(reward_ids)
                                elif program_id.is_blocked_product_reward_limit:
                                    if reward_ids:
                                        product_ids_blocked_reward_limit.extend(reward_ids)    
                            else: 
                                discount_product_ids_promotion = reward.discount_product_ids.ids
                                if discount_product_ids_promotion:
                                    product_ids_blocked.extend(discount_product_ids_promotion)

                        if product_ids_blocked:
                            product_ids.extend(product_ids_blocked)
                            
                    if product_ids or product_ids_blocked_reward or product_ids_blocked_reward_limit:
                        order_line_ids = line_orders.filtered(lambda l: l.product_id.id in product_ids)
                        order_line_ids_reward = line_orders.filtered(lambda l: l.product_id.id in product_ids_blocked_reward)
                        order_line_ids_reward_limit = line_orders.filtered(lambda l: l.product_id.id in product_ids_blocked_reward_limit)
                        if order_line_ids:
                            order_line_ids.write({"is_blocked_discount_loyalty": True})
                        if order_line_ids_reward:
                            order_line_ids_reward.write({"is_blocked_reward": True})
                        if order_line_ids_reward_limit:
                            order_line_ids_reward_limit.write({"is_blocked_reward_limit": True})