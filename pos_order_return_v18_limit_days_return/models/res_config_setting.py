from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

class ResConfigSetting(models.TransientModel):
    _inherit = "res.config.settings"

    limit_day_return = fields.Char(
        string="Maximum Return Period (Days)",
        config_parameter="pos_order_return_v18_limit_days_return.limit_day_return_order_pos",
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