from odoo import _, api, fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    require_refund_approval = fields.Boolean(
        string="Require Refund Approval",
        help="If enabled, this POS requires approval from another user to create a refund order.",
    )
