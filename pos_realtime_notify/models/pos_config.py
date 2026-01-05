from odoo import models, api, fields
from odoo.osv import expression


class PosConfig(models.Model):
    _inherit = "pos.config"

    require_refund_approval = fields.Boolean(
        string="Require Refund Approval",
        help="If enabled, this POS requires approval from another user to create a refund order.",
    )

    @api.model
    def search_read(
        self, domain=None, fields=None, offset=0, limit=None, order=None, load=True
    ):
        if self.env.context.get("from_pos_dashboard") or not self.env.context.get(
            "allowed_company_ids"
        ):
            if (
                not self.env.user.has_group("base.group_system")
                and self.env.user.pos_config_ids
            ):
                domain = expression.AND(
                    [domain or [], [("id", "in", self.env.user.pos_config_ids.ids)]]
                )
        return super().search_read(
            domain=domain,
            fields=fields,
            offset=offset,
            limit=limit,
            order=order,
            load=load,
        )

    @api.model
    def read_group(
        self, domain, fields, groupby, offset=0, limit=None, orderby=False, lazy=True
    ):
        if (
            not self.env.user.has_group("base.group_system")
            and self.env.user.pos_config_ids
        ):
            domain = expression.AND(
                [domain or [], [("id", "in", self.env.user.pos_config_ids.ids)]]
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

    def send_pos_alert(self, title, message, order_id):

        # Tìm user_id từ employee
        user_ids = []
        list_user_ids = []
        user_base_and_manager_pos = self.env["res.users"].search(
            [("pos_config_ids", "in", self.id)]
        )
        user_supper_manager = self.env.ref(
            "pos_realtime_notify.group_pos_notification_supper_manager"
        ).users
        if user_base_and_manager_pos or user_supper_manager:
            user_ids.extend([*user_base_and_manager_pos, *user_supper_manager])
            list_user_ids.extend(
                [*user_base_and_manager_pos.ids, *user_supper_manager.ids]
            )
        # Tạo bản ghi lưu trữ
        notification = (
            self.env["pos.notification"]
            .sudo()
            .create(
                {
                    "name": title,
                    "message": message,
                    "sender_id": self.env.user.id,
                    "recipient_id": list_user_ids,
                    "pos_config_id": self.id,
                    "order_id": order_id,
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
