/** @odoo-module **/
import { ControlButtons } from "@point_of_sale/app/screens/product_screen/control_buttons/control_buttons";
import { patch } from "@web/core/utils/patch";
import { useService } from "@web/core/utils/hooks";
import { _t } from "@web/core/l10n/translation";

patch(ControlButtons.prototype, {

    setup() {
        super.setup(...arguments);
        this.notification = useService("notification");
        this.orm = useService("orm");
        console.log("ControlButtons setup - subscribing to pos_alert");
    },

    async openSendAlertPopup() {
        const message = 'Hello from cashier! Need help please!';
        const basic_employee_ids = this.env.services.pos.config.basic_employee_ids;
        const advanced_employee_ids = this.env.services.pos.config.advanced_employee_ids;

        if (!basic_employee_ids?.length || !advanced_employee_ids?.length) {
            this.notification.add(_t("Chưa cấu hình nhân viên nhận thông báo"), {
                type: "warning"
            });
            return;
        }

        try {
            // Gọi method Python
            const result = await this.orm.call(
                "pos.config",
                "send_pos_alert",
                [[this.env.services.pos.config.id]],
                {
                    title: `[GỌI HỖ TRỢ] ${this.env.services.pos.config.name}`,
                    message: message,
                }
            );

            console.log('Đã gửi thông báo thành công:', result);

            this.notification.add(_t("Đã gửi thông báo thành công!"), {
                type: "success"
            });
        } catch (error) {
            console.error('Lỗi khi gửi thông báo:', error);
            this.notification.add(_t("Có lỗi xảy ra khi gửi thông báo"), {
                type: "danger"
            });
        }
    },
});
