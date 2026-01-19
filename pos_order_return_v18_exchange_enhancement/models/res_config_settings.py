from odoo import _, api, fields, models
import logging

_logger = logging.getLogger(__name__)

class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    is_enabled_exchange = fields.Boolean(
        related="company_id.is_enabled_exchange",
        readonly=False,
        string="Enable product exchange feature in POS",
        default=True,
        index=True,
    )

    def set_values(self):
        res = super().set_values()
        self.update_enabled_exchange_pos()
        return res

    def update_enabled_exchange_pos(self):
        try:
            _logger.info(f"update pos refund")
            if self.is_enabled_exchange:
                pos_config = self.search_pos_enabled_exchange(False)
                if pos_config:
                    pos_config.write({"enable_exchange_pos": True})
            else:
                pos_config = self.search_pos_enabled_exchange(True)
                if pos_config:
                    pos_config.write({"enable_exchange_pos": False})
        except Exception as e:
            _logger.error(f"Error update pos enabled exchange {e}")

    def search_pos_enabled_exchange(self, state):
        try:
            _logger.info("Search pos enabled exchange")
            pos_config = self.env["pos.config"].search(
                [
                    ("enable_exchange_pos", "=", state),
                    ("company_id", "=", self.company_id.id),
                ]
            )
            return pos_config
        except Exception as e:
            _logger.error(f"Error search pos enabled exchange")
