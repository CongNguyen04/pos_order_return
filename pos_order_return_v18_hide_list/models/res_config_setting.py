from odoo import _, api, fields, models


class ResConfigSetting(models.TransientModel):
    _inherit = 'res.config.settings'

    hide_list_order_pos_id = fields.Boolean(
        string='Hide list order in pos',
        related='company_id.hide_list_order_pos',
        readonly=False
    )
