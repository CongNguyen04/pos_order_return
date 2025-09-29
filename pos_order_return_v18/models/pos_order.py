from odoo import api, fields, models, _

class PosOrder(models.Model):
    _inherit = 'pos.order'

    @api.model
    def search_system_paid_orders_full(self, domain=None, limit=30, offset=0):
        """Tìm kiếm đơn hàng đã thanh toán trong hệ thống với thông tin đầy đủ"""
        if domain is None:
            domain = []
        
        # Domain cho đơn hàng đã thanh toán
        final_domain = [('state', 'in', ['paid', 'done', 'invoiced'])] + domain
        
        # Tìm kiếm với tối ưu query
        orders = self.search(
            final_domain, 
            limit=limit, 
            offset=offset, 
            order='date_order desc, id desc'
        )
        
        return {
            'orders': self._prepare_orders_data(orders),
            'total_count': self.search_count(final_domain)
        }

    def _prepare_orders_data(self, orders):
        """Chuẩn bị data cho orders với thông tin cần thiết"""
        orders_data = []
        
        for order in orders:
            order_data = self._get_order_base_data(order)
            order_data.update({
                'lines': self._get_order_lines_data(order.lines),
                'payment_ids': self._get_payment_data(order.payment_ids)
            })
            orders_data.append(order_data)
        
        return orders_data

    def _get_order_base_data(self, order):
        """Lấy thông tin cơ bản của order"""
        return {
            'id': order.id,
            'name': order.name,
            'pos_reference': order.pos_reference,
            'date_order': order.date_order.strftime('%Y-%m-%d %H:%M:%S') if order.date_order else '',
            'partner_id': [order.partner_id.id, order.partner_id.name] if order.partner_id else None,
            'employee_id': [order.employee_id.id, order.employee_id.name] if order.employee_id else None,
            'user_id': [order.user_id.id, order.user_id.name] if order.user_id else None,
            'config_id': [order.config_id.id, order.config_id.name] if order.config_id else None,
            'session_id': [order.session_id.id, order.session_id.name] if order.session_id else None,
            'amount_total': order.amount_total,
            'amount_tax': order.amount_tax,
            'state': order.state,
            'tracking_number': order.tracking_number or '',
            'uuid': order.uuid or '',
            'to_invoice': order.to_invoice,
            'is_invoiced': order.is_invoiced,
            'access_token': order.access_token or '',
        }

    def _get_order_lines_data(self, lines):
        """Lấy thông tin order lines cho refund"""
        lines_data = []
        
        for line in lines:
            line_data = {
                'id': line.id,
                'uuid': line.uuid or '',
                'product_id': [line.product_id.id, line.product_id.name, line.product_id.default_code or ''],
                'product_uom_id': [line.product_uom_id.id, line.product_uom_id.name] if line.product_uom_id else None,
                'qty': line.qty,
                'price_unit': line.price_unit,
                'price_subtotal': line.price_subtotal,
                'price_subtotal_incl': line.price_subtotal_incl,
                'discount': line.discount,
                'order_id': line.order_id.id,
                'tax_ids': [[6, False, line.tax_ids.ids]],
                'refunded_qty': line.refunded_qty or 0,
                'refund_orderline_ids': line.refund_orderline_ids.ids,
                'refunded_orderline_id': line.refunded_orderline_id.id if line.refunded_orderline_id else None,
                'note': line.note or '',
                'full_product_name': line.full_product_name or line.product_id.name,
                'pack_lot_ids': [
                    {
                        'id': lot.id,
                        'lot_name': lot.lot_name,
                        'product_id': lot.product_id.id,
                    } for lot in line.pack_lot_ids
                ]
            }
            
            # Thêm combo fields nếu có
            if hasattr(line, 'combo_line_ids'):
                line_data['combo_line_ids'] = line.combo_line_ids.ids
            if hasattr(line, 'combo_parent_id') and line.combo_parent_id:
                line_data['combo_parent_id'] = line.combo_parent_id.id
                
            lines_data.append(line_data)
            
        return lines_data

    def _get_payment_data(self, payments):
        """Lấy thông tin payments"""
        return [
            {
                'id': payment.id,
                'payment_method_id': [payment.payment_method_id.id, payment.payment_method_id.name] 
                    if payment.payment_method_id else None,
                'amount': payment.amount,
                'payment_date': payment.payment_date.strftime('%Y-%m-%d %H:%M:%S') 
                    if payment.payment_date else '',
                'pos_order_id': payment.pos_order_id.id,
            } for payment in payments
        ]

    @api.model 
    def get_system_order_details(self, order_id):
        """Lấy chi tiết đơn hàng cụ thể"""
        order = self.browse(order_id)
        if not order.exists():
            return False
            
        result = self.search_system_paid_orders_full(
            domain=[('id', '=', order_id)], 
            limit=1
        )
        return result['orders'][0] if result['orders'] else False