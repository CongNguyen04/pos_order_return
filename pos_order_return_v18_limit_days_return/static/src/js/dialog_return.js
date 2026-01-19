import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from "@pos_order_return_v18/screen/dialog_return/dialog_return";
import { _t } from "@web/core/l10n/translation";

patch(RefundOptionsDialog, {
    props: {
        ...RefundOptionsDialog.props,
        order_limit_infor: { type: Object }
    },
})

patch(RefundOptionsDialog.prototype, {

    setup() {
        super.setup();
    },

    /**
     * Calculate the number of days since the order was placed
     * @param {Object} order - Order object
     * @returns {number} Number of days passed
     */
    getDaysFromOrder(order) {
        if (!order.date_order) {
            return 0;
        }

        const today = new Date();
        const orderDate = new Date(order.date_order);

        // Reset time to compare only by date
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
        // Deadline = order date + limited days
        orderDate.setDate(orderDate.getDate() + order.limit_day);
        return orderDate;
    },

    /**
     * Calculate remaining or expired days
     * @param {Object} order - Order object
     * @returns {Object} Time limit information
     */
    getRefundTimeInfo(order) {
        // If the order has already been refunded => override
        if (order.refunded_order_id) {
            return {
                type: 'refunded',
                days: 0,
                daysPassed: this.getDaysFromOrder(order),
                deadline: null,
                message: _t('Refunded order'),
            };
        }

        const limitDay = order.limit_day || 0;
        const deadline = this.getDeadlineDate(order);
        const deadlineText = deadline
            ? _t(' (deadline: ') + `${deadline.toLocaleDateString("vi-VN")})`
            : '';

        if (limitDay === 0) {
            return {
                type: 'no_limit',
                days: 0,
                deadline: null,
                message: '',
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
                message:
                    remainingDays === 1
                        ? _t('1 day left to request a refund ') + `${deadlineText}`
                        : `${remainingDays}` + _t(' days left to request a refund ') + `${deadlineText}`,
            };
        } else if (remainingDays === 0) {
            return {
                type: 'last_day',
                days: 0,
                daysPassed,
                deadline,
                message: _t(`Today is the last day to request a refund `) + `${deadlineText}`,
            };
        } else {
            const expiredDays = Math.abs(remainingDays);
            return {
                type: 'expired',
                days: expiredDays,
                daysPassed,
                deadline,
                message:
                    expiredDays === 1
                        ? _t(`The order is 1 day past the refund deadline `) + `${deadlineText}` + _t(` - Refund not allowed`)
                        : _t(`The order is `) + `${expiredDays}` + _t(' day ') + `${deadlineText}` + _t(' - Refund not allowed'),
            };
        }
    },

    /**
     * Get the refund warning message for the order - ALWAYS show the time info
     * @param {Object} order - Order object  
     * @returns {string} Warning text
     */
    getOrderWarningText(order) {
        const timeInfo = this.getRefundTimeInfo(order);

        // No time limit
        if (timeInfo.type === 'no_limit') {
            return '';
        }

        return timeInfo.message;
    },

    /**
     * Get the refund warning type for the order
     * @param {Object} order - Order object  
     * @returns {string} Warning type
     */
    getOrderWarningType(order) {
        const timeInfo = this.getRefundTimeInfo(order);
        return timeInfo.type;
    },

    get get_order_warning_text() {
        return this.getOrderWarningText(this?.props?.order_limit_infor);
    },

    get get_order_waring_type() {
        return this.getOrderWarningType(this?.props?.order_limit_infor);
    },

    onCheckDisabledInput(line) {
        const type_order = this.get_order_waring_type;
        if (type_order === 'expired') {
            return true;
        }
        return super.onCheckDisabledInput(line);
    },

});
