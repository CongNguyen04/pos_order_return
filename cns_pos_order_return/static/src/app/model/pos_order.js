import { patch } from "@web/core/utils/patch";
import { PosOrder } from '@point_of_sale/app/models/pos_order';
import { PROMOTION_TYPES, PROMOTION_LABEL } from "../../constants/promotion_constants";

patch(PosOrder.prototype, {
    // export_for_printing(baseUrl, headerData) {
    //     const export_data = super.export_for_printing(...arguments)
        
    //     return {
    //         ...export_data,
    //         refunded_order_id: this?.refunded_order_id || undefined,
    //         global_discount_amount: this?.global_discount_amount || 0,
    //         global_discount_percent: this?.global_discount_percent || 0,
    //         pos_global_discount_percent: this?.pos_global_discount_percent || 0
    //     }
    // }

})