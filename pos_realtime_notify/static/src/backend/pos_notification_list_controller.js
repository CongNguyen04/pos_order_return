/** @odoo-module **/

import { registry } from "@web/core/registry";
import { listView } from "@web/views/list/list_view";
import { ListController } from "@web/views/list/list_controller";
import { useService } from "@web/core/utils/hooks";
import { onWillDestroy, onWillStart, onWillUnmount } from '@odoo/owl';

export class PosNotificationListController extends ListController {
    setup() {
        super.setup();

        this.notification = useService("notification");
        this.busService = useService("bus_service");

        console.log("PosNotificationListController setup");

        this.isMounted = true;

        // Odoo 18 cách mới: Dùng subscribe thay vì addEventListener
        this.busService.subscribe("pos_alert", (payload) => {
            // Chỉ xử lý nếu component còn mounted
            if (this.isMounted) {
                console.log("Received pos_alert:", payload);
                this._onPosAlert(payload);
            }
        });

        // Start bus service
        this.busService.start();

        // Cleanup khi component bị destroy
        onWillUnmount(() => {
            console.log("PosNotificationListController unmounting - cleaning up");
            this.isMounted = false;
            
            // Unsubscribe khỏi bus service
            if (this.subscription) {
                // Trong Odoo 18, unsubscribe có thể là:
                this.busService.unsubscribe(this.subscription);
                // hoặc không có method unsubscribe thì chỉ cần set flag
            }
        });
    }

    /**
     * Xử lý khi nhận được pos alert từ bus
    */
    _onPosAlert(payload) {
        // Double check component vẫn còn active
        if (!this.isMounted) {
            return;
        }
        
        try {
            console.log("Processing alert:", payload);
            
            // Hiển thị notification popup
            this.notification.add(payload.message, {
                title: payload.title,
                type: "warning",
                sticky: false,
            });
            
            // Tự động reload list để hiển thị record mới
            // Wrap trong try-catch để tránh lỗi nếu model đã destroy
            if (this.model && this.model.root && this.model.root.load) {
                this.model.root.load();
            }
        } catch (error) {
            console.error("Error processing pos_alert:", error);
        }
    }
}

// Đăng ký view mới
export const posNotificationListView = {
    ...listView,
    Controller: PosNotificationListController,
};

registry.category("views").add("pos_notification_list", posNotificationListView);
