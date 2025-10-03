# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class pos_order_return_v18_hide_list(models.Model):
#     _name = 'pos_order_return_v18_hide_list.pos_order_return_v18_hide_list'
#     _description = 'pos_order_return_v18_hide_list.pos_order_return_v18_hide_list'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

