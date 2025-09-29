# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class support_pos_order_return(models.Model):
#     _name = 'support_pos_order_return.support_pos_order_return'
#     _description = 'support_pos_order_return.support_pos_order_return'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100

