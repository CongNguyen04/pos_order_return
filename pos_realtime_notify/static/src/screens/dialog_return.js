/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from "@pos_order_return_v18/screen/dialog_return/dialog_return";
import { useService } from '@web/core/utils/hooks';
import { _t } from '@web/core/l10n/translation';
import { useState } from '@odoo/owl';

patch(RefundOptionsDialog.prototype, {
    setup() {
        super.setup()
        console.log("PATCH Successfully pos realtime");
        this.notification = useService("notification");
        this.orm = useService("orm");
        this.busService = useService('bus_service')
        const currenPosId = this.props.order.config_id?.id ?? this.props.order.config?.id
        const channelPos = `reply_pos_${currenPosId}`
        this.refundState = useState({
            rejectReason: this.props.order?.reject_reason || "",
        });
        this.busService.subscribe(channelPos, (payload) => {
            console.log('payload', payload);
            this.handleApprovalReceived(payload)
        })
    },

    onCheckDisabledInput(line) {
        const order = this.props?.order
        const refund_cancel = order?.refund_cancel
        if (refund_cancel) {
            return true
        }
        return super.onCheckDisabledInput(line)
    },

    get isShowRefundApproval() {
        const order = this.props?.order
        const config_id = order?.config_id
        const require_refund_approval = config_id?.require_refund_approval
        if (require_refund_approval) {
            return true
        }
        return false
    },

    isRequireRefundApproval() {
        const order = this.props?.order
        const config_id = order?.config_id
        const require_refund_approval = config_id?.require_refund_approval
        const refund_approved = order?.refund_approved
        const refund_send = order?.refund_send
        const refund_cancel = order?.refund_cancel
        if (require_refund_approval == true && refund_approved == false && refund_send == false && refund_cancel == false) {
            return true
        }
        return false
    },

    isRefundSend() {
        const order = this.props?.order
        const config_id = order?.config_id
        const require_refund_approval = config_id?.require_refund_approval
        const refund_send = order?.refund_send
        const refund_approved = order?.refund_approved
        const refund_cancel = order?.refund_cancel
        if (require_refund_approval == true && refund_send == true && refund_approved == false && refund_cancel == false) {
            return true
        }
        return false
    },

    isRefundCancel() {
        const order = this.props?.order
        const config_id = order?.config_id
        const require_refund_approval = config_id?.require_refund_approval
        const refund_send = order?.refund_send
        const refund_approved = order?.refund_approved
        const refund_cancel = order?.refund_cancel
        if (require_refund_approval == true && refund_send == true && refund_approved == false && refund_cancel == true) {
            return true
        }
        return false
    },

    isRefund() {
        const order = this.props?.order
        const config_id = order?.config_id
        const require_refund_approval = config_id?.require_refund_approval
        const refund_send = order?.refund_send
        const refund_approved = order?.refund_approved
        const refund_cancel = order?.refund_cancel
        if ((require_refund_approval == true && refund_send == true && refund_approved == true) || refund_cancel == true) {
            return true
        }
        return false
    },

    get message_reject_reason() {
        const order = this.props?.order
        const messages = order?.reject_reason
        return messages || ""
    },

    get message_approved_reason() {
        const order = this.props?.order
        const refund_approved = order?.refund_approved
        if (refund_approved) {
            return true
        }
        return false
    },

    async sendRefundApproved() {
        const message = _t(`A return request has been submitted by `) + `${this.env.services.pos.user.name}` + _t(` .At POS `) + `${this.env.services.pos.config.name}`;
        const employee_id = this?.env?.services?.pos?.cashier?.id
        const order_line_ids = this?.props?.order?.lines?.map(line => line?.id)
        try {
            const result = await this.orm.call(
                "pos.config",
                "send_pos_alert",
                [[this.env.services.pos.config.id]],
                {
                    title: `[Return Request] ` + `${this.env.services.pos.config.name}`,
                    message: message,
                    order_id: this?.props?.order?.id,
                    employee_id: employee_id,
                    order_line_ids: order_line_ids,
                }
            );

            console.log('Đã gửi thông báo thành công:', result);
            if (result.success) {
                this.sendMessagesToDiscuss(result)
            }
            this.props.order.refund_send = true
            this.notification.add(_t("Return request has been sent successfully!"), {
                type: "success"
            });
        } catch (error) {
            console.error('Lỗi khi gửi yêu cầu hoàn:', error);
            this.notification.add(_t("An error occurred while sending the return request"), {
                type: "danger"
            });
        }
    },

    handleApprovalReceived(payload) {
        if (payload.refund_approved) {
            this.props.order.refund_approved = payload.refund_approved
        } else if (payload.refund_cancel) {
            this.onDeselectAll()
            this.props.order.refund_cancel = payload.refund_cancel
            this.refundState.rejectReason = payload.reason
        }
        console.log("Yêu cầu hoàn tiền đã được phê duyệt!");
    },

    async sendMessagesToDiscuss(result) {
        console.log("Send message to discuss........");
        try {
            const res = await this.orm.call(
                "pos.config",
                "send_messages_to_discuss",
                [[this.env.services.pos.config.id]],
                {
                    list_user_ids: result.list_user_ids,
                    notify_id: result.notification_id,
                    order_id: result.order_id,
                }
            );
            if(res.success){
                console.log("send messages to discuss successfully");
                
            }
        } catch (error) {
            console.error(`Error send messages to discuss ${error}`);
            this.notification.add(_t("Error send messages to discuss"), {
                type: "danger"
            });
        }

    }

})
