# -*- coding: utf-8 -*-
# from odoo import http


# class SupportPosOrderReturn(http.Controller):
#     @http.route('/support_pos_order_return/support_pos_order_return', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/support_pos_order_return/support_pos_order_return/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('support_pos_order_return.listing', {
#             'root': '/support_pos_order_return/support_pos_order_return',
#             'objects': http.request.env['support_pos_order_return.support_pos_order_return'].search([]),
#         })

#     @http.route('/support_pos_order_return/support_pos_order_return/objects/<model("support_pos_order_return.support_pos_order_return"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('support_pos_order_return.object', {
#             'object': obj
#         })

