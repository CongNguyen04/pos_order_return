from odoo import models, fields, api
from odoo.osv import expression
from odoo.exceptions import UserError, ValidationError
from odoo.http import request
import logging

_logger = logging.getLogger(__name__)


class PosNotification(models.Model):
    _name = "pos.notification"
    _description = "POS Return Notification"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date DESC"

    name = fields.Char(string="Title", required=True)
    message = fields.Text(string="Message", required=True)
    sender_user_id = fields.Many2one("res.users", string="From User", required=True)
    sender_employees_id = fields.Many2one("hr.employee", string="From Cashier")
    recipient_id = fields.Many2many("res.users", string="Recipients", required=True)
    pos_config_id = fields.Many2one("pos.config", string="POS")
    session_id = fields.Many2one("pos.session", string="POS Session")
    state = fields.Selection(
        [
            ("pending", "Pending Approval"),
            ("approved", "Approval"),
            ("rejected", "Rejected"),
        ],
        default="pending",
        string="Processing Status",
        tracking=True,
        index=True,
    )

    create_date = fields.Datetime(string="Date", readonly=True)
    order_id = fields.Many2one(
        "pos.order",
        string="POS Order",
    )
    order_line_ids = fields.One2many(
        "pos.order.line", "notification_id", string="Order Lines"
    )
    reject_reason = fields.Char(string="Rejection Reason", readonly=True, tracking=True)

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None):
        """Lọc thông báo theo POS mà user quản lý"""
        user = self.env.user
        pos_ids = user.pos_config_ids.ids
        if not user.has_group("base.group_system"):
            if pos_ids:
                domain = expression.AND(
                    [domain or [], [("pos_config_id", "in", pos_ids)]]
                )
            else:
                domain = expression.AND([domain or [], []])
        elif user.has_group("base.group_system"):
            domain = expression.AND([domain or []])

        return super()._search(domain, offset=offset, limit=limit, order=order)

    @api.model
    def read_group(
        self, domain, fields, groupby, offset=0, limit=None, orderby=False, lazy=True
    ):
        """Lọc read_group theo POS mà user quản lý"""
        user = self.env.user

        # if not user.has_group('base.group_system'):
        if user:
            pos_ids = user.pos_config_ids.ids

            if pos_ids:
                domain = expression.AND(
                    [domain or [], [("pos_config_id", "in", pos_ids)]]
                )

        return super().read_group(
            domain,
            fields,
            groupby,
            offset=offset,
            limit=limit,
            orderby=orderby,
            lazy=lazy,
        )

    def action_mark_as_read(self):
        return

    def action_send_reply(self):
        try:
            self.ensure_one()
            active_session = self.env["pos.session"].search(
                [("config_id", "=", self.pos_config_id.id), ("state", "=", "opened")],
                limit=1,
            )

            channel_pos = f"reply_pos_{self.pos_config_id.id}"
            if active_session and self:
                for notify in self:
                    notify.sender_user_id._bus_send(
                        channel_pos,
                        {
                            "title": "Notification",
                            "message": "The process has been completed successfully",
                            "pos_config_id": self.pos_config_id.id,
                            "refund_approved": True,
                        },
                    )
                if self.order_id:
                    self.order_id.write(
                        {
                            "refund_approved": True,
                            "user_approve": self.env.user
                        }
                    )
            else:
                _logger.warning(f"No active session for POS {self.pos_config_id.name}")
            self.write({"state": "approved"})
            self.pos_config_id.send_messages_to_discuss(self.sender_user_id.ids, self.id, self.order_id.id, 'reply')
        except Exception as e:
            raise UserError(f"Error send reply {e}")

    def action_send_reply_not(self, reason: str):
        try:
            self.ensure_one()
            active_session = self.env["pos.session"].search(
                [("config_id", "=", self.pos_config_id.id), ("state", "=", "opened")],
                limit=1,
            )

            channel_pos = f"reply_pos_{self.pos_config_id.id}"
            if active_session and self:
                for notify in self:
                    notify.sender_user_id._bus_send(
                        channel_pos,
                        {
                            "title": "Notification",
                            "message": "The process has been completed successfully",
                            "pos_config_id": self.pos_config_id.id,
                            "refund_cancel": True,
                            "reason": reason or "",
                        },
                    )
                if self.order_id:
                    self.order_id.write(
                        {
                            "refund_cancel": True,
                            "reject_reason": reason,
                            "user_reject": self.env.user,
                        }
                    )
            else:
                _logger.warning(f"No active session for POS {self.pos_config_id.name}")
            self.write({"state": "rejected", "reject_reason": reason})
        except Exception as e:
            raise UserError(f"Error send reply {e}")

    def action_send_reply_not_v2(self):
        return {
            "name": "Settle Debt Payment",
            "type": "ir.actions.act_window",
            "res_model": "refund.reply.wizard",
            "view_mode": "form",
            "target": "new",
            "context": {
                "default_notification_id": self.id,
            },
        }
