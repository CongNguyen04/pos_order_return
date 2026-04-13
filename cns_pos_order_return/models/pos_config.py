from odoo import _, api, fields, models
# from odoo.osv import expression
from odoo.exceptions import ValidationError, UserError
import logging
from markupsafe import Markup
from odoo.http import request
from typing import Optional

_logger = logging.getLogger(__name__)


class PosConfig(models.Model):
    _inherit = "pos.config"

    is_enabled_refund = fields.Boolean(
        string="Enable POS Refunds", index=True, default=True
    )
    require_refund_approval = fields.Boolean(
        string="Require Refund Approval",
        help="If enabled, refund orders require approval from another user",
    )

    # @api.model
    # def web_search_read(
    #     self,
    #     domain=None,
    #     specification=None,
    #     offset=0,
    #     limit=None,
    #     order=None,
    #     count_limit=None,
    # ):
    #     if (
    #         not self.env.user.has_group("base.group_system")
    #         and self.env.user.pos_config_ids
    #     ):
    #         domain = fields.Domain.AND(
    #             [domain or [], [("id", "in", self.env.user.pos_config_ids.ids)]]
    #         )

    #     return super().web_search_read(
    #         domain, specification, offset, limit, order, count_limit
    #     )

    def send_pos_alert(self, **kwags):
        try:
            # Tìm user_id từ employee
            user_ids, list_user_ids = self._get_notify_users()
            user_ids_filter = list(dict.fromkeys(user_ids))
            # Tạo bản ghi lưu trữ
            notification = (
                self.env["pos.notification"]
                .sudo()
                .create(
                    {
                        "name": kwags.get("title", ""),
                        "message": kwags.get("message", ""),
                        "sender_user_id": self.env.user.id,
                        "sender_employees_id": kwags.get("employee_id", None),
                        "recipient_id": list_user_ids,
                        "pos_config_id": self.id,
                        "order_id": kwags.get("order_id", None),
                        "order_line_ids": kwags.get("order_line_ids", None),
                        "session_id": self.env["pos.session"]
                        .search(
                            [("config_id", "=", self.id), ("state", "=", "opened")],
                            limit=1,
                        )
                        .id,
                    }
                )
            )

            payload = {
                "title": kwags.get("title", ""),
                "message": kwags.get("message", ""),
                "notification_id": notification.id,
                "sender_name": self.env.user.name,
                "pos_config_name": self.name,
            }

            if user_ids_filter:
                for user in user_ids_filter:
                    user._bus_send("pos_alert", payload)
            order = self.env["pos.order"].sudo().browse(kwags.get("order_id", None))
            if kwags.get("order_id", None):
                order.write({"refund_send": True})
            # self.send_messages_to_discuss(list_user_ids, notification.id, order)
            return {
                "success": True,
                "notification_id": notification.id,
                "list_user_ids": list_user_ids,
                "order_id": kwags.get("order_id", None),
            }
        except Exception as e:
            raise UserError(f"Send messages error {e}")

    def _get_notify_users(self):
        user_ids = []
        list_user_ids = []
        user_base_and_manager_pos = self.env["res.users"].search(
            [("pos_config_ids", "in", self.id)]
        )
        user_supper_manager = self.env.ref(
            "cns_pos_order_return.group_pos_notification_supper_manager"
        ).user_ids
        user_manager = self.env.ref(
            "cns_pos_order_return.group_pos_notification_manager"
        ).user_ids

        if user_base_and_manager_pos or user_supper_manager or user_manager:
            user_ids.extend(
                [*user_base_and_manager_pos, *user_supper_manager, *user_manager]
            )
        else:
            raise UserError("Not config user send message")

        if user_supper_manager or user_manager:
            list_user_ids.extend([*user_manager.ids, *user_supper_manager.ids])
        else:
            raise UserError("Not config user manager send message")

        return user_ids, list_user_ids

    def send_messages_to_discuss(
        self, list_user_ids, notify_id, order_id, type: Optional[str] = None
    ):
        try:
            _logger.info(f"Send messages..........")
            sender_user = self.env.user
            if not sender_user:
                raise ValidationError("Not user send in send messages to discuss")
            list_user_ids_fillter = list(dict.fromkeys(list_user_ids))
            if not list_user_ids_fillter:
                raise ValidationError(
                    "Not list user recipient in send messages to discuss "
                )
            if sender_user.id in list_user_ids_fillter:
                list_user_ids_fillter.remove(sender_user.id)
            scheme = request.httprequest.scheme
            host = request.httprequest.host
            action_id = self.env.ref("cns_pos_order_return.action_pos_notification").id
            web_base_url = None
            if not scheme or not host:
                web_base_url = (
                    self.env["ir.config_parameter"].sudo().get_param("web.base.url")
                )
            else:
                web_base_url = f"{scheme}://{host}"
            link = f"{web_base_url}/odoo/action-{action_id}/{notify_id}"

            order = self.env["pos.order"].sudo().browse(order_id)
            if not order:
                raise ValidationError("Not order in send messages to discuss ")

            for user_recipient in list_user_ids_fillter:
                _logger.info(f"Send messages..........")
                partnet_recipient_id = (
                    self.env["res.users"].browse(user_recipient).partner_id
                )
                channel = (
                    self.env["discuss.channel"]
                    .with_user(sender_user)
                    ._get_or_create_chat(partners_to=[partnet_recipient_id.id])
                )
                if not channel:
                    raise ValueError("Failed to get or create private chat channel!")

                body = self._get_template_body_messages(
                    type, sender_user, link, notify_id, partnet_recipient_id, order
                )

                channel.with_context(
                    mail_post_autofollow=False,
                    mail_create_nosubscribe=True,
                    mail_create_nolog=True,
                    from_sender=sender_user.id,
                ).sudo().message_post(
                    body=body,
                    message_type="comment",
                    subtype_xmlid="mail.mt_comment",
                    author_id=sender_user.partner_id.id,
                    partner_ids=[partnet_recipient_id.id],
                )
            return {"success": True, "config_id": self.id, "notify_id": notify_id}
        except Exception as e:
            raise ValidationError(
                f"Error send messages to discuss pos config notify {e}"
            )

    def _get_template_body_messages(
        self, type, sender_user, link, notify_id, partnet_recipient_id, order_id
    ):
        body = None
        if not type:
            body = Markup(
                _(
                    "<p>Request to approve the reimbursement.</p>"
                    "<p>From: <b>%s</b></p>"
                    "<p>To: <b>%s</b></p>"
                    "<p>Please review and approve: "
                    '<a href="%s" target="_blank">%s</a></p>'
                    "<p>View and approve reimbursement form ID <b>%s</b></p>"
                )
                % (
                    sender_user.name,
                    partnet_recipient_id.name,
                    link,
                    link,
                    notify_id,
                )
            )

        elif type == "reply":
            body = Markup(
                _(
                    "<p>Request to approve the reimbursement.</p>"
                    "<p>From: <b>%s</b></p>"
                    "<p>To: <b>%s</b></p>"
                    "<p>Your return request has been successfully approved: "
                    '<a href="%s" target="_blank">%s</a></p>'
                    "<p>Order ID: <b>%s</b></p>"
                    "<p>Order Ref: <b>%s</b></p>"
                    "<p>Receipt Number: <b>%s</b></p>"
                    "<p>POS: <b>%s</b></p>"
                )
                % (
                    sender_user.name,
                    partnet_recipient_id.name,
                    link,
                    link,
                    order_id.id,
                    order_id.name,
                    order_id.pos_reference,
                    order_id.config_id.name,
                )
            )

        else:
            body = Markup(
                _(
                    "<p>Request to approve the reimbursement.</p>"
                    "<p>From: <b>%s</b></p>"
                    "<p>To: <b>%s</b></p>"
                    "<p>Your return request has been rejected: "
                    '<a href="%s" target="_blank">%s</a></p>'
                    "<p>Order ID: <b>%s</b></p>"
                    "<p>Order Ref: <b>%s</b></p>"
                    "<p>Receipt Number: <b>%s</b></p>"
                    "<p>POS: <b>%s</b></p>"
                    "<p>Note: <b>%s</b></p>"
                )
                % (
                    sender_user.name,
                    partnet_recipient_id.name,
                    link,
                    link,
                    order_id.id,
                    order_id.name,
                    order_id.pos_reference,
                    order_id.config_id.name,
                    order_id.reject_reason,
                )
            )

        return body
