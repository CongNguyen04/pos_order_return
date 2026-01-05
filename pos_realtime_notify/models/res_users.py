from odoo import api, fields, models


class ResUsers(models.Model):
    _inherit = "res.users"

    pos_config_ids = fields.Many2many('pos.config', 'pos_config_users_rel', string="Điểm bán hàng")
