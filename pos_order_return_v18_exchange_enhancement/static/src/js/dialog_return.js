/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { RefundOptionsDialog } from "@pos_order_return_v18/screen/dialog_return/dialog_return";
import { _t } from '@web/core/l10n/translation';

patch(RefundOptionsDialog.prototype, {
    setup() {
        super.setup(...arguments)
        console.log("Exchange");
    },

    get enableButtonExchange() {
        const order = this?.props?.order
        const config_id = order?.config_id || order.config
        if (config_id?.enable_exchange_pos) {
            return true
        }
        return false
    },

    async onConfirmExchange() {
        this.onConfirmRefund(true)
    },

    async onConfirmRefund(isExchange) {
        if (this.selectedLinesCount === 0) {
            return;
        }

        try {
            const refundData = [];
            for (const line of this.refundableLines) {
                const lineId = this.getLineId(line);
                const qty = this.state.refundQuantities[lineId] || 0;
                let price_unit = undefined
                const pricelist_id = line.order_id.pricelist_id
                if (!!pricelist_id){
                    price_unit = line.price_without_tax_before_discount
                }else{
                    price_unit = line.lst_price
                }
                if (qty > 0) {
                    refundData.push({
                        originalLine: line,
                        line_id: line.id,
                        product_id: line.product_id,
                        qty: qty,
                        price_unit: price_unit,
                        discount: this.getLineDiscount(line),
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
    },

    async createRefundOrder(refundData, isExchange) {
        const order = this.props?.order;
        const partner = order?.get_partner();

        const destinationOrder = this.getEmptyOrder(partner);

        if (this.props.order.fiscal_position_id) {
            destinationOrder.update({
                fiscal_position_id: this.props.order.fiscal_position_id
            });
        }

        destinationOrder.takeaway = this.props.order.takeaway || false

        for (const refundItem of refundData) {
            const originalLine = this.findOriginalOrderLine(refundItem.originalLine);

            this.pos.models["pos.order.line"].create({
                qty: -refundItem.qty,
                price_unit: refundItem.price_unit,
                product_id: refundItem.product_id,
                order_id: destinationOrder,
                discount: refundItem.discount,
                tax_ids: refundItem.tax_ids.map((tax) => ["link", tax]),
                refunded_orderline_id: originalLine,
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
    },

    get isShowRefundApproval() {
        return super.isShowRefundApproval
    },

    isRefund(){
        return super.isRefund()
    }

})