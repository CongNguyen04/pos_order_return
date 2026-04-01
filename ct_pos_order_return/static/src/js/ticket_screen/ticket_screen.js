import { patch } from "@web/core/utils/patch";
import { TicketScreen } from '@point_of_sale/app/screens/ticket_screen/ticket_screen';

patch(TicketScreen.prototype, {
    setup() {
        super.setup()
    },

    get is_disbaled_refund() {
        const config = this.env.services?.pos?.config
        const is_enabled_refund = config.is_enabled_refund
        return is_enabled_refund || false
    }
})