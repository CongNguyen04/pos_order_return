from odoo import api, fields, models, _
import logging
from odoo.fields import Domain
from datetime import datetime
from collections import defaultdict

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
    is_blocked_discount_loyalty = fields.Boolean(
        string="Order returns are blocked by loyalty promotion rules", index=True
    )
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
    user_approve = fields.Many2one("res.users", string="Approved By User", index=True)
    user_reject = fields.Many2one("res.users", string="Rejected By User", index=True)

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, active_test=True,bypass_access=None):
        if (
            not self.env.user.has_group("base.group_system")
            and self.env.user.pos_config_ids
        ):
            domain = fields.Domain.AND(
                [
                    domain or [],
                    [("session_id.config_id", "in", self.env.user.pos_config_ids.ids)],
                ]
            )
        return super()._search(domain, offset, limit, order, active_test=active_test, bypass_access=bypass_access)

    @api.model
    def read_group(
        self, domain, fields, groupby, offset=0, limit=None, orderby=False, lazy=True
    ):
        if (
            not self.env.user.has_group("base.group_system")
            and self.env.user.pos_config_ids
        ):
            domain = fields.Domain.AND(
                [
                    domain or [],
                    [("session_id.config_id", "in", self.env.user.pos_config_ids.ids)],
                ]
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

    def write(self, vals):
        super().write(vals)
        state = vals.get("state", None)
        if state:
            for order in self:
                lines = order.lines
                line_rewards = lines.filtered(lambda l: l.is_reward_line)
                line_orders = lines.filtered(lambda l: l.is_reward_line != True)
                if line_rewards:
                    product_ids = []
                    product_ids_blocked = []
                    product_ids_blocked_reward = []
                    product_ids_blocked_reward_limit = []
                    line_reward_blocked_order = line_rewards.filtered(
                        lambda l: l.reward_id.program_id.is_blocked_order_return_in_pos
                    )
                    line_reward_blocked_product = line_rewards.filtered(
                        lambda l: l.reward_id.program_id.is_blocked_product_return_in_pos
                        or l.reward_id.program_id.is_blocked_product_reward
                        or l.reward_id.program_id.is_blocked_product_reward_limit
                    )
                    if line_reward_blocked_order:
                        order.write({"is_blocked_discount_loyalty": True})
                    elif line_reward_blocked_product:
                        for reward in line_reward_blocked_product:
                            program_id = reward.reward_id.program_id
                            if program_id.program_type == "buy_x_get_y":
                                trigger_ids = program_id.trigger_product_ids.ids
                                reward_ids = reward.reward_id.reward_product_ids.ids
                                if program_id.is_blocked_product_return_in_pos:
                                    if trigger_ids:
                                        product_ids_blocked.extend(trigger_ids)
                                    if reward_ids:
                                        product_ids_blocked.extend(reward_ids)
                                elif program_id.is_blocked_product_reward:
                                    if reward_ids:
                                        product_ids_blocked_reward.extend(reward_ids)
                                elif program_id.is_blocked_product_reward_limit:
                                    if reward_ids:
                                        product_ids_blocked_reward_limit.extend(
                                            reward_ids
                                        )
                            else:
                                discount_product_ids_promotion = None
                                if reward.reward_id.discount_applicability == 'cheapest':
                                    discount_product_ids_promotion = (
                                        reward.discount_product_id.ids
                                    )
                                else:
                                    discount_product_ids_promotion = (
                                        reward.discount_product_ids.ids
                                    )
                                if discount_product_ids_promotion:
                                    product_ids_blocked.extend(
                                        discount_product_ids_promotion
                                    )

                        if product_ids_blocked:
                            product_ids.extend(product_ids_blocked)

                    if (
                        product_ids
                        or product_ids_blocked_reward
                        or product_ids_blocked_reward_limit
                    ):
                        order_line_ids = line_orders.filtered(
                            lambda l: l.product_id.id in product_ids
                        )
                        order_line_ids_reward = line_orders.filtered(
                            lambda l: l.product_id.id in product_ids_blocked_reward
                        )
                        order_line_ids_reward_limit = line_orders.filtered(
                            lambda l: l.product_id.id
                            in product_ids_blocked_reward_limit
                        )
                        if order_line_ids:
                            order_line_ids.write({"is_blocked_discount_loyalty": True})
                        if order_line_ids_reward:
                            order_line_ids_reward.write({"is_blocked_reward": True})
                        if order_line_ids_reward_limit:
                            order_line_ids_reward_limit.write(
                                {"is_blocked_reward_limit": True}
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
                "cns_pos_order_return_limit_days_return.limit_day_return_order_pos", 0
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
                # order.date_order.strftime("%Y-%m-%d %H:%M:%S")
                order.date_order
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

    @api.model
    def search_paid_order_ids(self, config_id, domain, limit, offset):
        """Search for 'paid' orders that satisfy the given domain, limit and offset."""
        pos_config = self.env['pos.config'].browse(config_id)
        default_domain = Domain('state', '!=', 'draft') & Domain('state', '!=', 'cancel')
        real_domain = Domain(domain) & default_domain
        orders = self.search(real_domain, limit=limit, offset=offset, order='create_date desc')
        # We clean here the orders that does not have the same currency.
        # As we cannot use currency_id in the domain (because it is not a stored field),
        # we must do it after the search.
        orders = orders.filtered(lambda order: order.currency_id == pos_config.currency_id)
        orderlines = self.env['pos.order.line'].search(['|', ('refunded_orderline_id.order_id', 'in', orders.ids), ('order_id', 'in', orders.ids)])

        # We will return to the frontend the ids and the date of their last modification
        # so that it can compare to the last time it fetched the orders and can ask to fetch
        # orders that are not up-to-date.
        # The date of their last modification is either the last time one of its orderline has changed,
        # or the last time a refunded orderline related to it has changed.
        orders_info = defaultdict(lambda: datetime.min)
        for orderline in orderlines:
            key_order = orderline.order_id.id if orderline.order_id in orders \
                            else orderline.refunded_orderline_id.order_id.id
            if orders_info[key_order] < orderline.write_date:
                orders_info[key_order] = orderline.write_date
        totalCount = self.search_count(real_domain)
        return {'ordersInfo': list(orders_info.items())[::-1], 'totalCount': totalCount}