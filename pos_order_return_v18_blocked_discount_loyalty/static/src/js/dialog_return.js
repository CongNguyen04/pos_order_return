import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from "@pos_order_return_v18/screen/dialog_return/dialog_return";
import { _t } from "@web/core/l10n/translation";

patch(RefundOptionsDialog.prototype, {

    setup() {
        super.setup()
        console.log("Patch thành công module blocked discount loyalty");
    },

    getMaxRefundQty(line) {
        if (line.program_type == 'buy_x_get_y' && line.is_blocked_reward_limit) {
            const qty = this.getLineQty(line);
            const refundedQty = this.getRefundedQty(line);
            const gift_qty = line.gift_qty
            return qty - gift_qty - refundedQty;
        } else {
            const qty = this.getLineQty(line);
            const refundedQty = this.getRefundedQty(line);
            return qty - refundedQty;
        }

    },

    onCheckDisabledInput(line) {
        const order = this?.props?.order
        const is_order_blocked_discount_loyalty = order?.is_blocked_discount_loyalty
        if (line.is_blocked_discount_loyalty) {
            return true
        }
        if (line.is_blocked_reward) {
            return true
        }
        if (is_order_blocked_discount_loyalty) {
            return true
        }
        return super.onCheckDisabledInput(line)
    },

    getTextBlockedProductCategory(line) {
        if (line.is_blocked_discount_loyalty) {
            return 'This product cannot be returned due to promotion'
        }
        if (line.is_blocked_reward) {
            return 'This product is a free reward and cannot be returned'
        }
        if (line.is_blocked_reward_limit) {
            return 'Only the purchased quantity of this product can be returned'
        }
        return super.getTextBlockedProductCategory(line)
    },

    get text_messages_order_blocked_discount() {
        const order = this?.props?.order
        const is_order_blocked_discount_loyalty = order?.is_blocked_discount_loyalty
        if (is_order_blocked_discount_loyalty) {
            return 'This order cannot be returned due to promotion rules'
        }
    },

    get is_show_messages_order_blocked_discount() {
        const order = this?.props?.order
        const is_order_blocked_discount_loyalty = order?.is_blocked_discount_loyalty
        return is_order_blocked_discount_loyalty || false
    }

})