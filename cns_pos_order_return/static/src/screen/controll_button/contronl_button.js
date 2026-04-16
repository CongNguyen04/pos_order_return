/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { ControlButtons } from "@point_of_sale/app/screens/product_screen/control_buttons/control_buttons";

patch(ControlButtons.prototype, {
    clickAllOrder() {
        this.pos.navigate("SystemOrdersScreen");
    },
    
    get is_enabled_refund() {
        const pos = this?.pos
        return pos?.config?.is_enabled_refund || false
    },
    
});
