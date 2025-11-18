from odoo import _, api, fields, models
import logging

_logger = logging.getLogger(__name__)

class ResConfigSetting(models.TransientModel):
    _inherit = 'res.config.settings'

    blocked_discount_loyalty_return_order_pos = fields.Many2many(
        "loyalty.program",
        related='company_id.blocked_discount_loyalty_return_order_pos',
        readonly=False,
        string="Blocked discount loyalty for POS Return",
        help="Blocked discount loyalty for POS Return",
        index=True
    )

    def set_values(self):
        res = super(ResConfigSetting, self).set_values()
        self._update_category_blocked_status()
        return res

    def _update_category_blocked_status(self):
        """
            Method xử lý logic nghiệp vụ: 
            Cập nhật trường is_blocked_return_pos của category dựa trên settings
        """
        try:
            # Reset categories  
            all_categories_blocked_promotion = self.env['product.category'].search([('is_blocked_return_pos_promotion', '=', True)])
            all_products_blocked_promotion = self.env['product.product'].search([('is_blocked_return_pos_promotion','=',True)])
            if len(all_categories_blocked_promotion) > 0:
                all_categories_blocked_promotion.write({'is_blocked_return_pos_promotion': False})
            if len(all_products_blocked_promotion) > 0:
                all_products_blocked_promotion.write({'is_blocked_return_pos_promotion': False})
            
            _logger.info(f"Reset {len(all_categories_blocked_promotion)} categories to ALLOW return")
            _logger.info(f"Reset {len(all_products_blocked_promotion)} product to ALLOW return")

            product_ids_blocked = []
            category_ids_blocked = []
            pos_config_ids = []
            for program in self.blocked_discount_loyalty_return_order_pos:
                _logger.info(f'program = ${program}')
                program_type = program.program_type
                pos_config_active = program.pos_config_ids.filtered(lambda r: r.active)
                if len(pos_config_active) > 0:
                    pos_config_ids.extend(pos_config_active.ids)
                if program_type == 'promotion':
                    product_ids_promotion = []
                    category_ids_promotion = []
                    discount_product_ids_active = program.reward_ids.discount_product_ids.filtered(lambda r:r.active)
                    discount_product_category_id = program.reward_ids.discount_product_category_id.ids
                    if len(discount_product_ids_active) > 0:
                        product_ids_promotion.extend(discount_product_ids_active.ids)
                    if len(discount_product_category_id) > 0:
                        category_ids_promotion.extend(discount_product_category_id)
                    product_ids_blocked.extend(product_ids_promotion)
                    category_ids_blocked.extend(category_ids_promotion)
                elif program_type == 'buy_x_get_y':
                    product_ids_xy = []
                    if len(program.reward_ids.ids) > 0:
                        reward_active = program.reward_ids.filtered(lambda r:r.active)
                        reward_product_ids = reward_active.reward_product_ids.ids
                        trigger_product_ids = reward_active.program_id.trigger_product_ids.ids
                        product_ids_xy.extend(reward_product_ids)
                        product_ids_xy.extend(trigger_product_ids)
                    product_ids_blocked.extend(product_ids_xy)
            result_product_ids_blocked = list(dict.fromkeys(product_ids_blocked))
            result_category_ids_blocked = list(dict.fromkeys(category_ids_blocked))
            pos_config_ids = list(dict.fromkeys(pos_config_ids))

            # Set blocked categories and product
            if len(pos_config_ids) > 0:
                pos_config = self.env['pos.config'].sudo().browse(pos_config_ids)
                if len(result_category_ids_blocked) > 0 or len(result_product_ids_blocked):
                    pos_config.write({
                        'blocked_product_ids':[(6, 0, result_product_ids_blocked)],
                        'blocked_category_ids':[(6, 0, result_category_ids_blocked)]
                    })
            else:
                if len(result_product_ids_blocked) > 0:
                    product_category_ids = self.env['product.category'].sudo().browse(result_category_ids_blocked)
                    product_category_ids.write({'is_blocked_return_pos_promotion':True})
                    _logger.info(f"Blocked {len(result_category_ids_blocked)} categories {result_category_ids_blocked}")
                if len(result_product_ids_blocked) > 0:
                    product_product_ids = self.env['product.product'].sudo().browse(result_product_ids_blocked)
                    product_product_ids.write({'is_blocked_return_pos_promotion':True})
                    _logger.info(f"Blocked {len(result_product_ids_blocked)} product {result_product_ids_blocked}")
        except Exception as e:
            _logger.error(f"Error updating product status: {e}")
