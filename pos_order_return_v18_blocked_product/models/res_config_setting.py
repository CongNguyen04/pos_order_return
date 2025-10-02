from odoo import _, api, fields, models
import logging
from ast import literal_eval

_logger = logging.getLogger(__name__)

class ResConfigSetting(models.TransientModel):
    _inherit = "res.config.settings"

    blocked_product_return_order_in_pos = fields.Many2many(
        'product.product',
        string="Blocked product return order in POS",
        help="Blocked product return order in POS",
        index=True
    )

    def set_values(self):
        """Save many2many values vào ir.config_parameter"""

        # 1. Gọi parent method trước để xử lý các fields thông thường
        # (như limit_day_return_order_pos có config_parameter)
        res = super(ResConfigSetting, self).set_values()
        
        # 2. Lưu blocked products vào config parameter
        # self.blocked_product_return_order_in_pos.ids = [1, 2, 3] (list các ID)
        self.env['ir.config_parameter'].sudo().set_param(
            'pos_order_return_v18_blocked_product.blocked_product_return_order_in_pos', # Key để lưu
            self.blocked_product_return_order_in_pos.ids # Value: [1, 2]
        )
        _logger.info(f"SAVED blocked products: {self.blocked_product_return_order_in_pos.ids}")

        # 4. Cập nhật trường is_blocked_return_pos của products
        self._update_product_blocked_status()
        
        return res

    @api.model
    def get_values(self):
        """Load many2many values từ ir.config_parameter"""

        # 1. Gọi parent method để load các fields thông thường
        res = super(ResConfigSetting, self).get_values()

        # 2. Tạo helper để access config parameters
        with_user = self.env['ir.config_parameter'].sudo()
        
        # Load blocked products
        # 3. Load blocked products từ database
        # Format trong DB: "[1, 2, 3]" (string)
        blocked_products = with_user.get_param('pos_order_return_v18_blocked_product.blocked_product_return_order_in_pos')

        # 4. Convert string thành Many2many format cho Odoo
        # Many2many format: [(6, 0, [1, 2, 3])]
        # - 6: Replace operation (xóa hết rồi set lại)
        # - 0: Unused 
        # - [1, 2, 3]: List các IDs
        res.update(
            blocked_product_return_order_in_pos=[(6, 0, literal_eval(blocked_products))] if blocked_products else False,
        )
        _logger.info(f"LOADED blocked products: {blocked_products}")
        
        return res


    def _update_product_blocked_status(self):
        """
            Method xử lý logic nghiệp vụ: 
            Cập nhật trường is_blocked_return_pos của products dựa trên settings
        """
        try:
            # BƯỚC 1: Reset tất cả products về trạng thái cho phép return (False)
            # Tìm tất cả products hiện đang bị block
            all_products = self.env['product.product'].search([('is_blocked_return_pos', '=', True)])
            all_products.write({'is_blocked_return_pos': False})
            _logger.info(f"Reset {len(all_products)} products")
            
            # Set blocked products thành True
            if self.blocked_product_return_order_in_pos:
                self.blocked_product_return_order_in_pos.write({'is_blocked_return_pos': True})
                _logger.info(f"Blocked {len(self.blocked_product_return_order_in_pos)} products")
                
        except Exception as e:
            _logger.error(f"Error updating product status: {e}")




