from odoo import _, api, fields, models
import logging
from ast import literal_eval

_logger = logging.getLogger(__name__)

class ResConfigSetting(models.TransientModel):
    _inherit = 'res.config.settings'

    blocked_category_return_order_pos = fields.Many2many(
        'product.category',
        related='company_id.blocked_category_return_order_pos',
        readonly=False,
        string='Blocked product category return order in POS',
        help='Blocked product category return order in POS',
        index=True
    )

    def set_values(self):
        """Save many2many values vào ir.config_parameter"""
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
            all_categories = self.env['product.category'].search([('is_blocked_return_pos', '=', True)])
            all_categories.write({'is_blocked_return_pos': False})
            _logger.info(f"Reset {len(all_categories)} categories to ALLOW return")
            
            # Set blocked categories
            if self.blocked_category_return_order_pos:
                self.blocked_category_return_order_pos.write({'is_blocked_return_pos':True})
                _logger.info(f"Blocked {len(self.blocked_category_return_order_pos)} categories {self.blocked_category_return_order_pos}")
                
        except Exception as e:
            _logger.error(f"Error updating product status: {e}")

