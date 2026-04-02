from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
import logging

_logger = logging.getLogger(__name__)


class ResConfigSetting(models.TransientModel):
    _inherit = "res.config.settings"

    is_enabled_refund = fields.Boolean(
        related="company_id.is_enabled_refund",
        readonly=False,
        string="Enable POS Refunds",
        index=True,
    )
    limit_day_return = fields.Char(
        string="Maximum Return Period (Days)",
        config_parameter="cns_pos_order_return_limit_days_return.limit_day_return_order_pos",
    )
    hide_list_order_pos_id = fields.Boolean(
        string="Hide list order in pos",
        related="company_id.hide_list_order_pos",
        readonly=False,
    )
    is_enabled_exchange = fields.Boolean(
        related="company_id.is_enabled_exchange",
        readonly=False,
        string="Enable product exchange feature in POS",
        index=True,
    )
    exchange_allow_equal_or_higher = fields.Boolean(
        related="company_id.exchange_allow_equal_or_higher",
        readonly=False,
        string="Allow Exchange with Equal or Higher Price",
        index=True,
    )
    blocked_product_return_order_in_pos = fields.Many2many(
        "product.product",
        related="company_id.blocked_product_return_order_in_pos",
        readonly=False,
        index=True,
        string="Non-Returnable Products",
    )
    blocked_category_return_order_pos = fields.Many2many(
        "product.category",
        related="company_id.blocked_category_return_order_pos",
        readonly=False,
        string="Non-Returnable Product CategoriesS",
        help="Non-Returnable Product Categories",
        index=True,
    )
    require_refund_approval = fields.Boolean(
        related="company_id.require_refund_approval",
        readonly=False,
        string="Require Refund Approval",
        help="If enabled, refund orders require approval from another user",
        index=True,
    )

    @api.constrains("limit_day_return")
    def _check_limit_day_return(self):
        for rec in self:
            if not rec.limit_day_return:
                continue

            try:
                value = int(rec.limit_day_return)
            except ValueError:
                raise ValidationError(_("Number of days must be an integer."))

            if value <= 0:
                raise ValidationError(_("Number of days must be greater than 0."))

    def set_values(self):
        res = super().set_values()
        self.update_enabled_refund_pos()
        self._update_product_blocked_status()
        self._update_category_blocked_status()
        self.update_enabled_approval_pos()
        return res

    def update_enabled_approval_pos(self):
        try:
            _logger.info(f"update pos debt")
            if self.require_refund_approval:
                pos_config = self.search_pos_approval(False)
                if pos_config:
                    pos_config.write({"require_refund_approval": True})
            else:
                pos_config = self.search_pos_approval(True)
                if pos_config:
                    pos_config.write({"require_refund_approval": False})
        except Exception as e:
            _logger.error(f"Error update pos debt {e}")

    def search_pos_approval(self, state):
        try:
            _logger.info("Search pos debt")
            pos_config = self.env["pos.config"].search(
                [
                    ("require_refund_approval", "=", state),
                    ("company_id", "=", self.company_id.id),
                ]
            )
            return pos_config
        except Exception as e:
            _logger.error(f"Error search pos debt")

    def update_enabled_refund_pos(self):
        try:
            _logger.info(f"update pos refund")
            if self.is_enabled_refund:
                pos_config = self.search_pos_enabled_refund(False)
                if pos_config:
                    pos_config.write({"is_enabled_refund": True})
            else:
                pos_config = self.search_pos_enabled_refund(True)
                if pos_config:
                    pos_config.write({"is_enabled_refund": False})
        except Exception as e:
            _logger.error(f"Error update pos debt {e}")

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

    def _update_category_blocked_status(self):
        """
        Method xử lý logic nghiệp vụ:
        Cập nhật trường is_blocked_return_pos của category dựa trên settings
        """
        try:
            # Reset categories
            all_categories = self.env["product.category"].search(
                [("is_blocked_return_pos", "=", True)]
            )
            all_categories.write({"is_blocked_return_pos": False})
            _logger.info(f"Reset {len(all_categories)} categories to ALLOW return")

            # Set blocked categories
            if self.blocked_category_return_order_pos:
                self.blocked_category_return_order_pos.write(
                    {"is_blocked_return_pos": True}
                )
                _logger.info(
                    f"Blocked {len(self.blocked_category_return_order_pos)} categories {self.blocked_category_return_order_pos}"
                )

        except Exception as e:
            _logger.error(f"Error updating product status: {e}")

    def search_pos_enabled_refund(self, state):
        try:
            _logger.info("Search pos debt")
            pos_config = self.env["pos.config"].search(
                [
                    ("is_enabled_refund", "=", state),
                    ("company_id", "=", self.company_id.id),
                ]
            )
            return pos_config
        except Exception as e:
            _logger.error(f"Error search pos debt")
