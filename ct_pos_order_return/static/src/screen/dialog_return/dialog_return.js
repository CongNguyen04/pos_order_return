/** @odoo-module **/
import { Component, useState } from "@odoo/owl";
import { Dialog } from "@web/core/dialog/dialog";
import { _t } from "@web/core/l10n/translation";
import { useService } from "@web/core/utils/hooks";
import { usePos } from "@point_of_sale/app/store/pos_hook";
import { AlertDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { parseUTCString } from "@point_of_sale/utils";
import { formatDateTime } from "@web/core/l10n/dates";

export class RefundOptionsDialog extends Component {
    static template = "ct_pos_order_return.RefundOptionsDialog";
    static components = { Dialog };
    static props = {
        order: Object,
        onViewDetails: Function,
        close: Function,
        order_limit_infor: Object
    };

    setup() {
        this.pos = usePos();
        this.dialog = useService("dialog");

        this.state = useState({
            selectedLines: new Set(),
            refundQuantities: {},
        });

        // Initialize refund quantities
        const lines = this.getOrderLines();
        for (const line of lines) {
            const lineId = this.getLineId(line);
            this.state.refundQuantities[lineId] = 0;
        }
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
    }

    get title_dialog() {
        return _t('Refund Order')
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

    getOrderLines() {
        if (this.props?.order?.get_orderlines) {
            return this.props.order?.get_orderlines();
        }
        return [];
    }

    isRewardOrderLine(line) {
        if (
            (
                line.is_reward_line &&
                line.is_global_discount == true &&
                line?.reward_id?.program_id?.program_type !== "gift_card"
            ) ||
            line.pos_global_discount == true
        ) {
            return true
        }
        return false
    }

    getLineId(line) {
        return line.uuid || line.id;
    }

    getLineQty(line) {
        return line.qty || 0;
    }

    getRefundedQty(line) {
        return line.refunded_qty || 0;
    }

    getLinePrice(line) {
        return line?.price_unit_with_discount || 0;
    }

    getLineDiscount(line) {
        const data = this.computeLineDiscountData(line)
        return data.effective_discount.toFixed(2)
    }

    getProductName(line) {
        if (line.product_id) {
            return line?.product_barcode == false ? line?.full_product_name : `[${line.product_barcode}] - ${line.full_product_name}`;
        }
        return 'Unknown Product';
    }

    getDate() {
        return formatDateTime(parseUTCString(this.props.order.date_order));
    }

    getPartnerName() {
        if (this.props.order.get_partner_name) {
            return this.props.order.get_partner_name();
        }
        return 'Guest';
    }

    getOrderTotal() {
        if (this.props.order.get_total_with_tax) {
            return this.props.order.get_total_with_tax();
        }
        return this.props.order.amount_total || 0;
    }

    get refundableLines() {
        let order_lines = this.getOrderLines();
        const config = this.env?.services?.pos?.config
        if (order_lines) {
            // Clone để tránh mutate object gốc
            order_lines = order_lines.map(line => {
                console.log("Clone line:", line);
                let price_unit_with_discount = undefined
                if (config.iface_tax_included === 'total') {
                    price_unit_with_discount = line.get_all_prices_not_round(1).priceWithTaxBeforeDiscount
                } else {
                    price_unit_with_discount = line.get_all_prices_not_round(1).priceWithoutTaxBeforeDiscount
                }
                const price_subtotal_incl_unrounded = line.get_all_prices_not_round(line.qty).priceWithTaxBeforeDiscount
                const price_subtotal_after_discount_percent = line.get_all_prices_not_round(line.qty).priceWithTax
                const lst_price = line?.product_id.lst_price
                const program_type = line?.reward_id?.program_id?.program_type
                return {
                    ...line,
                    price_unit_with_discount: price_unit_with_discount,
                    lst_price: lst_price,
                    program_type: program_type,
                    gift_qty: undefined,
                    price_subtotal_incl_unrounded: price_subtotal_incl_unrounded,
                    price_subtotal_after_discount_percent: price_subtotal_after_discount_percent,
                };
            });

            for (const line of order_lines) {
                if (line.program_type === 'buy_x_get_y') {
                    console.log(line);
                    const reward_product_ids = line.reward_id?.reward_product_ids
                    let product_id = undefined
                    if (reward_product_ids.length > 0) {
                        product_id = reward_product_ids[0].id
                    }
                    for (const l of order_lines) {
                        if (
                            l?.product_id?.id === product_id
                        ) {
                            l.program_type = 'buy_x_get_y'
                            l.gift_qty = line.qty
                        }
                    }
                }
            }
        }

        return order_lines.filter(line => this.canRefundLine(line));
    }

    get rewardOrderLine() {
        return this.getOrderLines().filter(line => this.isRewardOrderLine(line))
    }

    canRefundLine(line) {
        if (line.is_reward_line || line.pos_global_discount) {
            return false;
        }
        return true;
    }

    get statusDisabled() {
        return this.getOrderLines().every(line => this.onCheckDisabledInput(line))
    }

    onCheckDisabledInput(line) {
        const order = this?.props?.order
        const is_order_blocked_discount_loyalty = order?.is_blocked_discount_loyalty
        if (line.is_blocked_discount_loyalty) {
            return true
        }
        if (line.is_blocked_reward) {
            return true
        }
        if (is_order_blocked_discount_loyalty) {
            return true
        }
        const is_blocked_product_return_pos = line?.product_id?.is_blocked_return_pos
        if (is_blocked_product_return_pos === true) {
            return true
        }
        if (line.qty <= 0 || this.getMaxRefundQty(line) == 0) {
            return true
        }
        const type_order = this.get_order_waring_type;
        if (type_order === 'expired') {
            return true;
        }
        const is_blocked_category_return_pos = line?.product_id?.categ_id?.is_blocked_return_pos
        if (is_blocked_category_return_pos === true) {
            return true
        }
        const refund_cancel = order?.refund_cancel
        if (refund_cancel) {
            return true
        }
        return false
    }

    getMaxRefundQty(line) {
        if (line.program_type == 'buy_x_get_y' && line.is_blocked_reward_limit) {
            const qty = this.getLineQty(line);
            const refundedQty = this.getRefundedQty(line);
            const gift_qty = line.gift_qty
            return qty - gift_qty - refundedQty;
        } else {
            const qty = this.getLineQty(line);
            const refundedQty = this.getRefundedQty(line);
            return qty - refundedQty;
        }
    }

    onLineSelect(line, isSelected) {
        const lineId = this.getLineId(line);
        if (isSelected) {
            this.state.selectedLines.add(lineId);
            // Set default quantity to max refundable
            this.state.refundQuantities[lineId] = this.getMaxRefundQty(line);
        } else {
            this.state.selectedLines.delete(lineId);
            this.state.refundQuantities[lineId] = 0;
        }
    }

    onQuantityChange(line, quantity, ev) {
        const lineId = this.getLineId(line);
        const maxQty = this.getMaxRefundQty(line);
        const rawQty = parseFloat(quantity);
        const qty = Math.min(Math.max(0, isNaN(rawQty) ? 0 : rawQty), maxQty);

        // force update state để re-render
        this.state.refundQuantities = {
            ...this.state.refundQuantities,
            [lineId]: qty,
        };

        // đồng bộ lại input hiển thị
        if (ev) {
            ev.target.value = qty;
        }

        // update selectedLines
        if (qty > 0) {
            this.state.selectedLines.add(lineId);
        } else {
            this.state.selectedLines.delete(lineId);
        }
    }

    onSelectAll() {
        this.state.selectedLines.clear();
        for (const line of this.refundableLines) {
            if (!this.onCheckDisabledInput(line)) {
                const lineId = this.getLineId(line);
                this.state.selectedLines.add(lineId);
                this.state.refundQuantities[lineId] = this.getMaxRefundQty(line);
            }
        }
    }

    onDeselectAll() {
        this.state.selectedLines.clear();
        for (const line of this.refundableLines) {
            const lineId = this.getLineId(line);
            this.state.refundQuantities[lineId] = 0;
        }
    }

    get selectedLinesCount() {
        return this.state.selectedLines.size;
    }

    calculateLineSubtotalForRefund(line, refund_qty) {
        if (refund_qty <= 0) return 0;

        const original_qty = line.qty;
        const original_gift_qty = line.gift_qty || 0;
        const original_payable_qty = original_qty - (line.is_blocked_reward_limit ? 0 : original_gift_qty);

        const refund_gift_qty = (refund_qty / original_qty) * original_gift_qty;
        const refund_payable_qty = refund_qty - (line.is_blocked_reward_limit ? 0 : refund_gift_qty);

        if (refund_payable_qty <= 0) return 0;

        // Lấy giá cuối cùng từ line gốc
        const data = this.computeLineDiscountData(line);

        // Tính theo tỷ lệ
        return (data.final_line_price * refund_payable_qty) / original_payable_qty;
    }

    get totalRefundAmount() {
        let total = 0;

        for (const line of this.refundableLines) {
            const lineId = this.getLineId(line);
            const refund_qty = this.state.refundQuantities[lineId] || 0;

            if (refund_qty > 0) {
                total += this.calculateLineSubtotalForRefund(line, refund_qty);
            }
        }

        return total;
    }

    totalRewardOrderLine() {
        return this?.rewardOrderLine?.reduce((total, line) => total + Math.abs(line.price_subtotal_incl), 0)
    }

    computeLineDiscountData(line) {
        const qty = (line.qty - (line.is_blocked_reward_limit ? 0 : (line.gift_qty || 0))) || 0
        const price_unit = line?.price_unit_with_discount
        const total_global_discount = this.totalRewardOrderLine() || 0
        const discount_percent = line.discount
        const discount_amount_on_specific_product = line.discount_amount_on_specific_product
        const discount_cash_amount_on_cheapest_product = line.discount_cash_amount_on_cheapest_product
        const discount_cash_amount_on_specific_product = line.discount_cash_amount_on_specific_product
        const total_discount_product = discount_amount_on_specific_product + discount_cash_amount_on_cheapest_product + discount_cash_amount_on_specific_product

        // Tổng giá trị line sau discount_percent
        const subtotal_after_discount_percent = line.price_subtotal_after_discount_percent

        // Tính order_subtotal (tổng đơn sau discount_percent của tất cả line)
        const orderLineFilter = this.getOrderLines().filter(line => line.is_global_discount !== true && line.pos_global_discount !== true)
        const order_subtotal = orderLineFilter.reduce((total, line) => {
            const price_after_discount = line.get_all_prices_not_round(line.qty).priceWithTax
            return total + price_after_discount
        }, 0)

        // Phân bổ giảm giá toàn đơn
        const allocated_global_discount = order_subtotal > 0
            ? Number(((subtotal_after_discount_percent - total_discount_product) / order_subtotal)) * total_global_discount
            : 0

        // Tổng tiền giảm cho line này
        const total_line_discount = total_discount_product + Number(allocated_global_discount)

        // Giá cuối cùng của line
        const final_line_price = subtotal_after_discount_percent - total_line_discount

        // % giảm giá cuối cùng (so với giá gốc)
        const effective_discount_percent = subtotal_after_discount_percent > 0
            ? ((line.price_subtotal_incl_unrounded - final_line_price) / (line.price_subtotal_incl_unrounded)) * 100
            : 0
        let effective_discount = undefined
        if (discount_percent > 0) {
            effective_discount = effective_discount_percent
        } else {
            effective_discount = this.truncate(effective_discount_percent, 2)
        }
        return {
            effective_discount,
            final_line_price,
        }
    }

    computeRefundDiscount(line, refund_qty) {
        const original_qty = line.qty;
        const gift_qty = line.gift_qty || 0;
        const original_payable_qty = original_qty - (line.is_blocked_reward_limit ? 0 : gift_qty);
        const refund_gift_qty = (refund_qty / original_qty) * gift_qty;
        const refund_payable_qty = refund_qty - (line.is_blocked_reward_limit ? 0 : refund_gift_qty);

        // Nếu không có qty payable, return 100% discount
        if (refund_payable_qty <= 0) {
            return 100;
        }

        //Tính discount theo CHÍNH XÁC logic của computeLineDiscountData
        const price_unit = line.price_unit_with_discount;
        const discount_percent = line.discount || 0;

        // Các loại discount amount
        const discount_amount_on_specific = line.discount_amount_on_specific_product || 0;
        const discount_cash_on_cheapest = line.discount_cash_amount_on_cheapest_product || 0;
        const discount_cash_on_specific = line.discount_cash_amount_on_specific_product || 0;
        const total_discount_product = discount_amount_on_specific + discount_cash_on_cheapest + discount_cash_on_specific;

        // Giá sau discount percent
        const subtotal_after_discount_percent = line.price_subtotal_after_discount_percent;

        // Tính order_subtotal để phân bổ global discount
        const orderLineFilter = this.getOrderLines().filter(line => line.is_global_discount !== true && line.pos_global_discount !== true)
        const order_subtotal = orderLineFilter.reduce((total, l) => {
            const price_after_discount = l.get_all_prices_not_round(l.qty).priceWithTax;
            return total + price_after_discount;
        }, 0);

        // Global discount
        const total_global_discount = this.totalRewardOrderLine() || 0;

        // Phân bổ global discount cho line này
        const allocated_global_discount = order_subtotal > 0
            ? ((subtotal_after_discount_percent - total_discount_product) / order_subtotal) * total_global_discount
            : 0;

        // Tổng discount cho line gốc
        const total_line_discount = total_discount_product + allocated_global_discount;

        // Giá cuối cùng của line gốc
        const final_line_price = subtotal_after_discount_percent - total_line_discount;

        // Tính % discount effective cho ORIGINAL LINE
        const original_subtotal_incl = line.price_subtotal_incl_unrounded;
        const effective_discount_original = original_subtotal_incl > 0
            ? ((original_subtotal_incl - final_line_price) / original_subtotal_incl) * 100
            : 0;

        // Điều chỉnh discount cho REFUND QTY (có gift)
        if (gift_qty > 0 && refund_qty !== original_qty) {
            // Tỷ lệ payable trong refund
            const refund_payable_ratio = refund_payable_qty / refund_qty;

            // Tỷ lệ payable trong original
            const original_payable_ratio = original_payable_qty / original_qty;

            // Discount effective cho refund
            const discount_multiplier = (1 - effective_discount_original / 100);
            const adjusted_multiplier = discount_multiplier * (original_payable_ratio / refund_payable_ratio);
            const refund_discount = (1 - adjusted_multiplier) * 100;

            return Math.max(0, Math.min(100, refund_discount));
        }

        // Không có gift hoặc refund full dùng discount gốc
        return effective_discount_original;
    }

    calculateLineSubtotal(line) {
        const lineId = this.getLineId(line);
        const refund_qty = this.state.refundQuantities[lineId] || 0;
        return this.calculateLineSubtotalForRefund(line, refund_qty);
    }
    async onConfirmRefund(isExchange) {
        if (this.selectedLinesCount === 0) {
            return;
        }

        try {
            const refundData = [];
            for (const line of this.refundableLines) {
                const lineId = this.getLineId(line);
                const refund_qty = this.state.refundQuantities[lineId] || 0;

                if (refund_qty > 0) {
                    // Lấy thông tin gốc từ line
                    let price_unit = undefined;
                    const pricelist_id = line.order_id.pricelist_id;
                    if (!!pricelist_id) {
                        price_unit = line.price_unit;  // Giá GỐC từ pricelist
                    } else {
                        price_unit = line.lst_price;   // Giá niêm yết
                    }

                    //QUAN TRỌNG: Tính discount cho REFUND QTY
                    const discount_for_refund = this.computeRefundDiscount(line, refund_qty);

                    refundData.push({
                        originalLine: line,
                        line_id: line.id,
                        product_id: line.product_id,
                        qty: refund_qty,
                        price_unit: price_unit,           // Giá GỐC
                        discount: discount_for_refund,    // Discount đã tính ĐÚNG
                        tax_ids: line.tax_ids || []
                    });
                }
            }

            await this.createRefundOrder(refundData, isExchange);
            this.props.close();

        } catch (error) {
            console.error("Refund error:", error);
            this.dialog.add(AlertDialog, {
                title: _t("Refund Error"),
                body: _t("An error occurred while processing the refund: ") + error.message,
            });
        }
    }

    async createRefundOrder(refundData, isExchange) {
        const order = this.props?.order;
        const partner = order?.get_partner();
        const destinationOrder = this.getEmptyOrder(partner);

        if (this.props.order.fiscal_position_id) {
            destinationOrder.update({
                fiscal_position_id: this.props.order.fiscal_position_id
            });
        }

        destinationOrder.takeaway = this.props.order.takeaway || false;

        // Tạo orderline với thông tin CHÍNH XÁC
        for (const refundItem of refundData) {
            const originalLine = this.findOriginalOrderLine(refundItem.originalLine);

            this.pos.models["pos.order.line"].create({
                qty: -refundItem.qty,                    // Số lượng âm (refund)
                price_unit: refundItem.price_unit,       // Giá GỐC từ pricelist/lst_price
                product_id: refundItem.product_id,
                order_id: destinationOrder,
                discount: refundItem.discount,           // Discount tính ĐÚNG logic
                tax_ids: refundItem.tax_ids.map((tax) => ["link", tax]),
                refunded_orderline_id: originalLine,     // Link về line gốc
                pack_lot_ids: originalLine?.pack_lot_ids?.map((packLot) => ["link", packLot]) || [],
                price_type: "automatic",
            });
        }

        if (partner && !destinationOrder.get_partner()) {
            destinationOrder.set_partner(partner);
        }

        if (this.pos.get_order().uuid !== destinationOrder.uuid) {
            this.pos.set_order(destinationOrder);
        }

        if (isExchange == true) {
            this.pos.showScreen('ProductScreen', {
                isExchange: true
            });
        } else {
            this.pos.pay();
        }
    }

    findOriginalOrderLine(lineData) {
        if (this.props.order?.lines) {
            return this.props.order.lines.find(l =>
                l.id === lineData.id || l.uuid === lineData.uuid
            );
        }
        return null;
    }

    getEmptyOrder(partner) {
        let emptyOrderForPartner = null;
        let emptyOrder = null;

        for (const order of this.pos.models["pos.order"].filter((order) => !order.finalized)) {
            if (order?.lines?.length === 0 && order.payment_ids.length === 0) {
                if (order.get_partner() === partner) {
                    emptyOrderForPartner = order;
                    break;
                } else if (!order.get_partner() && emptyOrder === null) {
                    emptyOrder = order;
                }
            }
        }
        return emptyOrderForPartner || emptyOrder || this.pos.add_new_order();
    }

    getTextBlockedProductCategory(line) {
        if (line.is_blocked_discount_loyalty) {
            return 'This product cannot be returned due to promotion'
        }
        if (line.is_blocked_reward) {
            return 'This product is a free reward and cannot be returned'
        }
        if (line.is_blocked_reward_limit) {
            return 'Only the purchased quantity of this product can be returned'
        }
        const is_blocked_return_pos = line?.product_id?.is_blocked_return_pos
        if (is_blocked_return_pos === true) {
            return _t("The product is blocked and cannot be refunded.")
        }
        const is_blocked_category_return_pos = line?.product_id?.categ_id?.is_blocked_return_pos
        console.log(is_blocked_category_return_pos);
        if (is_blocked_category_return_pos === true) {
            return _t("The product belongs to a restricted category and cannot be refunded.")
        }
        return ""
    }

    onViewDetails() {
        this.props.onViewDetails(this.props.order);
        this.props.close();
    }

    /**
     * Calculate the number of days since the order was placed
     * @param {Object} order - Order object
     * @returns {number} Number of days passed
    */
    getDaysFromOrder(order) {
        if (!order.date_order) {
            return 0;
        }

        const today = new Date();
        const orderDate = new Date(order.date_order);

        // Reset time to compare only by date
        today.setHours(0, 0, 0, 0);
        orderDate.setHours(0, 0, 0, 0);

        return Math.floor((today - orderDate) / (1000 * 60 * 60 * 24));
    }

    getDeadlineDate(order) {
        if (!order.date_order || !order.limit_day) {
            return null;
        }
        const orderDate = new Date(order.date_order);
        orderDate.setHours(0, 0, 0, 0);
        // Deadline = order date + limited days
        orderDate.setDate(orderDate.getDate() + order.limit_day);
        return orderDate;
    }

    /**
     * Calculate remaining or expired days
     * @param {Object} order - Order object
     * @returns {Object} Time limit information
     */
    getRefundTimeInfo(order) {
        // If the order has already been refunded => override
        if (order.refunded_order_id) {
            return {
                type: 'refunded',
                days: 0,
                daysPassed: this.getDaysFromOrder(order),
                deadline: null,
                message: _t('Refunded order'),
            };
        }

        const limitDay = order.limit_day || 0;
        const deadline = this.getDeadlineDate(order);
        const deadlineText = deadline
            ? _t(' (deadline: ') + `${deadline.toLocaleDateString("vi-VN")})`
            : '';

        if (limitDay === 0) {
            return {
                type: 'no_limit',
                days: 0,
                deadline: null,
                message: '',
            };
        }

        const daysPassed = this.getDaysFromOrder(order);
        const remainingDays = limitDay - daysPassed;

        if (remainingDays > 0) {
            return {
                type: 'valid',
                days: remainingDays,
                daysPassed,
                deadline,
                message:
                    remainingDays === 1
                        ? _t('1 day left to request a refund ') + `${deadlineText}`
                        : `${remainingDays}` + _t(' days left to request a refund ') + `${deadlineText}`,
            };
        } else if (remainingDays === 0) {
            return {
                type: 'last_day',
                days: 0,
                daysPassed,
                deadline,
                message: _t(`Today is the last day to request a refund `) + `${deadlineText}`,
            };
        } else {
            const expiredDays = Math.abs(remainingDays);
            return {
                type: 'expired',
                days: expiredDays,
                daysPassed,
                deadline,
                message:
                    expiredDays === 1
                        ? _t(`The order is 1 day past the refund deadline `) + `${deadlineText}` + _t(` - Refund not allowed`)
                        : _t(`The order is `) + `${expiredDays}` + _t(' day ') + `${deadlineText}` + _t(' - Refund not allowed'),
            };
        }
    }

    /**
     * Get the refund warning message for the order - ALWAYS show the time info
     * @param {Object} order - Order object  
     * @returns {string} Warning text
     */
    getOrderWarningText(order) {
        const timeInfo = this.getRefundTimeInfo(order);

        // No time limit
        if (timeInfo.type === 'no_limit') {
            return '';
        }

        return timeInfo.message;
    }

    /**
     * Get the refund warning type for the order
     * @param {Object} order - Order object  
     * @returns {string} Warning type
     */
    getOrderWarningType(order) {
        const timeInfo = this.getRefundTimeInfo(order);
        return timeInfo.type;
    }

    get get_order_warning_text() {
        return this.getOrderWarningText(this?.props?.order_limit_infor);
    }

    get get_order_waring_type() {
        return this.getOrderWarningType(this?.props?.order_limit_infor);
    }

    get enableButtonExchange() {
        const company_id = this?.pos?.company
        return company_id?.is_enabled_exchange
    }

    async onConfirmExchange() {
        this.onConfirmRefund(true)
    }

    get isShowRefundApproval() {
        const order = this.props?.order
        const config_id = order?.config_id
        const require_refund_approval = config_id?.require_refund_approval
        if (require_refund_approval) {
            return true
        }
        return false
    }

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
    }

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
    }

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
    }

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
    }

    get message_reject_reason() {
        const order = this.props?.order
        const messages = order?.reject_reason
        return messages || ""
    }

    get message_approved_reason() {
        const order = this.props?.order
        const refund_approved = order?.refund_approved
        if (refund_approved) {
            return true
        }
        return false
    }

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
    }

    handleApprovalReceived(payload) {
        if (payload.refund_approved) {
            this.props.order.refund_approved = payload.refund_approved
        } else if (payload.refund_cancel) {
            this.onDeselectAll()
            this.props.order.refund_cancel = payload.refund_cancel
            this.refundState.rejectReason = payload.reason
        }
        console.log("Yêu cầu hoàn tiền đã được phê duyệt!");
    }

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

    get text_messages_order_blocked_discount() {
        const order = this?.props?.order
        const is_order_blocked_discount_loyalty = order?.is_blocked_discount_loyalty
        if (is_order_blocked_discount_loyalty) {
            return 'This order cannot be returned due to promotion rules'
        }
    }

    get is_show_messages_order_blocked_discount() {
        const order = this?.props?.order
        const is_order_blocked_discount_loyalty = order?.is_blocked_discount_loyalty
        return is_order_blocked_discount_loyalty || false
    }

    formatCurrency(amount) {
        // Try multiple formatting methods
        if (this.env.utils?.formatCurrency) {
            return this.env.utils.formatCurrency(amount);
        }
        if (this.pos?.format_currency) {
            return this.pos.format_currency(amount);
        }
        // Fallback to simple formatting
        return new Intl.NumberFormat('vi-VN', {
            style: 'currency',
            currency: 'VND'
        }).format(amount);
    }

    formatProductQty(qty) {
        // Try multiple formatting methods
        if (this.env.utils?.formatProductQty) {
            return this.env.utils.formatProductQty(qty);
        }
        // Fallback to simple number formatting
        return qty.toFixed(2);
    }

    truncate(num, decimals) {
        const factor = Math.pow(10, decimals);
        return Math.floor(num * factor) / factor;
    }
}
