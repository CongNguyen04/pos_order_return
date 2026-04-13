/** @odoo-module **/
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { formatDateTime, parseDateTime } from "@web/core/l10n/dates";
import { _t } from "@web/core/l10n/translation";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { CenteredIcon } from "@point_of_sale/app/components/centered_icon/centered_icon";
import { usePos } from "@point_of_sale/app/hooks/pos_hook";
import { RefundOptionsDialog } from '../dialog_return/dialog_return';
import { SearchBar } from "@point_of_sale/app/screens/ticket_screen/search_bar/search_bar";
import { Component, onMounted, useState } from "@odoo/owl";
import { parseUTCString } from "@point_of_sale/utils";

const NBR_BY_PAGE = 30;

export class SystemOrdersScreen extends Component {
    static template = "cns_pos_order_return.SystemOrdersScreen";
    static components = {
        CenteredIcon,
        SearchBar,
    };
    static props = {}
    static storeOnOrder = false;

    setup() {
        this.pos = usePos();
        this.ui = useState(useService("ui"));
        this.dialog = useService("dialog");

        this.state = useState({
            page: 1,
            search: { searchTerm: "", fieldName: "RECEIPT_NUMBER" },
            selectedOrder: null,
            orders: [],
            totalCount: 0,
            loading: false,
        });

        if (!this.get_status_hide_list) {
            onMounted(() => {
                setTimeout(() => this._fetchSystemOrders())
            })
        }
    }

    get get_status_hide_list() {
        return this?.pos?.company?.hide_list_order_pos
    }

    // Search handlers
    async onSearch(search) {
        this.state.search = search;
        this.state.page = 1;
        await this._fetchSystemOrders();
    }

    onFilterSelected() {
        // Empty - required by SearchBar component
    }

    // Navigation handlers
    async onNextPage() {
        if (this.state.page < this.getNbrPages()) {
            this.state.page += 1;
            await this._fetchSystemOrders();
        }
    }

    async onPrevPage() {
        if (this.state.page > 1) {
            this.state.page -= 1;
            await this._fetchSystemOrders();
        }
    }

    // Order handlers
    onClickOrder(clickedOrder) {
        this.state.selectedOrder = clickedOrder;
    }

    closeSystemOrdersScreen() {
        this.pos.navigate('ProductScreen');
    }

    async viewOrderDetail(order) {
        try {
            const { ordersInfo } = await this.pos.data.call(
                "pos.order",
                "search_paid_order_ids",
                [],
                {
                    config_id: this.pos.config.id,
                    domain: [['id', '=', order.id]],
                    limit: 1,
                    offset: 0,
                }
            );

            if (ordersInfo.length > 0) {
                const orderId = ordersInfo[0][0];
                await this.pos.data.read("pos.order", [orderId]);
                await this.pos.data.searchRead(
                    "pos.order.line",
                    [["order_id", "=", orderId]],
                    [],
                );
                const fullOrderData = this.pos.models["pos.order"].get(orderId);

                if (fullOrderData) {
                    const order_limit_infor = {
                        'can_refund': order.can_refund,
                        'limit_day': order.limit_day,
                        'date_order': order.date_order,
                        'refunded_order_id': order.refunded_order_id ? order?.refunded_order_id[0] : order.refunded_order_id
                    }
                    this.state.selectedOrder = fullOrderData;
                    this.showRefundOptions(fullOrderData, order_limit_infor);
                } else {
                    throw new Error("Order not found in cache");
                }
            } else {
                throw new Error("Order not found");
            }
        } catch (error) {
            console.error("Error loading order details:", error);
            this.dialog.add(AlertDialog, {
                title: _t("Error"),
                body: _t("Could not load order details."),
            });
        }
    }

    showRefundOptions(order, order_limit_infor) {
        console.log('order show details', order);
        this.dialog.add(RefundOptionsDialog, {
            order: order,
            order_limit_infor: order_limit_infor,
            onViewDetails: this.onViewOrderDetails.bind(this)
        });
    }

    onViewOrderDetails(order) {
        this.pos.orderDetails(order);
    }

    // Utility methods
    getFilteredOrderList() {
        return this.state.orders;
    }

    getDate(order) {
        return order.date_order.toLocaleString();
    }

    getTotal(order) {
        return this.env.utils.formatCurrency(order.amount_total);
    }

    getPartner(order) {
        return order.partner_id ? order.partner_id[1] : "";
    }

    getCashier(order) {
        return order.employee_id ? order.employee_id[1] : order.cashier;
    }

