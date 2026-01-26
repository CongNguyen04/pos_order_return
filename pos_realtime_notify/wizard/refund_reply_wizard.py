from odoo import models, fields, api
import logging
from odoo.exceptions import UserError, ValidationError

_logger = logging.getLogger(__name__)


class RefundReplyWizard(models.TransientModel):
    _name = "refund.reply.wizard"
    _description = "Refund Reply Wizard"

    note = fields.Text(string="Approval Note / Reason", required=True)
    notification_id = fields.Many2one(
        "pos.notification",
        string="Notification",
        required=False,
        ondelete="set null",
    )

    @api.model
    def default_get(self, fields_list):
        """Lấy notification_id từ context"""
        res = super().default_get(fields_list)
        if self.env.context.get("default_notification_id"):
            res["notification_id"] = self.env.context.get("default_notification_id")
        return res

    def action_confirm(self):
        self.ensure_one()

        notification_id = self.notification_id or self.env["pos.notification"].browse(
            self.env.context.get("default_notification_id")
        )

        if not notification_id or not notification_id.exists():
            raise UserError("No pending notification found to process")

        notification_id.action_send_reply_not(reason=self.note)
        sender_user_ids = notification_id.sender_user_id.ids
        if not sender_user_ids:
            raise ValidationError('Not sender user id in Refund Reply Wizard')
        notification_id.pos_config_id.send_messages_to_discuss(sender_user_ids, notification_id.id, notification_id.order_id.id, 'rejected')
        _logger.info(
            f"Từ chối hoàn tiền cho notification {notification_id.id} với lý do: {self.note}"
        )

        return {"type": "ir.actions.act_window_close"}
