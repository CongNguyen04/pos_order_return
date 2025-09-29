# -*- coding: utf-8 -*-

from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class PosOrderLine(models.Model):
    _inherit = "pos.order.line"


    discount_custom = fields.Float(
        string="Custom Discount",
        help="Custom discount applied to the line.",
        compute="_compute_custom_discount",
        store=True,
    )
    product_barcode = fields.Char(
        string="Barcode", related="product_id.barcode", store=True, readonly=True
    )
    # Trường mới để lưu ID sản phẩm được giảm giá
    discount_product_id = fields.Many2one(
        "product.product",
        string="Discount Product",
        help="Product that receives the discount from reward program",
        compute="_compute_custom_discount",
        store=True,
    )

    # Hoặc nếu muốn lưu nhiều sản phẩm
    discount_product_ids = fields.Many2many(
        "product.product",
        string="Discount Products",
        help="Products that receive discounts from reward program",
        compute="_compute_custom_discount",
        store=True,
    )

    is_global_discount = fields.Boolean(
        string="is_global_discount", help="Is Global Discount applied to the line."
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("reward_id"):
                reward = self.env["loyalty.reward"].browse(vals["reward_id"])
                # Nếu là gift_card thì luôn True
                if reward.program_type == 'gift_card':
                    vals["is_global_discount"] = True
                else:
                    vals["is_global_discount"] = reward.is_global_discount

        return super().create(vals_list)

    @api.model
    def _load_pos_data_fields(self, config_id):
        fields_list = super()._load_pos_data_fields(config_id)
        fields_list.append("discount_custom")
        fields_list.append("discount_product_id")
        fields_list.append("discount_product_ids")
        fields_list.append("is_global_discount")
        fields_list.append("product_barcode")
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
        """
        Calculate custom discount and link reward lines with product ID or category in the same POS order
        """
        # Process by order to ensure consistency
        orders = self.mapped("order_id")

        for order in orders:
            # Get all lines of this order, sorted by sequence or ID to ensure order
            order_lines = order.lines.sorted("id")

            # Reset all discounts before calculation
            self._reset_discount_fields(order_lines)

            # Get all reward lines
            reward_lines = order_lines.filtered(
                lambda l: l.is_reward_line and l.reward_id
            )

            if not reward_lines:
                continue

            # Collect information about all rewards and their targets
            reward_mappings = self._collect_reward_mappings(reward_lines, order_lines)
            
            # Apply discounts based on mappings
            self._apply_discounts_from_mappings(reward_mappings, order_lines)

    def _reset_discount_fields(self, order_lines):
        """Reset all discount fields before recalculation"""
        for line in order_lines:
            line.discount_custom = 0.0
            line.discount_product_id = False
            line.discount_product_ids = [(5, 0, 0)]
            # line.is_global_discount = False
            if not getattr(line, 'is_reward_line', False):
                line.is_global_discount = False

    def _collect_reward_mappings(self, reward_lines, order_lines):
        """
        Collect mapping between rewards and their target lines
        IMPROVED: Better logic for handling global discount
        """
        reward_mappings = {}
        
        for reward_line in reward_lines:
            reward = reward_line.reward_id
            
            try:
                _logger.info(
                    "Analyzing reward %s in POS order %s",
                    reward.display_name,
                    reward_line.order_id.name,
                )

                mapping_info = {
                    'reward_line': reward_line,
                    'target_lines': self.env['pos.order.line'],  # Empty recordset
                    'discount': reward.discount,
                    'is_global': reward.is_global_discount,
                }

                if reward.is_global_discount:
                    # GLOBAL DISCOUNT: For reference only, not applied to individual product lines
                    mapping_info['target_lines'] = order_lines.filtered(
                        lambda l: not l.is_reward_line and l.product_id
                    )
                    
                    # Set flag for reward line
                    reward_line.is_global_discount = True
                    reward_line.discount_product_id = False
                    reward_line.discount_product_ids = [(5, 0, 0)]  # Clear products
                    
                    _logger.info(
                        "Reward %s is GLOBAL DISCOUNT %s%%, applied only on reward line (references %d products)",
                        reward.display_name,
                        reward.discount,
                        len(mapping_info['target_lines'])
                    )
                else:
                    # PRODUCT/CATEGORY SPECIFIC DISCOUNT
                    target_lines = self._get_target_lines_for_reward(reward, order_lines)
                    mapping_info['target_lines'] = target_lines

                    if target_lines:
                        # Set information for reward line
                        target_product_ids = target_lines.mapped("product_id").ids
                        reward_line.discount_product_ids = [(6, 0, target_product_ids)]
                        if len(target_product_ids) == 1:
                            reward_line.discount_product_id = target_product_ids[0]
                        reward_line.is_global_discount = False

                        _logger.info(
                            "Reward %s is PRODUCT DISCOUNT %s%%, applied to %d products",
                            reward.display_name,
                            reward.discount,
                            len(target_lines)
                        )
                    else:
                        _logger.warning(
                            "No target products found for reward %s in POS order %s",
                            reward.display_name,
                            reward_line.order_id.name,
                        )

                reward_mappings[reward.id] = mapping_info

            except Exception as e:
                _logger.error("Error analyzing reward %s: %s", reward.id, str(e))
                # Set default values for error reward line
                self._set_default_reward_values(reward_line)

        return reward_mappings

    def _set_default_reward_values(self, reward_line):
        """Set default values for reward line in case of error"""
        reward_line.discount_custom = 0.0
        reward_line.discount_product_id = False
        reward_line.discount_product_ids = [(5, 0, 0)]
        reward_line.is_global_discount = False

    def _apply_discounts_from_mappings(self, reward_mappings, order_lines):
        """
        Apply discounts based on reward mappings
        IMPROVED: Clear distinction between global discount vs product-specific discount
        """
        # Dictionary to track discount for product-specific lines
        product_line_discounts = {}  # {line_id: {'discount': float, 'reward_id': int, 'source': str}}
        
        # Iterate through all reward mappings
        for reward_id, mapping in reward_mappings.items():
            reward_line = mapping['reward_line']
            target_lines = mapping['target_lines']
            discount = mapping['discount']
            is_global = mapping['is_global']
            
            # IMPORTANT: Reward lines always have discount_custom = 0
            reward_line.discount_custom = 0.0
            
            if is_global:
                # GLOBAL DISCOUNT: NOT applied to individual product lines
                _logger.info(
                    "Global discount %s%%: Applied through reward line pricing '%s', discount_custom remains 0",
                    discount,
                    reward_line.display_name
                )
                
                # Clear any existing discount on product lines (if any)
                self._clear_global_discount_from_products(target_lines)
            
            else:
                # PRODUCT/CATEGORY SPECIFIC DISCOUNT: Apply to individual lines
                self._process_product_specific_discount(
                    target_lines, discount, reward_id, reward_line, product_line_discounts
                )

        # Apply final PRODUCT-SPECIFIC discounts
        self._apply_final_product_discounts(product_line_discounts)

    def _clear_global_discount_from_products(self, target_lines):
        """Clear global discount from product lines if previously applied"""
        for target_line in target_lines:
            if hasattr(target_line, 'discount_custom'):
                # Only clear if this discount was from previous global discount
                if getattr(target_line, 'is_global_discount', False):
                    target_line.discount_custom = 0.0
                    target_line.discount_product_id = False
                    target_line.is_global_discount = False

    def _process_product_specific_discount(self, target_lines, discount, reward_id, reward_line, product_line_discounts):
        """Process product-specific discount for target lines"""
        for target_line in target_lines:
            line_id = target_line.id
            source = f"Product/Category discount from reward {reward_line.reward_id.display_name}"
            
            # Check if this line already has product-specific discount
            if line_id not in product_line_discounts:
                product_line_discounts[line_id] = {
                    'discount': discount,
                    'reward_id': reward_id,
                    'source': source,
                    'line': target_line
                }
            else:
                # Compare with current discount (only with product-specific discount)
                self._compare_and_update_discount(
                    product_line_discounts[line_id], discount, reward_id, source, target_line
                )

    def _compare_and_update_discount(self, current_info, new_discount, reward_id, source, target_line):
        """Compare and update discount if new one is higher"""
        current_discount = current_info['discount']
        
        if new_discount > current_discount:
            current_info.update({
                'discount': new_discount,
                'reward_id': reward_id,
                'source': source
            })
            _logger.info(
                "Updated product discount for product %s from %s%% to %s%%",
                target_line.product_id.display_name,
                current_discount,
                new_discount
            )
        else:
            _logger.info(
                "Kept existing discount %s%% for product %s (new reward only has %s%%)",
                current_discount,
                target_line.product_id.display_name,
                new_discount
            )

    def _apply_final_product_discounts(self, product_line_discounts):
        """Apply final product-specific discounts"""
        for line_id, discount_info in product_line_discounts.items():
            target_line = discount_info['line']
            final_discount = discount_info['discount']
            
            target_line.discount_custom = final_discount
            target_line.discount_product_id = target_line.product_id.id
            target_line.is_global_discount = False  # Mark as product-specific
            
            _logger.info(
                "Applied final product discount %s%% to product %s (source: %s)",
                final_discount,
                target_line.product_id.display_name,
                discount_info['source']
            )

    def _is_product_in_category(self, product, target_category):
        """
        Check if product belongs to specified category
        Includes checking parent categories
        """
        if not product or not product.categ_id or not target_category:
            return False
        
        # Check direct category
        if product.categ_id == target_category:
            return True
        
        # Traverse up parent categories
        current_category = product.categ_id
        while current_category.parent_id:
            current_category = current_category.parent_id
            if current_category == target_category:
                return True
        
        return False

    def _get_target_lines_for_reward(self, reward, order_lines):
        """
        Find POS product lines eligible for discount application for a specific reward
        Improved version with clearer logging
        """
        # Filter lines that are not reward lines and have products
        non_reward_lines = order_lines.filtered(
            lambda l: not l.is_reward_line and l.product_id
        )
        
        target_lines = self.env['pos.order.line']  # Empty recordset for POS
        
        # Case 1: Discount by specific products
        if reward.discount_product_ids:
            product_lines = non_reward_lines.filtered(
                lambda l: l.product_id in reward.discount_product_ids
            )
            target_lines |= product_lines
            
            if product_lines:
                _logger.info(
                    "Reward %s: Found %d lines matching specific products: %s",
                    reward.display_name,
                    len(product_lines),
                    ', '.join(product_lines.mapped('product_id.display_name'))
                )
        
        # Case 2: Discount by product category
        if reward.discount_product_category_id:
            category_lines = non_reward_lines.filtered(
                lambda l: self._is_product_in_category(l.product_id, reward.discount_product_category_id)
            )
            target_lines |= category_lines
            
            if category_lines:
                _logger.info(
                    "Reward %s: Found %d lines matching category '%s': %s",
                    reward.display_name,
                    len(category_lines),
                    reward.discount_product_category_id.display_name,
                    ', '.join(category_lines.mapped('product_id.display_name'))
                )
        
        # Summary logging
        if target_lines:
            _logger.info(
                "Reward %s: Total %d lines eligible for %s%% discount",
                reward.display_name,
                len(target_lines),
                reward.discount
            )
        else:
            _logger.warning(
                "Reward %s: No eligible products found",
                reward.display_name
            )
        
        return target_lines

    @api.onchange('discount_custom')
    def _onchange_discount_custom(self):
        """
        Automatically update discount when discount_custom changes
        Ensure discount_custom is applied to price calculation
        """
        for line in self:
            if line.discount_custom:
                # Trigger recompute for related fields
                line._compute_amount_line_all()

    def _compute_amount_line_all(self):
        """
        Override method to calculate amount properly handling global vs product discount
        IMPROVED: Distinguish calculation for global discount
        """
        for line in self:
                # If this is REWARD LINE - always keep discount_custom = 0
            if getattr(line, 'is_reward_line', False):
                # Reward lines always have discount_custom = 0
                line.price_subtotal = line.price_unit * line.qty
                
                # Calculate tax for reward line (if any)
                tax_amount = 0
                if line.tax_ids:
                    tax_amount = sum(line.tax_ids.mapped('amount'))
                
                line.price_subtotal_incl = line.price_subtotal * (1 + tax_amount / 100)
                
                _logger.debug(
                    "Reward line %s: price_unit=%s, subtotal=%s (discount_custom always = 0)",
                    line.display_name,
                    line.price_unit,
                    line.price_subtotal
                )
                continue
            
            # If this is PRODUCT LINE
            if not getattr(line, 'is_reward_line', False):
                price_unit = line.price_unit
                
                # Apply PRODUCT-SPECIFIC custom discount only
                if (hasattr(line, 'discount_custom') and 
                    line.discount_custom and 
                    not getattr(line, 'is_global_discount', False)):
                    
                    custom_discount_factor = (100 - line.discount_custom) / 100
                    price_unit = price_unit * custom_discount_factor
                    _logger.debug(
                        "Applied product-specific discount %s%% to product %s: %s -> %s",
                        line.discount_custom,
                        line.product_id.display_name if line.product_id else 'Unknown',
                        line.price_unit,
                        price_unit
                    )
                
                # Apply regular discount (if any)
                if line.discount:
                    regular_discount_factor = (100 - line.discount) / 100
                    price_unit = price_unit * regular_discount_factor
                    _logger.debug(
                        "Applied regular discount %s%% to product %s",
                        line.discount,
                        line.product_id.display_name if line.product_id else 'Unknown'
                    )
                
                # Calculate final amounts
                line.price_subtotal = price_unit * line.qty
                
                # Calculate tax
                tax_amount = 0
                if line.tax_ids:
                    tax_amount = sum(line.tax_ids.mapped('amount'))
                
                line.price_subtotal_incl = line.price_subtotal * (1 + tax_amount / 100)
                
                _logger.debug(
                    "Final result for %s: subtotal=%s, subtotal_incl=%s",
                    line.product_id.display_name if line.product_id else 'Unknown',
                    line.price_subtotal,
                    line.price_subtotal_incl
                )    