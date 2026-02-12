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
    static template = "pos_order_return_v18.RefundOptionsDialog";
    static components = { Dialog };
    static props = {
        order: Object,
        onViewDetails: Function,
        close: Function,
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
                const price_without_tax_before_discount = line.get_all_prices_not_round(1).priceWithoutTaxBeforeDiscount
                return {
                    ...line,
                    price_unit_with_discount: price_unit_with_discount,
                    lst_price: lst_price,
                    program_type: program_type,
                    gift_qty: undefined,
                    price_subtotal_incl_unrounded: price_subtotal_incl_unrounded,
                    price_subtotal_after_discount_percent: price_subtotal_after_discount_percent,
                    price_without_tax_before_discount: price_without_tax_before_discount
                };
            });

            for (const line of order_lines) {
                if (line.program_type === 'buy_x_get_y') {
                    console.log(line);
                    const reward_product_ids = line.reward_id?.reward_product_ids
                    let reward_barcode = undefined
                    let reward_default_code = undefined
                    if (reward_product_ids.length > 0) {
                        reward_barcode = reward_product_ids[0].barcode
                        reward_default_code = reward_product_ids[0].default_code
                    }
                    for (const l of order_lines) {
                        if (
                            l?.product_id?.barcode === reward_barcode ||
                            l?.product_id?.default_code == reward_default_code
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
        if (line.qty <= 0 || this.getMaxRefundQty(line) == 0) {
            return true
        }
        return false
    }

    getMaxRefundQty(line) {
        const qty = this.getLineQty(line);
        const refundedQty = this.getRefundedQty(line);
        return qty - refundedQty;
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

    get totalRefundAmount() {
        let total = 0;
        for (const line of this.refundableLines) {
            const lineId = this.getLineId(line);
            const qty = (this.state.refundQuantities[lineId] - (line.is_blocked_reward_limit ? 0 : (line.gift_qty || 0))) || 0;
            if (qty > 0) {
                const price = this.getLinePrice(line);
                const data = this.computeLineDiscountData(line)
                total += qty * price * (1 - data.effective_discount / 100);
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
        const orderLineFilter = this.getOrderLines().filter(line => line.is_global_discount !== true)
        const order_subtotal = orderLineFilter.reduce((total, line) => {
            const price_after_discount = line.get_all_prices_not_round(line.qty).priceWithTaxBeforeDiscount
            return total + price_after_discount
        }, 0)

        // Phân bổ giảm giá toàn đơn
        const allocated_global_discount = order_subtotal > 0
            ? Number(((subtotal_after_discount_percent - total_discount_product) / order_subtotal).toFixed(4)) * total_global_discount
            : 0

        // Tổng tiền giảm cho line này
        const total_line_discount = total_discount_product + Number(allocated_global_discount.toFixed(4))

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

    calculateLineSubtotal(line) {
        const lineId = this.getLineId(line);
        const qty = this.state.refundQuantities[lineId] > 0 ? ((this.state.refundQuantities[lineId] - (line.is_blocked_reward_limit ? 0 : (line.gift_qty || 0))) || 0) : (this.state.refundQuantities[lineId] || 0);
        const price = this.getLinePrice(line);
        const data = this.computeLineDiscountData(line)
        return qty * price * (1 - Number(data.effective_discount.toFixed(2)) / 100);
    }

    async onConfirmRefund() {
        if (this.selectedLinesCount === 0) {
            return;
        }

        try {
            // Prepare refund data
            const refundData = [];
            for (const line of this.refundableLines) {
                const lineId = this.getLineId(line);
                const qty = this.state.refundQuantities[lineId] || 0;
                let price_unit = undefined
                const pricelist_id = line.order_id.pricelist_id
                if (!!pricelist_id) {
                    price_unit = line.price_without_tax_before_discount
                } else {
                    price_unit = line.lst_price
                }
                if (qty > 0) {
                    refundData.push({
                        originalLine: line,  // Keep reference to original line
                        line_id: line.id,
                        product_id: line.product_id,
                        qty: qty,
                        gift_qty: line.gift_qty,
                        price_unit: line.lst_price,
                        discount: this.getLineDiscount(line),
                        tax_ids: line.tax_ids || []
                    });
                }
            }

            // Create refund order directly
            await this.createRefundOrder(refundData);
            this.props.close();

        } catch (error) {
            console.error("Refund error:", error);
            this.dialog.add(AlertDialog, {
                title: _t("Refund Error"),
                body: _t("An error occurred while processing the refund: ") + error.message,
            });
        }
    }

    async createRefundOrder(refundData) {
        // Get partner from original order
        const order = this.props?.order;
        const partner = order?.get_partner();

        // Find or create empty order
        const destinationOrder = this.getEmptyOrder(partner);

        // Set order properties
        if (this.props.order.fiscal_position_id) {
            destinationOrder.update({
                fiscal_position_id: this.props.order.fiscal_position_id
            });
        }

        destinationOrder.takeaway = this.props.order.takeaway || false;

        // Add refund lines with proper linking
        for (const refundItem of refundData) {
            // Find the original orderline in POS models
            const originalLine = this.findOriginalOrderLine(refundItem.originalLine);
            const qty = refundItem.qty;
            const giftQty = refundItem.gift_qty || 0;
            const payableQty = qty - giftQty;
            const baseDiscount = refundItem.discount || 0;

            const effectiveDiscount =
                (1 - (1 - baseDiscount / 100) * (payableQty / qty)) * 100;

            this.pos.models["pos.order.line"].create({
                qty: -refundItem.qty, // Negative quantity for refund
                price_unit: refundItem.price_unit,
                product_id: refundItem.product_id,
                order_id: destinationOrder,
                discount: effectiveDiscount.toFixed(2),
                tax_ids: refundItem.tax_ids.map((tax) => ["link", tax]),
                refunded_orderline_id: originalLine, // CRITICAL: Link to original line
                pack_lot_ids: originalLine?.pack_lot_ids?.map((packLot) => ["link", packLot]) || [],
                price_type: "automatic",
            });
        }

        // Set partner if needed
        if (partner && !destinationOrder.get_partner()) {
            destinationOrder.set_partner(partner);
        }

        // Set as current order
        if (this.pos.get_order().uuid !== destinationOrder.uuid) {
            this.pos.set_order(destinationOrder);
        }

        // Close system orders screen and go to product screen
        // this.pos.showScreen('ProductScreen');
        this.pos.pay();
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
        return ""
    }

    onViewDetails() {
        this.props.onViewDetails(this.props.order);
        this.props.close();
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