    getConfig(order) {
        return order.config_id ? order.config_id[1] : "";
    }

    getStatus(order) {
        const statusMap = {
            'draft': _t("New"),
            'paid': _t("Paid"),
            'done': _t("Posted"),
            'invoiced': _t("Invoiced"),
            'cancel': _t("Cancelled")
        };
        return statusMap[order.state] || order.state;
    }

    isHighlighted(order) {
        return this.state.selectedOrder?.id === order.id;
    }

    getSearchBarConfig() {
        return {
            searchFields: new Map(
                Object.entries(this._getSearchFields()).map(([key, val]) => [key, val.displayName])
            ),
            filter: {
                show: false,
                options: new Map()
            },
            defaultSearchDetails: this.state.search,
            defaultFilter: null,
        };
    }

    getNbrPages() {
        return Math.ceil(this.state.totalCount / NBR_BY_PAGE);
    }

    getPageNumber() {
        return this.state.totalCount ? `${this.state.page}/${this.getNbrPages()}` : '1/1';
    }

    // Private methods
    _getSearchFields() {
        return {
            RECEIPT_NUMBER: {
                repr: (order) => order.pos_reference || order.name,
                displayName: _t("Receipt Number"),
                modelField: "pos_reference",
            },
            ORDER_NUMBER: {
                repr: (order) => order.name,
                displayName: _t("Order Number"),
                modelField: "name",
            },
            DATE: {
                repr: (order) => this.getDate(order),
                displayName: _t("Date"),
                modelField: "date_order",
                formatSearch: (searchTerm) => {
                    const includesTime = searchTerm.includes(":");
                    let parsedDateTime;
                    try {
                        parsedDateTime = parseDateTime(searchTerm);
                    } catch {
                        return searchTerm;
                    }
                    if (includesTime) {
                        return parsedDateTime.toUTC().toFormat("yyyy-MM-dd HH:mm:ss");
                    } else {
                        return parsedDateTime.toFormat("yyyy-MM-dd");
                    }
                },
            },
            PARTNER: {
                repr: (order) => this.getPartner(order),
                displayName: _t("Customer"),
                modelField: "partner_id.name",
            },
            CONFIG: {
                repr: (order) => this.getConfig(order),
                displayName: _t("Point of Sale"),
                modelField: "config_id.name",
            },
        };
    }

    _computeSearchDomain() {
        const { fieldName, searchTerm } = this.state.search;
        if (!searchTerm) return [];

        const searchField = this._getSearchFields()[fieldName];
        return searchField?.modelField
            ? [[searchField.modelField, "ilike", `%${searchTerm}%`]]
            : [];
    }

    async _fetchSystemOrders() {
        if (this.get_status_hide_list) {
            const { searchTerm } = this.state.search
            if (!searchTerm) {
                this.state.orders = []
                this.state.totalCount = 0
                return
            }
        }
        this.state.loading = true;
        try {
            const domain = this._computeSearchDomain();
            const offset = (this.state.page - 1) * NBR_BY_PAGE;

            const result = await this.pos.data.call(
                "pos.order",
                "search_system_paid_orders_full",
                [domain],
                {
                    limit: NBR_BY_PAGE,
                    offset: offset
                }
            );

            this.state.orders = result.orders || [];
            this.state.totalCount = result.total_count || 0;

            console.log("Fetched system orders:", this.state.orders);

        } catch (error) {
            console.error("Error fetching system orders:", error);
            this.dialog.add(AlertDialog, {
                title: _t("Error"),
                body: _t("Could not fetch orders from the system."),
            });
        } finally {
            this.state.loading = false;
        }
    }
    getDeadlineDate(order) {
        if (!order.date_order || !order.limit_day) {
            return null;
        }
        const orderDate = new Date(order.date_order);
        orderDate.setHours(0, 0, 0, 0);
        // hạn cuối = ngày đặt hàng + số ngày giới hạn
        orderDate.setDate(orderDate.getDate() + order.limit_day);
        return orderDate;
    }
    get_messages_note(order) {
        const deadline = this.getDeadlineDate(order);
        const deadlineText = deadline
            ? _t('Deadline: ') + `${deadline.toLocaleDateString("vi-VN")}`
            : '';

        return deadlineText
    }
}

registry.category("pos_pages").add("SystemOrdersScreen", {
    name: "SystemOrdersScreen",
    component: SystemOrdersScreen,
    route: `/pos/ui/${odoo.pos_config_id}/order_all`,
    params: {},
});