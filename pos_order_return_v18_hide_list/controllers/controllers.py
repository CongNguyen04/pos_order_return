# -*- coding: utf-8 -*-
# from odoo import http


# class PosOrderReturnV18HideList(http.Controller):
#     @http.route('/pos_order_return_v18_hide_list/pos_order_return_v18_hide_list', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/pos_order_return_v18_hide_list/pos_order_return_v18_hide_list/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('pos_order_return_v18_hide_list.listing', {
#             'root': '/pos_order_return_v18_hide_list/pos_order_return_v18_hide_list',
#             'objects': http.request.env['pos_order_return_v18_hide_list.pos_order_return_v18_hide_list'].search([]),
#         })

#     @http.route('/pos_order_return_v18_hide_list/pos_order_return_v18_hide_list/objects/<model("pos_order_return_v18_hide_list.pos_order_return_v18_hide_list"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('pos_order_return_v18_hide_list.object', {
#             'object': obj
#         })

