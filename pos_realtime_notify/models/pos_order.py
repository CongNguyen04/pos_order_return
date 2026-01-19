from odoo import api, fields, models
from odoo.osv import expression


class PosOrder(models.Model):
    _inherit = "pos.order"

    refund_approved = fields.Boolean(
        string="Refund Approved",
        help="The refund request has been approved.",
        default=False,
    )
    refund_cancel = fields.Boolean(
        string="Refund Cancel",
        help="The refund request has been canceled.",
        default=False,
    )
    refund_send = fields.Boolean(
        string="Refund Sent",
        help="The refund request has been sent.",
        default=False,
    )
    reject_reason = fields.Char(string="Rejection Reason", readonly=True, tracking=True)
    user_approve = fields.Many2one("res.users", string="Approved By User",index=True)
    user_reject = fields.Many2one("res.users", string="Rejected By User",index=True)

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None):
        if not self.env.user.has_group('base.group_system') and self.env.user.pos_config_ids:
            domain = expression.AND([domain or [], [('session_id.config_id', 'in', self.env.user.pos_config_ids.ids)]])
        return super()._search(domain, offset, limit, order)

    @api.model
    def read_group(self, domain, fields, groupby, offset=0, limit=None, orderby=False, lazy=True):
        if not self.env.user.has_group('base.group_system') and self.env.user.pos_config_ids:
            domain = expression.AND([domain or [], [('session_id.config_id', 'in', self.env.user.pos_config_ids.ids)]])
        return super().read_group(domain, fields, groupby, offset=offset, limit=limit, orderby=orderby, lazy=lazy)
