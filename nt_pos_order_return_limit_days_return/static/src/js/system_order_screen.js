import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from '@pos_order_return_v18/screen/dialog_return/dialog_return';
import {_t} from "@web/core/l10n/translation";
import { SystemOrdersScreen } from '@pos_order_return_v18/screen/system_order_screen/system_order_screen';
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";

patch(SystemOrdersScreen.prototype, {
    setup() {
        super.setup()
        console.log(1);
        console.log(this);
    },

    getDeadlineDate(order) {
        if (!order.date_order || !order.limit_day) {
            return null;
        }
        const orderDate = new Date(order.date_order);
        orderDate.setHours(0, 0, 0, 0);
        // hạn cuối = ngày đặt hàng + số ngày giới hạn
        orderDate.setDate(orderDate.getDate() + order.limit_day);
        return orderDate;
    },

    get_messages_note(order) {
        const deadline = this.getDeadlineDate(order);
        const deadlineText = deadline
            ? _t('Deadline: ') + `${deadline.toLocaleDateString("vi-VN")}` 
            : '';

        return deadlineText
    },

    showRefundOptions(order, order_limit_infor) {
        this.dialog.add(RefundOptionsDialog, {
            order: order,
            order_limit_infor: order_limit_infor,
            onViewDetails: this.onViewOrderDetails.bind(this)
        });
    },

    async viewOrderDetail(order) {
        try {
            const { ordersInfo } = await this.pos.data.call(
                "pos.order",
                "search_paid_order_ids",
                [],
                {
                    config_id: this.pos.config.id,
                    domain: [['id', '=', order.id]],
                    limit: 1,
                    offset: 0,
                }
            );

            if (ordersInfo.length > 0) {
                const orderId = ordersInfo[0][0];
                await this.pos.data.read("pos.order", [orderId]);
                const fullOrderData = this.pos.models["pos.order"].get(orderId);

                if (fullOrderData) {
                    console.log("order detail view", fullOrderData);
                    console.log("order ", order);
                    const order_limit_infor = {
                        'can_refund': order.can_refund,
                        'limit_day': order.limit_day,
                        'date_order': order.date_order,
                        'refunded_order_id': order.refunded_order_id ? order?.refunded_order_id[0] : order.refunded_order_id
                    }
                    this.state.selectedOrder = fullOrderData;
                    this.showRefundOptions(fullOrderData, order_limit_infor);
                } else {
                    throw new Error("Order not found in cache");
                }
            } else {
                throw new Error("Order not found");
            }
        } catch (error) {
            console.error("Error loading order details:", error);
            this.dialog.add(AlertDialog, {
                title: _t("Error"),
                body: _t("Could not load order details."),
            });
        }
    },

})