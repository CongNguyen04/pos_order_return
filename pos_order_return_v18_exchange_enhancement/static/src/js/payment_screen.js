/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { PaymentScreen } from '@point_of_sale/app/screens/payment_screen/payment_screen';
import { ControlButtons } from '@point_of_sale/app/screens/product_screen/control_buttons/control_buttons';

patch(PaymentScreen.prototype, {
    _getEWalletRewards(order) {
        return ControlButtons.prototype._getEWalletRewards.call(this, order);
    },
    _getEWalletPrograms() {
        return ControlButtons.prototype._getEWalletPrograms.call(this);
    },
    async onClickWallet() {
        return ControlButtons.prototype.onClickWallet.call(this);
    },
})
