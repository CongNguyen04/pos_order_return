/** @odoo-module **/

import { registry } from "@web/core/registry";
import { listView } from "@web/views/list/list_view";
import { ListController } from "@web/views/list/list_controller";
import { useService } from "@web/core/utils/hooks";
import { onWillUnmount } from '@odoo/owl';

export class PosNotificationListController extends ListController {
    setup() {
        super.setup();

        this.notification = useService("notification");
        this.busService = useService("bus_service");

        console.log("PosNotificationListController setup");

        this.isMounted = true;

        this.busService.subscribe("pos_alert", (payload) => {
            if (this.isMounted) {
                console.log("Received pos_alert:", payload);
                this._onPosAlert(payload);
            }
        });

        this.busService.start();

        onWillUnmount(() => {
            console.log("PosNotificationListController unmounting");
            this.isMounted = false;
        });
    }

    async _onPosAlert(payload) {
        if (!this.isMounted) {
            return;
        }
        
        try {
            console.log("Processing alert:", payload);
            
            // Hiển thị notification
            this.notification.add(payload.message, {
                title: payload.title,
                type: "warning",
                sticky: false,
            });
            
            // Reload bằng cách trigger search lại
            // Cách này Odoo sẽ tự động handle nocontent
            if (this.env.searchModel) {
                await this.env.searchModel.search();
            } else {
                // Fallback: reload model trực tiếp
                await this.model.root.load();
            }
            
        } catch (error) {
            console.error("Error processing pos_alert:", error);
            // Fallback: try basic reload
            try {
                if (this.model && this.model.root) {
                    await this.model.root.load();
                }
            } catch (e) {
                console.error("Fallback reload also failed:", e);
            }
        }
    }
}

export const posNotificationListView = {
    ...listView,
    Controller: PosNotificationListController,
};

registry.category("views").add("pos_notification_list", posNotificationListView);