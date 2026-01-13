from odoo import _, api, fields, models
import logging

_logger = logging.getLogger(__name__)


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    require_refund_approval = fields.Boolean(
        related="company_id.require_refund_approval",
        readonly=False,
        string="Require Refund Approval",
        help="If enabled, this POS requires approval from another user to create a refund order.",
        index=True,
    )

    def set_values(self):
        res = super().set_values()
        self.update_enabled_debt_pos()
        return res

    def update_enabled_debt_pos(self):
        try:
            _logger.info(f"update pos debt")
            if self.require_refund_approval:
                pos_config = self.search_pos_debt_backend(False)
                if pos_config:
                    pos_config.write({"require_refund_approval": True})
            else:
                pos_config = self.search_pos_debt_backend(True)
                if pos_config:
                    pos_config.write({"require_refund_approval": False})
        except Exception as e:
            _logger.error(f"Error update pos debt {e}")

    def search_pos_debt_backend(self, state):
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
