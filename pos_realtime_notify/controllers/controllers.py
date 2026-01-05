# -*- coding: utf-8 -*-
# from odoo import http


# class PosRealtimeNotify(http.Controller):
#     @http.route('/pos_realtime_notify/pos_realtime_notify', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/pos_realtime_notify/pos_realtime_notify/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('pos_realtime_notify.listing', {
#             'root': '/pos_realtime_notify/pos_realtime_notify',
#             'objects': http.request.env['pos_realtime_notify.pos_realtime_notify'].search([]),
#         })

#     @http.route('/pos_realtime_notify/pos_realtime_notify/objects/<model("pos_realtime_notify.pos_realtime_notify"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('pos_realtime_notify.object', {
#             'object': obj
#         })

