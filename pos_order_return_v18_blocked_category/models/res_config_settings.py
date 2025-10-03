from odoo import _, api, fields, models
import logging
from ast import literal_eval

_logger = logging.getLogger(__name__)

class ResConfigSetting(models.TransientModel):
    _inherit = 'res.config.settings'

    blocked_category_return_order_pos = fields.Many2many(
        'product.category',
        string='Blocked product category return order in POS',
        help='Blocked product category return order in POS',
        index=True
    )

    def set_values(self):
        """Save many2many values vào ir.config_parameter"""

        # 1. Gọi parent method trước để xử lý các fields thông thường
        # (như limit_day_return_order_pos có config_parameter)
        res = super(ResConfigSetting, self).set_values()
        
        # 3. Lưu blocked categories vào config parameter
        self.env['ir.config_parameter'].sudo().set_param(
            'pos_order_return_v18_blocked_category.blocked_category_return_order_pos',
            self.blocked_category_return_order_pos.ids
        )
        _logger.info(f"SAVED blocked categories: {self.blocked_category_return_order_pos.ids}")
        
        # 4. Cập nhật trường is_blocked_return_pos của category
        # (Logic nghiệp vụ: đánh dấu category bị block)
        self._update_product_blocked_status()
        
        return res

    @api.model
    def get_values(self):
        """Load many2many values từ ir.config_parameter"""

        # 1. Gọi parent method để load các fields thông thường
        res = super(ResConfigSetting, self).get_values()

        # 2. Tạo helper để access config parameters
        with_user = self.env['ir.config_parameter'].sudo()
        
        # 5. Load blocked categories tương tự
        blocked_categories = with_user.get_param('pos_order_return_v18_blocked_category.blocked_category_return_order_pos') 
        res.update(
            blocked_category_return_order_pos=[(6, 0, literal_eval(blocked_categories))] if blocked_categories else False,
        )
        _logger.info(f"LOADED blocked categories: {blocked_categories}")
        
        return res

    def _update_product_blocked_status(self):
        """
            Method xử lý logic nghiệp vụ: 
            Cập nhật trường is_blocked_return_pos của category dựa trên settings
        """
        try:
            # BƯỚC 1: Reset tất cả products về trạng thái cho phép return (False)

            # Reset categories  
            all_categories = self.env['product.category'].search([('is_blocked_return_pos', '=', True)])
            all_categories.write({'is_blocked_return_pos': False})
            _logger.info(f"Reset {len(all_categories)} categories to ALLOW return")
            
            # Set blocked categories
            if self.blocked_category_return_order_pos:
                self.blocked_category_return_order_pos.write({'is_blocked_return_pos':True})
                _logger.info(f"Blocked {len(self.blocked_category_return_order_pos)} categories {self.blocked_category_return_order_pos}")
                
        except Exception as e:
            _logger.error(f"Error updating product status: {e}")

