# POS Order Return

Module mở rộng cho Odoo POS hỗ trợ quản lý hoàn trả đơn hàng trực tiếp từ điểm bán hàng.

## Mô tả

**POS Order Return** là một module mở rộng cho hệ thống Point of Sale (POS) của Odoo, được phát triển bởi Connecta. Module này cung cấp khả năng quản lý hoàn trả đơn hàng một cách linh hoạt và hiệu quả ngay tại điểm bán hàng.

## Tính năng chính

- **Hoàn trả đơn hàng trực tiếp**: Cho phép hoàn trả đơn hàng trực tiếp từ giao diện POS mà không cần chuyển sang backend
- **Quản lý số lượng hoàn trả**: Kiểm soát chặt chẽ số lượng sản phẩm được hoàn trả
- **Quy trình xác nhận**: Hỗ trợ quy trình xác nhận hoàn đơn để đảm bảo tính chính xác
- **Giao diện thân thiện**: Tích hợp mượt mà vào giao diện POS hiện có của Odoo

## Thông tin kỹ thuật

- **Phiên bản Odoo**: 18.0
- **Phiên bản Module**: 1.0.0
- **Danh mục**: Point of Sale
- **Giấy phép**: LGPL-3
- **Tác giả**: Connecta
- **Website**: [https://connecta.vn](https://connecta.vn)

## Yêu cầu hệ thống

Module này phụ thuộc vào các module sau:
- `base` - Module cơ sở của Odoo
- `point_of_sale` - Module POS chính thức của Odoo

## Cài đặt

1. Tải module về thư mục addons của Odoo
2. Cập nhật danh sách module: **Apps → Update Apps List**
3. Tìm kiếm "POS Order Return" trong danh sách Apps
4. Nhấn **Install** để cài đặt module

## Cấu hình

Sau khi cài đặt thành công, module sẽ tự động tích hợp vào giao diện POS. Không cần cấu hình thêm để sử dụng các tính năng cơ bản.

## Cách sử dụng

1. Mở giao diện POS
2. Truy cập vào đơn hàng cần hoàn trả
3. Chọn sản phẩm và số lượng cần hoàn trả
4. Xác nhận thao tác hoàn trả
5. Hệ thống sẽ tự động xử lý và cập nhật thông tin

## Cấu trúc thư mục

```
pos_order_return/
├── __manifest__.py
├── README.md
├── controllers/
├── demo/
├── models/
│   ├── __init__.py
│   ├── models.py
│   └── pos_order_line.py
│   └── pos_order.py
├── security/
│   └── ir.model.access.csv
├── static/
│   └── src/
│       ├── js/
│       ├── screen/
│       │   ├── control_button/
│       │   │   ├── control_button.xml
│       │   │   └── control_button.js
│       │   ├── dialog_return/
│       │   │   ├── dialog_return.js
│       │   │   └── dialog_return.xml
│       │   └── return_order_screen/
│       │       ├── return_order_screen.js
│       │       └── return_order_screen.xml
│       └── xml/
├── views/
│   ├── templates.xml
│   └── views.xml
├── .gitignore
└── __init__.py
```

## Hỗ trợ

Để được hỗ trợ kỹ thuật hoặc báo cáo lỗi, vui lòng liên hệ:

- **Website**: [https://connecta.vn](https://connecta.vn)
- **Email**: [Thông tin liên hệ từ website Connecta]

## Phát triển

Module này được phát triển và duy trì bởi đội ngũ Connecta. Chúng tôi cam kết cung cấp các bản cập nhật và cải tiến liên tục để đảm bảo tính ổn định và hiệu suất.

## Giấy phép

Module này được phát hành dưới giấy phép LGPL-3. Xem chi tiết tại [GNU Lesser General Public License v3.0](https://www.gnu.org/licenses/lgpl-3.0.html).

---

*Phát triển bởi **Connecta** - Đối tác tin cậy cho các giải pháp Odoo tại Việt Nam*