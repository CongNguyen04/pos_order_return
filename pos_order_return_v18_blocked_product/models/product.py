from odoo import _, api, fields, models
import logging

_logger = logging.getLogger(__name__)

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    is_blocked_return_pos = fields.Boolean(
        string="Non-Returnable Products",
        help="Non-Returnable Products",
        index=True,
    )

    @api.model
    def _load_pos_data_fields(self, config_id):
        params = super()._load_pos_data_fields(config_id)
        params +=  ['is_blocked_return_pos']
        _logger.info(f'params.: {params}')
        return params

class ProductProduct(models.Model):
    _inherit = 'product.product'

    def _load_pos_data_fields(self, config_id):
        params = super()._load_pos_data_fields(config_id)
        params += ['is_blocked_return_pos']
        return params