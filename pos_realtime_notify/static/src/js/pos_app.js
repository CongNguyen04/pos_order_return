/** @odoo-module **/
import { Chrome } from "@point_of_sale/app/pos_app";
import { patch } from "@web/core/utils/patch";
import { useService } from '@web/core/utils/hooks';

patch(Chrome.prototype, {
    setup() {
        super.setup(...arguments)
        this.busService = useService('bus_service')
        this.notification = useService('notification')

        console.log("Chrome loaded -> subscribing to pos_reply channel...");
        const currenPosId = this.env.services.pos.config.id
        const channelPos = `reply_pos_${currenPosId}`
        this.busService.subscribe(channelPos, (payload) => {
            console.log('payload', payload);
            this._onPosReply(payload)
        })
    },
    _onPosReply(payload) {
        console.log("_onPosReply", payload);
        this.notification.add(payload.message, { type: 'success' })
    }
})