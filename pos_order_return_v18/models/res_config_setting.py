from odoo import _, api, fields, models
import logging

_logger = logging.getLogger(__name__)


class ResConfigSetting(models.TransientModel):
    _inherit = "res.config.settings"

    is_enabled_refund = fields.Boolean(
        related="company_id.is_enabled_refund",
        readonly=False,
        string="Enabled refund in POS",
        index=True,
    )

    def set_values(self):
        res = super().set_values()
        self.update_enabled_refund_pos()
        return res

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
