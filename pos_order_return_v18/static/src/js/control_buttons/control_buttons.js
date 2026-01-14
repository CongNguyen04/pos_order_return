import { patch } from "@web/core/utils/patch";
import { ControlButtons } from '@point_of_sale/app/screens/product_screen/control_buttons/control_buttons';


patch(ControlButtons.prototype, {
    setup() {
        super.setup(...arguments)
        console.log('Patch Control Button');

    },
    get is_enabled_refund() {
        const pos = this?.pos
        return pos?.config?.is_enabled_refund || false
    }
})