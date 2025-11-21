# -*- coding: utf-8 -*-
# from odoo import http


# class PosOrderReturnV18BlockedDiscountLoyalty(http.Controller):
#     @http.route('/pos_order_return_v18_blocked_discount_loyalty/pos_order_return_v18_blocked_discount_loyalty', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/pos_order_return_v18_blocked_discount_loyalty/pos_order_return_v18_blocked_discount_loyalty/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('pos_order_return_v18_blocked_discount_loyalty.listing', {
#             'root': '/pos_order_return_v18_blocked_discount_loyalty/pos_order_return_v18_blocked_discount_loyalty',
#             'objects': http.request.env['pos_order_return_v18_blocked_discount_loyalty.pos_order_return_v18_blocked_discount_loyalty'].search([]),
#         })

#     @http.route('/pos_order_return_v18_blocked_discount_loyalty/pos_order_return_v18_blocked_discount_loyalty/objects/<model("pos_order_return_v18_blocked_discount_loyalty.pos_order_return_v18_blocked_discount_loyalty"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('pos_order_return_v18_blocked_discount_loyalty.object', {
#             'object': obj
#         })

