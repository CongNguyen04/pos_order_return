from odoo import _, api, fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    is_enabled_refund = fields.Boolean(
        string="Enable POS Refunds", default=True, index=True
    )
    hide_list_order_pos = fields.Boolean(string="Hide list order in pos", default=False)
    is_enabled_exchange = fields.Boolean(
        string="Enable product exchange feature in POS",
        index=True,
    )
    exchange_allow_equal_or_higher = fields.Boolean(
        string="Allow Exchange with Equal or Higher Price", index=True, default=True
    )
    blocked_product_return_order_in_pos = fields.Many2many(
        "product.product",
        "company_blocked_product_pos_rel",
        "company_id",
        "product_id",
        string="Non-Returnable Products",
    )
    blocked_category_return_order_pos = fields.Many2many(
        "product.category",
        "company_blocked_category_pos_rel",
        "company_id",
        "category_id",
        string="Non-Returnable Product Categories",
    )
    require_refund_approval = fields.Boolean(
        string="Require Refund Approval",
        help="If enabled, refund orders require approval from another user",
    )

    @api.model
    def _load_pos_data_fields(self, config_id):
        list_fields = super()._load_pos_data_fields(config_id)
        list_fields += [
            "hide_list_order_pos",
            "is_enabled_exchange",
            "exchange_allow_equal_or_higher",
        ]
        return list_fields
