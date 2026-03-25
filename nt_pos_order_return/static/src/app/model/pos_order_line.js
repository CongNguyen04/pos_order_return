/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { PosOrderline } from "@point_of_sale/app/models/pos_order_line";
import { Orderline } from "@point_of_sale/app/generic_components/orderline/orderline";
import { PROMOTION_TYPES } from "../../constants/promotion_constants"
import { accountTaxHelpers } from "@account/helpers/account_tax";

patch(Orderline, {
    props: {
        ...Orderline.props,
        line: {
            ...Orderline.props.line,
            shape: {
                ...Orderline.props.line.shape,
                price_subtotal_incl: { type: Number, optional: true },
                discount_amount_on_specific_product: { type: Number, optional: true },
                discount_cash_amount_on_cheapest_product: { type: Number, optional: true },
                discount_cash_amount_on_specific_product: { type: Number, optional: true },
                qty_new: { type: Number, optional: true },
                trigger_barcode: { type: String, optional: true },
                trigger_default_code: { type: String, optional: true },
                default_code: { type: String, optional: true },
                pos_global_discount: { type: Boolean, optional: true },
            }
        }
    }
})

patch(PosOrderline.prototype, {
    getDisplayData() {
        const data = super.getDisplayData()
        let trigger_product = {}
        let trigger_barcode = ''
        let trigger_default_code = ''
        const reward_product_ids = this?.reward_id?.reward_product_ids

        if (this.is_reward_line && this?.reward_id?.program_id?.program_type == PROMOTION_TYPES.BUY_X_GET_Y) {
            if (reward_product_ids.length > 0) {
                trigger_product = reward_product_ids[0]
            }
            trigger_barcode = trigger_product?.barcode || ''
            trigger_default_code = trigger_product?.default_code || ''
        }

        const default_code = this?.product_id?.default_code || ''
        const qty_old = this.qty || ''

        return {
            ...data,
            price_subtotal_incl: this.price_subtotal_incl || 0,
            discount: String(this.get_discount()) || '',
            discount_amount_on_specific_product: this.discount_amount_on_specific_product || 0,
            discount_cash_amount_on_cheapest_product: this.discount_cash_amount_on_cheapest_product || 0,
            discount_cash_amount_on_specific_product: this.discount_cash_amount_on_specific_product || 0,
            default_code: default_code || '',
            trigger_barcode: trigger_barcode || '',
            trigger_default_code: trigger_default_code || '',
            qty_new: Number(qty_old),
            pos_global_discount: this?.pos_global_discount
        }
    },

    get_all_prices_not_round(qty = this.get_quantity()) {
        const company = this.company;
        const product = this.get_product();
        const taxes = this.tax_ids || product.taxes_id;
        const baseLine = accountTaxHelpers.prepare_base_line_for_taxes_computation(
            this,
            this.prepareBaseLineForTaxesComputationExtraValues({
                quantity: qty,
                tax_ids: taxes,
            })
        );
        accountTaxHelpers.add_tax_details_in_base_line(baseLine, company, {
            rounding_method: "round_globally"
        });

        const baseLineNoDiscount = accountTaxHelpers.prepare_base_line_for_taxes_computation(
            this,
            this.prepareBaseLineForTaxesComputationExtraValues({
                quantity: qty,
                tax_ids: taxes,
                discount: 0.0,
            })
        );
        accountTaxHelpers.add_tax_details_in_base_line(baseLineNoDiscount, company, {
            rounding_method: "round_globally"
        });

        return {
            priceWithTax: baseLine.tax_details.raw_total_included_currency,
            priceWithoutTax: baseLine.tax_details.raw_total_excluded_currency,
            priceWithTaxBeforeDiscount: baseLineNoDiscount.tax_details.raw_total_included_currency,
            priceWithoutTaxBeforeDiscount: baseLineNoDiscount.tax_details.raw_total_excluded_currency,
            tax:
                baseLine.tax_details.raw_total_included_currency -
                baseLine.tax_details.raw_total_excluded_currency,
        };
    },
    
    set_quantity(quantity, keep_price) {
        if (this.refunded_orderline_id) {
            const inputQty = Math.abs(quantity || 0);
            const maxQty = Math.abs(this.refunded_orderline_id.qty || 0);

            if (inputQty > maxQty) {
                return {
                    title: _t("Quantity not allowed"),
                    body: _t(`The maximum returnable quantity is `) + `${maxQty}`,
                }
            }

            quantity = -inputQty;
        }

        return super.set_quantity(quantity, keep_price);
    },
})
