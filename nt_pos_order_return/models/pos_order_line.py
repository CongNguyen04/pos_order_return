# -*- coding: utf-8 -*-

from odoo import models, fields, api
import logging
from typing import Dict, List
from pydantic import BaseModel, Field, ConfigDict
from odoo.exceptions import ValidationError, UserError

_logger = logging.getLogger(__name__)

CHEAPEST = "cheapest"
PER_ORDER = "per_order"
FIXED_AMOUNT = "fixed_amount"
PERCENTAGE = "percentage"
FIXED = "fixed"


class OrderLineDiscountCalculationResult(BaseModel):
    """
    Pydantic model để chứa kết quả tính toán discount cho một order line
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)  # Pydantic V2 syntax
    line_id: int = Field(description="ID của order line")
    line: object = Field(
        description="Odoo order line object"
    )  # Không validate Odoo object
    percentage: float = Field(default=0.0, description="Discount percentage (%)")
    percentage_amount: float = Field(
        default=0.0, description="Discount amount from percentage (money)"
    )
    fixed: float = Field(default=0.0, description="Fixed amount discount")
    cheapest: float = Field(default=0.0, description="Cheapest product discount amount")
    reward_id: int = Field(description="ID của reward")
    source: str = Field(default="", description="Description of discount source")


class PosOrderLine(models.Model):
    _inherit = "pos.order.line"

    price_unit_not_tax = fields.Float(
        string="Price Unit (Not Tax)",
        compute="_compute_price_unit_not_tax",
        store=True,
        digits="Product Price",
        help="Price unit without tax, used for displaying in POS order lines.",
    )
    # Giảm giá theo % - áp dụng cho: product-specific, category
    discount_custom = fields.Float(
        string="Custom Discount (%)",
        help="Discount percentage applied to the line.",
        compute="_compute_custom_discount",
        store=True,
    )
    # Tiền được giảm của % sản phẩm cụ thể (luôn là tiền)
    discount_amount_on_specific_product = fields.Float(
        string="Specific Percent Product Discount",
        help="Discount amount for the specific percent product",
        compute="_compute_custom_discount",
        store=True,
        digits="Product Price",
    )
    # Giảm giá bằng TIỀN cho sản phẩm cụ thể
    discount_cash_amount_on_specific_product = fields.Float(
        string="Specific Amount Discount",
        help="Fixed amount discount for specific product per order",
        compute="_compute_custom_discount",
        store=True,
        digits="Product Price",
    )
    # Giảm giá cho sản phẩm RẺ NHẤT (luôn là tiền)
    discount_cash_amount_on_cheapest_product = fields.Float(
        string="Cheapest Product Discount",
        help="Discount amount for the cheapest product",
        compute="_compute_custom_discount",
        store=True,
        digits="Product Price",
    )
    pos_global_discount = fields.Boolean(
        string="This is a discount line applied directly on the POS for the entire order",
        default=False,
    )
    # Trường mới để lưu ID sản phẩm được giảm giá
    discount_product_id = fields.Many2one(
        "product.product",
        string="Discount Product",
        help="Product that receives the discount from reward program",
        compute="_compute_custom_discount",
        store=True,
    )
    discount_product_ids = fields.Many2many(
        "product.product",
        string="Discount Products",
        help="Products that receive discounts from reward program",
        compute="_compute_custom_discount",
        store=True,
    )
    is_global_discount = fields.Boolean(
        string="Global Discount", help="Is Global Discount applied to the line."
    )
    product_barcode = fields.Char(
        string="Barcode", related="product_id.barcode", store=True, readonly=True
    )
    is_blocked_discount_loyalty = fields.Boolean(
        string="Returns blocked for loyalty discounts", index=True
    )
    is_blocked_reward = fields.Boolean(
        string="Free reward products cannot be returned", index=True
    )
    is_blocked_reward_limit = fields.Boolean(
        string="Reward products can be returned with limits", index=True
    )
    notification_id = fields.Many2one(
        "pos.notification", string="Notification", ondelete="set null", index=True
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("reward_id") or vals.get("pos_global_discount"):
                reward = self.env["loyalty.reward"].browse(vals["reward_id"])
                if reward.program_type == "gift_card":
                    vals["is_global_discount"] = True
                else:
                    vals["is_global_discount"] = reward.is_global_discount
                    if reward.is_global_discount or vals.get("pos_global_discount"):
                        order = self.env["pos.order"].browse(vals["order_id"])
                        if order:
                            order._update_global_discount(vals, reward)

        return super().create(vals_list)

    @api.depends("price_unit", "tax_ids.amount")
    def _compute_price_unit_not_tax(self):
        for line in self:
            if line.price_unit and line.tax_ids:
                tax_amount = sum(tax.amount for tax in line.tax_ids)
                line.price_unit_not_tax = line.price_unit / (1 + tax_amount / 100)
            else:
                line.price_unit_not_tax = line.price_unit

    @api.model
    def _load_pos_data_fields(self, config_id):
        fields_list = super()._load_pos_data_fields(config_id)
        fields_list.extend(
            [
                "price_unit_not_tax",
                "tax_ids_after_fiscal_position",
                "is_reward_line",
                "discount_custom",
                "discount_amount_on_specific_product",  # NEW FIELD
                "discount_cash_amount_on_specific_product",
                "discount_cash_amount_on_cheapest_product",
                "discount_product_id",
                "discount_product_ids",
                "is_global_discount",
                "product_barcode",
                "pos_global_discount",
                "is_blocked_discount_loyalty",
                "is_blocked_reward",
                "is_blocked_reward_limit",
            ]
        )
        return fields_list

    @api.depends(
        "price_unit",
        "tax_ids.amount",
        "is_reward_line",
        "reward_id",
        "product_id",
        "order_id.lines",
    )
    def _compute_custom_discount(self):
        """Calculate custom discount with enhanced type safety using Pydantic"""
        orders = self.mapped("order_id")

        for order in orders:
            order_lines = order.lines.sorted("id")

            # Reset all discount fields
            self._reset_discount_fields(order_lines)

            # Get all reward lines
            reward_lines = order_lines.filtered(
                lambda l: l.is_reward_line and l.reward_id
            )

            if not reward_lines:
                continue

            # Collect reward information
            reward_mappings = self._collect_reward_mappings(reward_lines, order_lines)

            # Apply discounts based on mappings
            self._apply_discounts_from_mappings(reward_mappings, order_lines)

    def _reset_discount_fields(self, order_lines: models.BaseModel):
        """Reset all discount fields before recalculation"""
        for line in order_lines:
            line.discount_custom = 0.0
            line.discount_amount_on_specific_product = 0.0  # NEW FIELD
            line.discount_cash_amount_on_specific_product = 0.0
            line.discount_cash_amount_on_cheapest_product = 0.0
            line.discount_product_id = False
            line.discount_product_ids = [(5, 0, 0)]
            if not getattr(line, "is_reward_line", False):
                line.is_global_discount = False

    def _collect_reward_mappings(
        self, reward_lines: models.BaseModel, order_lines: models.BaseModel
    ) -> Dict[int, dict]:
        """Collect mapping between rewards and their target lines"""
        reward_mappings = {}

        for reward_line in reward_lines:
            reward = reward_line.reward_id
            tax_id = reward_line.tax_ids[0].id
            try:
                _logger.info(
                    "Analyzing reward %s in POS order %s",
                    reward.display_name,
                    reward_line.order_id.name,
                )

                # Identify discount type
                discount_type = self._identify_discount_type(reward)

                # Get discount value based on type
                if discount_type == "percentage":
                    discount_value = reward.discount
                    discount_amount = abs(reward_line.price_subtotal_incl)
                else:
                    discount_value = abs(reward_line.price_subtotal_incl)
                    discount_amount = discount_value

                mapping_info = {
                    "reward_line": reward_line,
                    "target_lines": self.env["pos.order.line"],
                    "discount": discount_value,
                    "discount_amount": discount_amount,
                    "discount_type": discount_type,
                    "is_global": reward.is_global_discount,
                }

                if reward.is_global_discount:
                    mapping_info["target_lines"] = order_lines.filtered(
                        lambda l: not l.is_reward_line and l.product_id
                    )

                    reward_line.is_global_discount = True
                    reward_line.discount_product_id = False
                    reward_line.discount_product_ids = [(5, 0, 0)]

                    _logger.info(
                        "Reward %s is GLOBAL DISCOUNT (type: %s, percent: %s, amount: %s)",
                        reward.display_name,
                        discount_type,
                        reward.discount,
                        discount_amount,
                    )
                elif discount_type == CHEAPEST:
                    all_product_lines = order_lines.filtered(
                        lambda l: not l.is_reward_line and l.product_id
                    )
                    mapping_info["target_lines"] = all_product_lines

                    if all_product_lines:
                        target_product_ids = all_product_lines.mapped("product_id").ids
                        reward_line.discount_product_ids = [(6, 0, target_product_ids)]
                        reward_line.discount_product_id = False
                        reward_line.is_global_discount = False

                        _logger.info(
                            "Reward %s is CHEAPEST DISCOUNT: value=%s, amount=%s, will apply to cheapest among %d products",
                            reward.display_name,
                            reward.discount,
                            discount_amount,
                            len(all_product_lines),
                        )
                else:
                    target_lines = self._get_target_lines_for_reward(
                        reward, order_lines, tax_id
                    )
                    mapping_info["target_lines"] = target_lines

                    if target_lines:
                        target_product_ids = target_lines.mapped("product_id").ids
                        reward_line.discount_product_ids = [(6, 0, target_product_ids)]
                        if len(target_product_ids) == 1:
                            reward_line.discount_product_id = target_product_ids[0]
                        reward_line.is_global_discount = False

                        _logger.info(
                            "Reward %s: type=%s, percent=%s, amount=%s, targets=%d products",
                            reward.display_name,
                            discount_type,
                            reward.discount,
                            discount_amount,
                            len(target_lines),
                        )
                    else:
                        _logger.warning(
                            "No target products found for reward %s",
                            reward.display_name,
                        )

                reward_mappings.setdefault(tax_id, []).append(mapping_info)

            except Exception as e:
                _logger.error(
                    "Error analyzing reward %s: %s", reward.id, str(e), exc_info=True
                )
                self._set_default_reward_values(reward_line)

        return reward_mappings

    def _identify_discount_type(self, reward: models.BaseModel):
        """Identify the discount type based on reward configuration"""
        if (
            hasattr(reward, "discount_applicability")
            and reward.discount_applicability == CHEAPEST
        ):
            return CHEAPEST

        if hasattr(reward, "discount_mode") and reward.discount_mode == PER_ORDER:
            return FIXED_AMOUNT

        if hasattr(reward, "discount_type"):
            if reward.discount_type == FIXED:
                return FIXED_AMOUNT
            elif reward.discount_type == PERCENTAGE:
                return PERCENTAGE

        # Default: if discount looks like percentage (0-100)
        if reward.discount <= 100:
            return PERCENTAGE
        else:
            return FIXED_AMOUNT

    def _set_default_reward_values(self, reward_line: models.BaseModel):
        """Set default values for reward line in case of error"""
        reward_line.discount_custom = 0.0
        reward_line.discount_amount_on_specific_product = 0.0  # NEW FIELD
        reward_line.discount_cash_amount_on_specific_product = 0.0
        reward_line.discount_cash_amount_on_cheapest_product = 0.0
        reward_line.discount_product_id = False
        reward_line.discount_product_ids = [(5, 0, 0)]
        reward_line.is_global_discount = False

    def _apply_discounts_from_mappings(
        self, reward_mappings: Dict[int, dict], order_lines: models.BaseModel
    ):
        """Apply discounts using Pydantic-typed results"""
        product_line_discounts: Dict[int, OrderLineDiscountCalculationResult] = {}

        for reward_id, mappings in reward_mappings.items():
            for mapping in mappings:
                reward_line = mapping["reward_line"]
                target_lines = mapping["target_lines"]
                discount = mapping["discount"]
                discount_amount = mapping["discount_amount"]  # NEW: actual money amount
                discount_type = mapping["discount_type"]
                is_global = mapping["is_global"]

                # Reset reward line discounts
                reward_line.discount_custom = 0.0
                reward_line.discount_amount_on_specific_product = 0.0  # NEW FIELD
                reward_line.discount_cash_amount_on_specific_product = 0.0
                reward_line.discount_cash_amount_on_cheapest_product = 0.0

                if is_global:
                    # Global discount - not applied to individual lines
                    _logger.info(
                        "Global discount %s (type: %s): Applied through reward line pricing",
                        discount,
                        discount_type,
                    )
                    self._clear_global_discount_from_products(target_lines)
                else:
                    # PURE FUNCTIONS - return new data instead of mutating
                    if discount_type == CHEAPEST:
                        new_discounts = self._process_cheapest_discount(
                            target_lines,
                            discount,
                            discount_amount,
                            reward_id,
                            reward_line,
                        )
                        product_line_discounts = self._merge_discounts(
                            product_line_discounts, new_discounts
                        )

                    elif discount_type == FIXED_AMOUNT:
                        new_discounts = self._process_fixed_amount_discount(
                            target_lines,
                            discount,
                            discount_amount,
                            reward_id,
                            reward_line,
                        )
                        product_line_discounts = self._merge_discounts(
                            product_line_discounts, new_discounts
                        )

                    else:  # percentage
                        new_discounts = self._process_percentage_discount(
                            target_lines,
                            discount,
                            discount_amount,
                            reward_id,
                            reward_line,
                        )
                        product_line_discounts = self._merge_discounts(
                            product_line_discounts, new_discounts
                        )

        # Apply final discounts to product lines
        self._apply_final_product_discounts(product_line_discounts)

    def _clear_global_discount_from_products(self, target_lines: models.BaseModel):
        """Clear global discount from product lines"""
        for target_line in target_lines:
            if getattr(target_line, "is_global_discount", False):
                target_line.discount_custom = 0.0
                target_line.discount_amount_on_specific_product = 0.0  # NEW FIELD
                target_line.discount_cash_amount_on_specific_product = 0.0
                target_line.discount_cash_amount_on_cheapest_product = 0.0
                target_line.discount_product_id = False
                target_line.is_global_discount = False

    def _process_percentage_discount(
        self,
        target_lines: models.BaseModel,
        discount: float,
        discount_amount: float,
        reward_id: int,
        reward_line: models.BaseModel,
    ) -> Dict[int, OrderLineDiscountCalculationResult]:
        """
        PURE FUNCTION with Pydantic type safety
        """
        if not target_lines:
            return {}

        result: Dict[int, OrderLineDiscountCalculationResult] = {}

        for target_line in target_lines:
            line_id = target_line.id
            price_unit = None
            tax_id = target_line.tax_ids[0].id
            if not tax_id:
                raise ValidationError("Tax id is none in process percentage discout")
            lines_tax_filter = target_lines.filtered(
                lambda l: l.tax_ids[0].id == tax_id
            )
            total_price = sum(
                (
                    line.price_unit
                    if line.tax_ids[0].price_include == True
                    else (line.price_unit * (1 + (int(line.tax_ids[0].amount)) / 100))
                )
                * line.qty
                for line in lines_tax_filter
            )
            if total_price == 0:
                _logger.warning("Total price is 0 for percentage discount distribution")

            if target_lines.tax_ids[0].price_include == True:
                price_unit = target_line.price_unit
            else:
                price_unit = target_line.price_unit * (
                    1 + (int(target_line.tax_ids[0].amount)) / 100
                )
            line_total = price_unit * target_line.qty
            line_discount_amount = (line_total / total_price) * discount_amount

            result[line_id] = OrderLineDiscountCalculationResult(
                line_id=line_id,
                line=target_line,
                percentage=discount,
                percentage_amount=line_discount_amount,
                fixed=0.0,
                cheapest=0.0,
                reward_id=reward_id,
                source=f"Percentage discount {discount}% = {line_discount_amount} from {reward_line.reward_id.display_name}",
            )

            _logger.info(
                "Calculated percentage discount for %s: %s%% = %s (line total: %s, proportion: %.2f%%)",
                target_line.product_id.display_name,
                discount,
                line_discount_amount,
                line_total,
                (line_total / total_price) * 100,
            )

        return result

    def _process_fixed_amount_discount(
        self,
        target_lines: models.BaseModel,
        discount: float,
        discount_amount: float,
        reward_id: int,
        reward_line: models.BaseModel,
    ) -> Dict[int, OrderLineDiscountCalculationResult]:
        """
        PURE FUNCTION with Pydantic type safety
        """
        result: Dict[int, OrderLineDiscountCalculationResult] = {}

        for target_line in target_lines:
            line_id = target_line.id
            result[line_id] = OrderLineDiscountCalculationResult(
                line_id=line_id,
                line=target_line,
                percentage=0.0,
                percentage_amount=0.0,
                fixed=discount_amount,
                cheapest=0.0,
                reward_id=reward_id,
                source=f"Fixed amount discount {discount_amount} from {reward_line.reward_id.display_name}",
            )

            _logger.info(
                "Calculated fixed discount for %s: %s",
                target_line.product_id.display_name,
                discount_amount,
            )

        return result

    def _process_cheapest_discount(
        self,
        target_lines: models.BaseModel,
        discount: float,
        discount_amount: float,
        reward_id: int,
        reward_line: models.BaseModel,
    ) -> Dict[int, OrderLineDiscountCalculationResult]:
        """
        PURE FUNCTION with Pydantic type safety
        """
        if not target_lines:
            _logger.warning("No target lines found for cheapest discount")
            return {}

        # Find the cheapest product line
        cheapest_line = min(target_lines, key=lambda l: l.price_unit)
        line_id = cheapest_line.id

        _logger.info(
            "Found cheapest product: %s with price %s among %d products",
            cheapest_line.product_id.display_name,
            cheapest_line.price_unit,
            len(target_lines),
        )

        # Determine discount amount
        final_discount_amount = discount_amount
        if discount <= 100:
            discount_source = f"Cheapest product discount {discount}% = {final_discount_amount} (on price {cheapest_line.price_unit})"
        else:
            discount_source = (
                f"Cheapest product discount (fixed) {final_discount_amount}"
            )

        # Update reward line to point to cheapest product
        reward_line.discount_product_id = cheapest_line.product_id.id

        _logger.info(
            "Calculated cheapest product discount %s for '%s' (price: %s, qty: %s)",
            final_discount_amount,
            cheapest_line.product_id.display_name,
            cheapest_line.price_unit,
            cheapest_line.qty,
        )

        # Return new discount dictionary
        return {
            line_id: OrderLineDiscountCalculationResult(
                line_id=line_id,
                line=cheapest_line,
                percentage=0.0,
                percentage_amount=0.0,
                fixed=0.0,
                cheapest=final_discount_amount,
                reward_id=reward_id,
                source=discount_source,
            )
        }

    def _merge_discounts(
        self,
        existing_discounts: Dict[int, OrderLineDiscountCalculationResult],
        new_discounts: Dict[int, OrderLineDiscountCalculationResult],
    ) -> Dict[int, OrderLineDiscountCalculationResult]:
        """
        PURE FUNCTION: Merge two Pydantic-typed discount dictionaries
        """
        result = existing_discounts.copy()

        for line_id, new_result in new_discounts.items():
            if line_id not in result:
                result[line_id] = new_result.model_copy()
            else:
                # Existing line - merge discounts
                existing = result[line_id]

                # Keep higher percentage
                if new_result.percentage > existing.percentage:
                    updated_percentage = new_result.percentage
                    updated_percentage_amount = new_result.percentage_amount
                else:
                    updated_percentage = existing.percentage
                    updated_percentage_amount = existing.percentage_amount

                # Create new Pydantic object with merged values
                result[line_id] = OrderLineDiscountCalculationResult(
                    line_id=line_id,
                    line=existing.line,
                    percentage=updated_percentage,
                    percentage_amount=updated_percentage_amount,
                    fixed=existing.fixed + new_result.fixed,
                    cheapest=existing.cheapest + new_result.cheapest,
                    reward_id=new_result.reward_id,
                    source=f"{existing.source}; {new_result.source}",
                )

        return result

    def _apply_final_product_discounts(
        self, product_line_discounts: Dict[int, OrderLineDiscountCalculationResult]
    ):
        """Apply final discounts using Pydantic-typed data"""
        for line_id, discount_result in product_line_discounts.items():
            target_line = discount_result.line

            target_line.discount_custom = discount_result.percentage
            target_line.discount_amount_on_specific_product = (
                discount_result.percentage_amount
            )
            target_line.discount_cash_amount_on_specific_product = discount_result.fixed
            target_line.discount_cash_amount_on_cheapest_product = (
                discount_result.cheapest
            )
            target_line.discount_product_id = target_line.product_id.id
            target_line.is_global_discount = False

            _logger.info(
                "Applied final discounts to %s: percentage=%s%% (amount=%s), fixed=%s, cheapest=%s",
                target_line.product_id.display_name,
                discount_result.percentage,
                discount_result.percentage_amount,
                discount_result.fixed,
                discount_result.cheapest,
            )

    def _is_product_in_category(self, product, target_category):
        """Check if product belongs to specified category"""
        if not product or not product.categ_id or not target_category:
            return False

        if product.categ_id == target_category:
            return True

        current_category = product.categ_id
        while current_category.parent_id:
            current_category = current_category.parent_id
            if current_category == target_category:
                return True

        return False

    def _get_target_lines_for_reward(
        self, reward: models.BaseModel, order_lines: models.BaseModel, tax_id: int
    ):
        """Find POS product lines eligible for discount"""
        non_reward_lines = order_lines.filtered(
            lambda l: not l.is_reward_line and l.product_id
        )

        target_lines = self.env["pos.order.line"]

        # Case 1: Specific products
        if reward.discount_product_ids:
            product_lines = non_reward_lines.filtered(
                lambda l: l.product_id in reward.discount_product_ids
                and l.tax_ids[0].id == tax_id
            )
            target_lines |= product_lines

            if product_lines:
                _logger.info(
                    "Reward %s: Found %d lines matching specific products",
                    reward.display_name,
                    len(product_lines),
                )

        # Case 2: Product category
        if reward.discount_product_category_id:
            category_lines = non_reward_lines.filtered(
                lambda l: self._is_product_in_category(
                    l.product_id, reward.discount_product_category_id
                )
            )
            target_lines |= category_lines

            if category_lines:
                _logger.info(
                    "Reward %s: Found %d lines matching category '%s'",
                    reward.display_name,
                    len(category_lines),
                    reward.discount_product_category_id.display_name,
                )

        return target_lines
