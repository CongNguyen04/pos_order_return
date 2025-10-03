import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from "@pos_order_return_v18/screen/dialog_return/dialog_return"

patch(RefundOptionsDialog.prototype, {
    setup() {
        super.setup()
        console.log(3)
    },

    onCheckDisabledInput(line) {
        const is_blocked_return_pos = line?.product_id?.is_blocked_return_pos
        if (is_blocked_return_pos === true) {
            return true
        }
        return super.onCheckDisabledInput(line)
    },

    getTextBlockedProductCategory(line) {
        const is_blocked_return_pos = line?.product_id?.is_blocked_return_pos
        if (is_blocked_return_pos === true) {
            return "Sản phẩm bị chặn không thể hoàn"
        }
        return super.getTextBlockedProductCategory(line)
    }

})