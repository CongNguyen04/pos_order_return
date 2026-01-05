import { patch } from "@web/core/utils/patch";
import { PosOrderline } from "@point_of_sale/app/models/pos_order_line";

patch(PosOrderline.prototype, {
    set_quantity(quantity, keep_price) {
        if (this.refunded_orderline_id) {
            const inputQty = Math.abs(quantity || 0);
            const maxQty = Math.abs(this.refunded_orderline_id.qty || 0);

            if (inputQty > maxQty) {
                return {
                    title: "Số lượng không hợp lệ",
                    body: `Chỉ có thể hoàn tối đa ${maxQty}`,
                }
            }

            quantity = -inputQty;
        }

        return super.set_quantity(quantity, keep_price);
    },
});
