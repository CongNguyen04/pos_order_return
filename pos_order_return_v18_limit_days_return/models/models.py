# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class pos_order_return_v18_limit_days_return(models.Model):
#     _name = 'pos_order_return_v18_limit_days_return.pos_order_return_v18_limit_days_return'
#     _description = 'pos_order_return_v18_limit_days_return.pos_order_return_v18_limit_days_return'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

