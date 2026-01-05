import { patch } from "@web/core/utils/patch";
import { ActionpadWidget } from "@point_of_sale/app/screens/product_screen/action_pad/action_pad";

patch(ActionpadWidget, {
    props: {
        ...ActionpadWidget.props,
        disablePayment: { type: Boolean, optional: true },
    }
})

patch(ActionpadWidget.prototype, {
    onChangeDisabledButtonPayment() {
        return !!this.props.disablePayment;
    }
})