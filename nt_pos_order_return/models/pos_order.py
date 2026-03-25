from odoo import api, fields, models, _
import logging

_logger = logging.getLogger(__name__)


class PosOrder(models.Model):
    _inherit = "pos.order"

    global_discount_percent = fields.Float(
        string="Global Discount (%)",
        help="Global discount percentage applied to entire order",
        store=True,
        digits=(16, 2),
    )
    global_discount_amount = fields.Float(
        string="Global Discount Amount",
        help="Global discount amount applied to entire order",
        store=True,
        digits="Product Price",
    )
    # % Giảm thẳng trên pos trong tác vụ chiết khấu (Chiết khấu tay cho đơn hàng trực tiếp trên pos)
    pos_global_discount_percent = fields.Float(
        string="POS Global Discount Percent",
        help="POS Global discount percent applied to entire order",
        store=True,
        digits="Product Price",
    )
    # Tổng tiền được giảm cho tổng đơn hàng từ cskm và ck trực tiếp trên pos cho cả đơn hàng
    global_discount_cash_amount_total = fields.Float(
        string="Global discount cash amount total",
        help="Total amount discount pos and discount percent",
    )

    def _update_global_discount(self, reward_line, reward):
        if reward_line or reward:
            if reward.discount_mode == "percent" or reward_line.get(
                "pos_global_discount"
            ):
                if reward.discount_max_amount > 0:
                    self.global_discount_amount += abs(
                        reward_line.get("price_subtotal_incl", 0)
                    )
                    _logger.info(f"{self.global_discount_amount}")
                else:
                    self.global_discount_percent = reward.discount
                    self.global_discount_cash_amount_total += abs(
                        reward_line.get("price_subtotal_incl", 0)
                    )
                    _logger.info(f"{self.global_discount_cash_amount_total}")
            elif reward.discount_mode == "per_order":
                self.global_discount_amount = abs(
                    reward_line.get("price_subtotal_incl")
                )

    @api.model
    def search_system_paid_orders_full(self, domain=None, limit=30, offset=0):
        """Tìm kiếm đơn hàng đã thanh toán trong hệ thống với thông tin đầy đủ"""
        if domain is None:
            domain = []

        # Domain cho đơn hàng đã thanh toán
        final_domain = [("state", "in", ["paid", "done", "invoiced"])] + domain

        # Tìm kiếm với tối ưu query
        orders = self.search(
            final_domain, limit=limit, offset=offset, order="date_order desc, id desc"
        )

        return {
            "orders": self._prepare_orders_data(orders),
            "total_count": self.search_count(final_domain),
        }

    def _prepare_orders_data(self, orders):
        """Chuẩn bị data cho orders với thông tin cần thiết"""
        orders_data = []

        for order in orders:
            order_data = self._get_order_base_data(order)
            orders_data.append(order_data)

        return orders_data

    def _get_order_base_data(self, order):
        """Lấy thông tin cơ bản của order"""

        limit_day = int(
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(
                "nt_pos_order_return_limit_days_return.limit_day_return_order_pos", 0
            )
        )
        _logger.info(f"Limit day: {limit_day}")

        can_refund = True
        if limit_day > 0 and order.date_order:
            today = fields.Date.today()
            order_date = order.date_order.date()

            # Tính số ngày từ ngày đặt hàng đến hôm nay
            days_passed = (today - order_date).days
            # Chỉ cho phép refund trong khoảng thời gian quy định
            can_refund = days_passed <= limit_day

            _logger.info(
                f"Order {order.name}: order_date={order_date}, days_passed={days_passed}, can_refund={can_refund}"
            )

        _logger.info(f"can_refund: {can_refund}")

        return {
            "id": order.id,
            "name": order.name,
            "pos_reference": order.pos_reference,
            "date_order": (
                order.date_order.strftime("%Y-%m-%d %H:%M:%S")
                if order.date_order
                else ""
            ),
            "partner_id": (
                [order.partner_id.id, order.partner_id.name]
                if order.partner_id
                else None
            ),
            "employee_id": (
                [order.employee_id.id, order.employee_id.name]
                if order.employee_id
                else None
            ),
            "cashier": order.cashier or "",
            "user_id": (
                [order.user_id.id, order.user_id.name] if order.user_id else None
            ),
            "config_id": (
                [order.config_id.id, order.config_id.name] if order.config_id else None
            ),
            "session_id": (
                [order.session_id.id, order.session_id.name]
                if order.session_id
                else None
            ),
            "amount_total": order.amount_total,
            "amount_tax": order.amount_tax,
            "state": order.state,
            "tracking_number": order.tracking_number or "",
            "uuid": order.uuid or "",
            "to_invoice": order.to_invoice,
            "is_invoiced": order.is_invoiced,
            "access_token": order.access_token or "",
            "can_refund": can_refund,
            "limit_day": limit_day,
            "refunded_order_id": (
                [order.refunded_order_id.id, order.refunded_order_id.pos_reference]
                if order.refunded_order_id
                else None
            ),
        }
