import { patch } from "@web/core/utils/patch";
import { PosOrderline } from "@point_of_sale/app/models/pos_order_line";
import { _t } from "@web/core/l10n/translation";

patch(PosOrderline.prototype, {
    set_quantity(quantity, keep_price) {
        if (this.refunded_orderline_id) {
            const inputQty = Math.abs(quantity || 0);
            const maxQty = Math.abs(this.refunded_orderline_id.qty || 0);

            if (inputQty > maxQty) {
                return {
                    title: _t("Quantity not allowed"),
                    body: _t(`The maximum returnable quantity is `) + `${maxQty}`,
                }
            }

            quantity = -inputQty;
        }

        return super.set_quantity(quantity, keep_price);
    },
});
