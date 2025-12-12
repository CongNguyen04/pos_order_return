from odoo import _, api, fields, models
import logging

_logger = logging.getLogger(__name__)

class ProductProduct(models.Model):
    _inherit = 'product.product'

    is_blocked_return_pos = fields.Boolean(
        string="Blocked for POS Return",
        help="This product is blocked for return in POS",
        index=True,
    )

     
    @api.model
    def _load_pos_data_fields(self, config_id):
        params = super()._load_pos_data_fields(config_id)
        params +=  ['is_blocked_return_pos']
        _logger.info(f'params.: {params}')
        return params

