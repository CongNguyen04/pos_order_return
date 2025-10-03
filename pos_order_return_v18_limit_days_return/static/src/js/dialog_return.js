import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from "@pos_order_return_v18/screen/dialog_return/dialog_return";

patch(RefundOptionsDialog, {
    props: {
        ...RefundOptionsDialog.props,
        order_limit_infor: { type: Object }
    },
})

patch(RefundOptionsDialog.prototype, {

    setup() {
        super.setup()
    },

    /**
     * Tính số ngày từ khi đặt hàng đến hiện tại
     * @param {Object} order - Order object
     * @returns {number} Số ngày đã trôi qua
     */
    getDaysFromOrder(order) {
        if (!order.date_order) {
            return 0;
        }

        const today = new Date();
        const orderDate = new Date(order.date_order);

        // Reset time để so sánh chỉ theo ngày
        today.setHours(0, 0, 0, 0);
        orderDate.setHours(0, 0, 0, 0);

        return Math.floor((today - orderDate) / (1000 * 60 * 60 * 24));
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

    /**
     * Tính số ngày còn lại hoặc đã quá hạn
     * @param {Object} order - Order object
     * @returns {Object} Thông tin về thời hạn
     */
    getRefundTimeInfo(order) {
        // Nếu đã có đơn hoàn rồi => ghi đè luôn
        if (order.refunded_order_id) {
            return {
                type: 'refunded',
                days: 0,
                daysPassed: this.getDaysFromOrder(order),
                deadline: null,
                message: 'Đơn hàng hoàn'
            };
        }

        const limitDay = order.limit_day || 0;
        const deadline = this.getDeadlineDate(order);
        const deadlineText = deadline
            ? ` (hạn cuối: ${deadline.toLocaleDateString("vi-VN")})`
            : '';

        if (limitDay === 0) {
            return {
                type: 'no_limit',
                days: 0,
                deadline: null,
                message: ''
            };
        }

        const daysPassed = this.getDaysFromOrder(order);
        const remainingDays = limitDay - daysPassed;

        if (remainingDays > 0) {
            return {
                type: 'valid',
                days: remainingDays,
                daysPassed,
                deadline,
                message: remainingDays === 1
                    ? `Còn 1 ngày để hoàn trả${deadlineText}`
                    : `Còn ${remainingDays} ngày để hoàn trả${deadlineText}`
            };
        } else if (remainingDays === 0) {
            return {
                type: 'last_day',
                days: 0,
                daysPassed,
                deadline,
                message: `Hôm nay là ngày cuối cùng có thể hoàn trả${deadlineText}`
            };
        } else {
            const expiredDays = Math.abs(remainingDays);
            return {
                type: 'expired',
                days: expiredDays,
                daysPassed,
                deadline,
                message: expiredDays === 1
                    ? `Đơn hàng đã quá hạn 1 ngày${deadlineText} - Không thể hoàn trả`
                    : `Đơn hàng đã quá hạn ${expiredDays} ngày${deadlineText} - Không thể hoàn trả`
            };
        }
    },

    /**
    * Lấy text cảnh báo cho order - LUÔN hiển thị thông tin thời hạn
    * @param {Object} order - Order object  
    * @returns {string} Warning text
    */
    getOrderWarningText(order) {
        const timeInfo = this.getRefundTimeInfo(order);

        // Không có giới hạn thời gian
        if (timeInfo.type === 'no_limit') {
            return '';
        }

        return timeInfo.message;
    },

    /**
    * Lấy type cảnh báo cho order
    * @param {Object} order - Order object  
    * @returns {string} Warning text
    */
    getOrderWarningType(order) {
        const timeInfo = this.getRefundTimeInfo(order);
        return timeInfo.type;
    },

    get get_order_warning_text() {
        return this.getOrderWarningText(this?.props?.order_limit_infor)
    },

    get get_order_waring_type() {
        return this.getOrderWarningType(this?.props?.order_limit_infor)
    },

    onCheckDisabledInput(line) {
        const type_order = this.get_order_waring_type
        if (type_order === 'expired') {
            return true
        }
        return super.onCheckDisabledInput(line)
    }

})