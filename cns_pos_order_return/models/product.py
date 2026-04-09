from odoo import _, api, fields, models
import logging
from odoo.exceptions import ValidationError, UserError

_logger = logging.getLogger(__name__)


class ProductTemplate(models.Model):
    _inherit = "product.template"

    is_blocked_return_pos = fields.Boolean(
        string="Non-Returnable Products",
        help="Non-Returnable Products",
        index=True,
    )

    @api.model
    def _load_pos_data_fields(self, config_id):
        params = super()._load_pos_data_fields(config_id=config_id)
        params += ["is_blocked_return_pos"]
        _logger.info(f"params.: {params}")
        return params

    def create(self, vals_list):
        res = super().create(vals_list)
        if res.is_blocked_return_pos:
            res._sync_blocked_product_company()
        return res

    def write(self, vals):
        res = super().write(vals)
        if 'is_blocked_return_pos' in vals:
            self._sync_blocked_product_company()
        return res

    def _sync_blocked_product_company(self):
        _logger.info(f"self: {self}")
        product_variant_ids = self.product_variant_ids.ids or []
        company_id = self.env.company
        if not company_id:
            ValidationError("Not company in model product template in onchange fields")

        if self.is_blocked_return_pos:
            company_id.sudo().write(
                {
                    "blocked_product_return_order_in_pos": [
                        (4, pid) for pid in product_variant_ids
                    ]
                }
            )
        else:
            if company_id.blocked_product_return_order_in_pos:
                company_id.sudo().write(
                    {
                        "blocked_product_return_order_in_pos": [
                            (3, pid) for pid in product_variant_ids
                        ]
                    }
                )

class ProductProduct(models.Model):
    _inherit = "product.product"

    def _load_pos_data_fields(self, config_id):
        params = super()._load_pos_data_fields(config=config_id)
        params += ["is_blocked_return_pos"]
        return params

class ProductCategory(models.Model):
    _inherit = "product.category"

    is_blocked_return_pos = fields.Boolean(
        string="Non-Returnable Product Categories",
        help="Non-Returnable Product Categories",
        index=True,
    )

    @api.model
    def _load_pos_data_fields(self, config_id):
        fields_list = super()._load_pos_data_fields(config=config_id)
        fields_list += ['is_blocked_return_pos']
        return fields_list

    def create(self, vals_list):
        res = super().create(vals_list)
        if res.is_blocked_return_pos:
            res._sync_blocked_category_company()
        return res

    def write(self, values):
        res = super().write(values)
        if 'is_blocked_return_pos' in values:
            self._sync_blocked_category_company()
        return res

    def _sync_blocked_category_company(self):
        _logger.info(f"self: {self}")
        product_category_ids = self.ids or []
        company_id = self.env.company
        if not company_id:
            ValidationError("Not company in model product category template in onchange fields")

        if self.is_blocked_return_pos:
            company_id.sudo().write(
                {
                    "blocked_category_return_order_pos": [
                        (4, pid) for pid in product_category_ids
                    ]
                }
            )
        else:
            if company_id.blocked_category_return_order_pos:
                company_id.sudo().write(
                    {
                        "blocked_category_return_order_pos": [
                            (3, pid) for pid in product_category_ids
                        ]
                    }
                )


