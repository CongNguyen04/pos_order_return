from odoo import models, api, fields
from odoo.osv import expression
from odoo.exceptions import ValidationError, UserError
import logging

_logger = logging.getLogger(__name__)


class PosConfig(models.Model):
    _inherit = "pos.config"

    require_refund_approval = fields.Boolean(
        string="Require Refund Approval",
        help="If enabled, this POS requires approval from another user to create a refund order.",
    )

    @api.model
    def web_search_read(self, domain=None, specification=None, offset=0, limit=None, order=None, count_limit=None):
        if (
            not self.env.user.has_group("base.group_system")
            and self.env.user.pos_config_ids
        ):
            domain = expression.AND(
                [domain or [], [("id", "in", self.env.user.pos_config_ids.ids)]]
            )
        
        return super().web_search_read(domain, specification, offset, limit, order, count_limit)

    def send_pos_alert(self, title, message, order_id, employee_id, order_line_ids):
        try:
            # Tìm user_id từ employee
            user_ids = []
            list_user_ids = []
            user_base_and_manager_pos = self.env["res.users"].search(
                [("pos_config_ids", "in", self.id)]
            )
            user_supper_manager = self.env.ref(
                "pos_realtime_notify.group_pos_notification_supper_manager"
            ).users
            user_manager = self.env.ref(
                "pos_realtime_notify.group_pos_notification_manager"
            ).users

            if user_base_and_manager_pos or user_supper_manager or user_manager:
                user_ids.extend([*user_base_and_manager_pos, *user_supper_manager])
            else:
                raise UserError('Not config user send message')
            
            if user_supper_manager or user_manager:
                list_user_ids.extend(
                    [*user_manager.ids, *user_supper_manager.ids]
                )
            else:
                raise UserError('Not config user manager send message')
                
            # Tạo bản ghi lưu trữ
            notification = (
                self.env["pos.notification"]
                .sudo()
                .create(
                    {
                        "name": title,
                        "message": message,
                        "sender_user_id": self.env.user.id,
                        "sender_employees_id": employee_id,
                        "recipient_id": list_user_ids,
                        "pos_config_id": self.id,
                        "order_id": order_id,
                        "order_line_ids": order_line_ids,
                        "session_id": self.env["pos.session"]
                        .search(
                            [("config_id", "=", self.id), ("state", "=", "opened")], limit=1
                        )
                        .id,
                    }
                )
            )

            payload = {
                "title": title,
                "message": message,
                "notification_id": notification.id,
                "sender_name": self.env.user.name,
                "pos_config_name": self.name,
            }

            if user_ids:
                for user in user_ids:
                    user._bus_send("pos_alert", payload)
                order = self.env["pos.order"].sudo().browse(order_id)
                if order_id:
                    order.write({"refund_send": True})
            return {"success": True, "notification_id": notification.id}
        except Exception as e:
            raise UserError(f'Send messages error {e}')
