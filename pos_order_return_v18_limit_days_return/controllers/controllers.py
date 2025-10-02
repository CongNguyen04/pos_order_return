# -*- coding: utf-8 -*-
# from odoo import http


# class PosOrderReturnV18LimitDaysReturn(http.Controller):
#     @http.route('/pos_order_return_v18_limit_days_return/pos_order_return_v18_limit_days_return', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/pos_order_return_v18_limit_days_return/pos_order_return_v18_limit_days_return/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('pos_order_return_v18_limit_days_return.listing', {
#             'root': '/pos_order_return_v18_limit_days_return/pos_order_return_v18_limit_days_return',
#             'objects': http.request.env['pos_order_return_v18_limit_days_return.pos_order_return_v18_limit_days_return'].search([]),
#         })

#     @http.route('/pos_order_return_v18_limit_days_return/pos_order_return_v18_limit_days_return/objects/<model("pos_order_return_v18_limit_days_return.pos_order_return_v18_limit_days_return"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('pos_order_return_v18_limit_days_return.object', {
#             'object': obj
#         })

