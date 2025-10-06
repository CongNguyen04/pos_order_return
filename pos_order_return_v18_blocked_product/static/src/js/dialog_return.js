import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from "@pos_order_return_v18/screen/dialog_return/dialog_return"
import {_t} from "@web/core/l10n/translation";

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
            return _t("The product is blocked and cannot be refunded.")
        }
        return super.getTextBlockedProductCategory(line)
    }

})