/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { ProductScreen } from "@point_of_sale/app/screens/product_screen/product_screen";
import { useEffect, useState } from "@odoo/owl";

patch(ProductScreen, {
    props: {
        ...ProductScreen.props,
        isExchange: { type: Boolean, optional: true }
    }
})

patch(ProductScreen.prototype, {
    setup() {
        super.setup();

        this.canPayExchange = useState({ value: true });

        useEffect(
            () => {
                const order = this.currentOrder;
                if (!order) return;

                const total = order.get_total_with_tax();
                const config_id = this?.env?.services?.pos?.config
                const company_id = this?.pos?.company

                if (company_id?.is_enabled_exchange) {
                    if (this.props.isExchange) {
                        if (company_id?.exchange_allow_equal_or_higher) {
                            this.canPayExchange.value = total >= 0;
                        } else {
                            this.canPayExchange.value = true;
                        }
                    } else {
                        this.canPayExchange.value = true;
                    }

                } else {
                    this.canPayExchange.value = true;
                }

                console.log("canPayExchange:", this.canPayExchange.value);
            },
            () => [
                this.currentOrder?.get_total_with_tax()
            ]
        );
    },
})