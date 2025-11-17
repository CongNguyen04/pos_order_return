import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from "@pos_order_return_v18/screen/dialog_return/dialog_return";
import { _t } from "@web/core/l10n/translation";

patch(RefundOptionsDialog.prototype, {

    setup() {
        super.setup()
        console.log("Patch thành công module blocked discount loyalty");
    },

    onCheckDisabledInput(line) {
        console.log(`onCheckDisabledInput line `,line);
        const is_blocked_product_from_discount = line?.product_id?.is_blocked_return_pos_promotion
        const is_blocked_category_from_discount = line?.product_id?.categ_id?.is_blocked_return_pos_promotion
        if (is_blocked_product_from_discount) {
            return true
        }
        if (is_blocked_category_from_discount) {
            return true
        }
        return super.onCheckDisabledInput(line)
    },

    getTextBlockedProductCategory(line) {
        console.log(`getTextBlockedProductCategory line `,line);
        const is_blocked_product_from_discount = line?.product_id?.is_blocked_return_pos_promotion
        const is_blocked_category_from_discount = line?.product_id?.categ_id?.is_blocked_return_pos_promotion
        if (is_blocked_product_from_discount) {
            return "Sản phẩm này không được hoàn do khuyến mãi"
        }
        if (is_blocked_category_from_discount) {
            return "Sản phẩm này không được hoàn vì danh mục đang có khuyến mãi"
        }
        return super.getTextBlockedProductCategory(line)
    }

})