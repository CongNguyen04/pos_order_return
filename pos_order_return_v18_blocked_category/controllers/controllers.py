# -*- coding: utf-8 -*-
# from odoo import http


# class PosOrderReturnV18BlockedCategory(http.Controller):
#     @http.route('/pos_order_return_v18_blocked_category/pos_order_return_v18_blocked_category', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/pos_order_return_v18_blocked_category/pos_order_return_v18_blocked_category/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('pos_order_return_v18_blocked_category.listing', {
#             'root': '/pos_order_return_v18_blocked_category/pos_order_return_v18_blocked_category',
#             'objects': http.request.env['pos_order_return_v18_blocked_category.pos_order_return_v18_blocked_category'].search([]),
#         })

#     @http.route('/pos_order_return_v18_blocked_category/pos_order_return_v18_blocked_category/objects/<model("pos_order_return_v18_blocked_category.pos_order_return_v18_blocked_category"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('pos_order_return_v18_blocked_category.object', {
#             'object': obj
#         })

