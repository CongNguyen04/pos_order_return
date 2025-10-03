# -*- coding: utf-8 -*-
# from odoo import http


# class PosOrderReturnV18BlockedProduct(http.Controller):
#     @http.route('/pos_order_return_v18_blocked_product/pos_order_return_v18_blocked_product', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/pos_order_return_v18_blocked_product/pos_order_return_v18_blocked_product/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('pos_order_return_v18_blocked_product.listing', {
#             'root': '/pos_order_return_v18_blocked_product/pos_order_return_v18_blocked_product',
#             'objects': http.request.env['pos_order_return_v18_blocked_product.pos_order_return_v18_blocked_product'].search([]),
#         })

#     @http.route('/pos_order_return_v18_blocked_product/pos_order_return_v18_blocked_product/objects/<model("pos_order_return_v18_blocked_product.pos_order_return_v18_blocked_product"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('pos_order_return_v18_blocked_product.object', {
#             'object': obj
#         })

