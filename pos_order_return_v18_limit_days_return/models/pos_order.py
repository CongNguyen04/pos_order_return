from odoo import _, api, fields, models
import logging

_logger = logging.getLogger(__name__)


class PosOrder(models.Model):
    _inherit = "pos.order"

    def _get_order_base_data(self, order):
        obj_order = super()._get_order_base_data(order)
        _logger.info(f"obj_order {obj_order}")

        limit_day = int(
            self.env["ir.config_parameter"]
            .sudo()
            .get_param(
                "pos_order_return_v18_limit_days_return.limit_day_return_order_pos", 0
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
        obj_order.update(
            {
                "can_refund": can_refund,
                "limit_day": limit_day,
                "refunded_order_id": (
                    [order.refunded_order_id.id, order.refunded_order_id.pos_reference]
                    if order.refunded_order_id
                    else None
                ),
            }
        )

        return obj_order
