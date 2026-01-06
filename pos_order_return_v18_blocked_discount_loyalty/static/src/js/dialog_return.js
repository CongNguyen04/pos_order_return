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
        const order = this?.props?.order
        const is_order_blocked_discount_loyalty = order?.is_blocked_discount_loyalty
        if (line.is_blocked_discount_loyalty) {
            return 'Sản phẩm này không được hoàn do khuyến mãi'
        }
        if (line.is_blocked_reward) {
            return 'Sản phẩm này là sản phẩm tặng không hoàn'
        }
        if (line.is_blocked_reward_limit) {
            return 'Sản phẩm này chỉ có thể hoàn phần mua thêm'
        }
        if (is_order_blocked_discount_loyalty) {
            return 'Đơn hàng có chương trình không thể hoàn'
        }
        return super.getTextBlockedProductCategory(line)
    }

})