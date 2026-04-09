/** @odoo-module **/
import { patch } from "@web/core/utils/patch";
import { PosOrderline } from "@point_of_sale/app/models/pos_order_line";
import {_t} from "@web/core/l10n/translation";
import { PROMOTION_TYPES } from "../../constants/promotion_constants"
import { accountTaxHelpers } from "@account/helpers/account_tax";

patch(PosOrderline.prototype, {
    get_all_prices_not_round(qty = this.get_quantity()) {
        const company = this.company;
        const product = this.getProduct();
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
    
    setQuantity(quantity, keep_price) {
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

        return super.setQuantity(quantity, keep_price);
    },
})
