from odoo import _, api, fields, models
import logging
from ast import literal_eval

_logger = logging.getLogger(__name__)

class ResConfigSetting(models.TransientModel):
    _inherit = "res.config.settings"

    blocked_product_return_order_in_pos = fields.Many2many(
        "product.product",
        related="company_id.blocked_product_return_order_in_pos",
        readonly=False,
        index=True,
        string="Blocked product return order in POS",
    )

    def set_values(self):
        res = super(ResConfigSetting, self).set_values()
        self._update_product_blocked_status()
        return res

    def _update_product_blocked_status(self):
        """
        Method xử lý logic nghiệp vụ:
        Cập nhật trường is_blocked_return_pos của products dựa trên settings
        """
        try:
            # Tìm tất cả products hiện đang bị block
            all_products = self.env["product.product"].search(
                [("is_blocked_return_pos", "=", True)]
            )
            all_products.write({"is_blocked_return_pos": False})
            _logger.info(f"Reset {len(all_products)} products")

            _logger.info(
                f"ID Products Blocked {self.blocked_product_return_order_in_pos.ids} "
            )
            # Set blocked products thành True
            if self.blocked_product_return_order_in_pos:
                self.blocked_product_return_order_in_pos.write(
                    {"is_blocked_return_pos": True}
                )
                _logger.info(
                    f"Blocked {len(self.blocked_product_return_order_in_pos)} products"
                )

        except Exception as e:
            _logger.error(f"Error updating product status: {e}")
