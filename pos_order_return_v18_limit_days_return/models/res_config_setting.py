from odoo import _, api, fields, models


class ResConfigSetting(models.TransientModel):
    _inherit = "res.config.settings"

    limit_day_return = fields.Char(
        string="Maximum Return Period (Days)",
        config_parameter="pos_order_return_v18_limit_days_return.limit_day_return_order_pos",
    )
