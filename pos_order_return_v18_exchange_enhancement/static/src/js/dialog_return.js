/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from "@pos_order_return_v18/screen/dialog_return/dialog_return";
import { _t } from '@web/core/l10n/translation';

patch(RefundOptionsDialog.prototype, {
    setup() {
        super.setup(...arguments)
        console.log("Exchange");
    },

    get enableButtonExchange() {
        const order = this?.props?.order
        const config_id = order?.config_id || order.config
        if (config_id?.enable_exchange_pos) {
            return true
        }
        return false
    },

    async onConfirmExchange() {
        this.onConfirmRefund(true)
    },

    get isShowRefundApproval() {
        return super.isShowRefundApproval
    },

    isRefund() {
        return super.isRefund()
    }

})