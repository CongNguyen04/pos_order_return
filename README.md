# Quản Lý Hoàn Hàng POS Toàn Diện & Kiểm Soát Chính Sách

Giải pháp toàn diện giúp nâng cấp quy trình hoàn hàng mặc định của Odoo POS thành một hệ thống kiểm soát chặt chẽ, hiệu suất cao và tuân thủ chính sách. Từ hoàn tiền cơ bản đến kiểm soát chính sách phức tạp, đổi hàng và phê duyệt theo thời gian thực — tất cả được xử lý ngay trong giao diện POS.

---

## Tổng Quan

| | |
|---|---|
| **Nền tảng** | Odoo 18 |
| **Giấy phép** | OPL-1 |
| **Danh mục** | Điểm bán hàng (Point of Sale) |

---

## Tính Năng Nổi Bật

### 01 · Hoàn Tiền Toàn Phần & Một Phần
Xử lý hoàn hàng toàn bộ hoặc từng phần ngay trong POS qua giao diện dialog hiện đại, trực quan. Thu ngân chọn từng dòng sản phẩm và số lượng cần hoàn; số tiền và phương thức thanh toán được tính lại tự động. Tất cả chiết khấu theo dòng được gộp thành một mức chiết khấu cuối duy nhất cho mỗi sản phẩm.

### 02 · Chặn Hoàn Hàng theo Danh Mục Sản Phẩm
Đánh dấu toàn bộ danh mục sản phẩm là không được hoàn hàng bằng một checkbox đơn giản trên form danh mục — áp dụng toàn hệ thống hoặc theo từng POS. Các mặt hàng bị chặn vẫn hiển thị trong dialog hoàn hàng để tham khảo nhưng không thể chọn.

### 03 · Chặn Hoàn Hàng trên Chương Trình Khuyến Mãi
Chặn hoàn hàng cho các sản phẩm hoặc toàn bộ đơn hàng dựa trên chương trình khuyến mãi. Hệ thống tự động giới hạn số lượng thông minh khi hoàn một phần, loại bỏ tình trạng lợi dụng khuyến mãi và bảo vệ biên lợi nhuận.

### 04 · Chặn Hoàn Hàng theo Sản Phẩm Cụ Thể
Đánh dấu từng sản phẩm là không được hoàn hàng bằng một checkbox trên form sản phẩm. Sản phẩm bị chặn hiển thị trong dialog hoàn hàng nhưng không thể chọn hay điều chỉnh, kèm lý do hiển thị ngay lập tức cho thu ngân.

### 05 · Đổi Hàng Linh Hoạt với Quy Tắc Up-Sell
Cho phép khách hàng đổi hàng trả lại lấy sản phẩm mới có giá trị bằng hoặc cao hơn, ngay trong dialog hoàn hàng. Quy tắc kiểm tra theo giá trị ngăn chặn đổi xuống giá thấp hơn và khuyến khích up-selling. Có thể bật/tắt linh hoạt theo từng cấu hình POS.

### 06 · Giảm Tải & Hạn Chế Lỗi Chọn Đơn
Ẩn danh sách lịch sử đơn hàng theo mặc định trên màn hình hoàn hàng. Đơn hàng chỉ hiển thị sau khi thu ngân nhập từ khóa tìm kiếm — cải thiện hiệu suất tải với dữ liệu lớn và loại bỏ rủi ro xử lý nhầm đơn hàng.

### 07 · Giới Hạn Thời Gian Hoàn Hàng
Cài đặt số ngày tối đa được phép hoàn hàng (ví dụ: 7 hoặc 30 ngày) ngay trong cài đặt POS. Đơn hàng hết hạn bị chặn tự động kèm thông báo rõ ràng cho thu ngân — giảm rủi ro gian lận và đảm bảo tuân thủ chính sách hoàn hàng.

### 08 · Quy Trình Phê Duyệt của Quản Lý
Yêu cầu quản lý phê duyệt trước khi xử lý các yêu cầu hoàn hàng nhạy cảm. Thu ngân gửi yêu cầu; quản lý phê duyệt hoặc từ chối ngay lập tức qua WebSocket — không cần tải lại trang. Mọi hành động được ghi log đầy đủ với người phê duyệt, thời gian và lý do từ chối.

---

## Hướng Dẫn Sử Dụng

---

### 🔹 Tính Năng Hoàn Hàng Cơ Bản

---

#### Bước 1 · Kích Hoạt Tính Năng Hoàn Hàng

**Bật tính năng cho toàn hệ thống**

Cho phép kích hoạt chức năng hoàn hàng mới trên toàn bộ POS chỉ với một cấu hình duy nhất.

- Trong cài đặt Point of Sale, thêm tùy chọn bật/tắt
- Khi **"Cho phép hoàn hàng POS"** được bật: áp dụng cho tất cả cấu hình POS và tự động vô hiệu hóa cơ chế hoàn hàng cũ

![Bật tính năng hoàn hàng toàn hệ thống](cns_pos_order_return/static/description/screen_shots/screen_shots1_mbase.png)

**Cấu hình theo từng POS**

Linh hoạt bật hoặc tắt tính năng hoàn hàng cho từng terminal POS riêng lẻ.

- Cho phép cấu hình tùy chỉnh theo từng POS
- Phù hợp với doanh nghiệp muốn triển khai có chọn lọc thay vì áp dụng toàn hệ thống

![Cấu hình hoàn hàng theo từng POS](cns_pos_order_return/static/description/screen_shots/screen_shots2_mbase.png)

---

#### Bước 2 · Khởi Động POS & Tìm Đơn Hàng

**Khởi động POS với tính năng hoàn hàng**

Nhân viên có thể bắt đầu ca bán hàng với chức năng hoàn hàng đã được kích hoạt sẵn.

- Nút **"Hoàn hàng"** hiển thị trực tiếp trên màn hình bán hàng
- Nhấn Hoàn hàng để truy cập danh sách đơn hàng

![Màn hình POS với nút Hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots3_mbase.png)

**Tìm kiếm đơn hàng cần hoàn**

Dễ dàng tìm kiếm và lọc các đơn hàng đủ điều kiện hoàn hàng.

- Hiển thị danh sách tất cả đơn hàng trong hệ thống
- Hỗ trợ tìm kiếm theo: mã đơn hàng, ngày đặt hàng, khách hàng, POS

![Tìm kiếm đơn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots4_mbase.png)

---

#### Bước 3 · Xử Lý Hoàn Hàng

**Xem chi tiết đơn hàng**

Hiển thị đầy đủ thông tin đơn hàng trong dialog để đảm bảo xử lý hoàn hàng chính xác.

- Nhấn biểu tượng 👁️ để mở dialog chi tiết đơn hàng

![Chi tiết đơn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots5_mbase.png)

**Chọn sản phẩm cần hoàn & tính tiền hoàn**

- Nút **"Chọn tất cả"**: chọn toàn bộ sản phẩm, tự động tính lại số tiền hoàn dựa trên giá gốc
- Checkbox theo từng dòng: cho phép hoàn một phần các mặt hàng đã chọn
- Tổng tiền hoàn cập nhật động theo sản phẩm được chọn

**Xác nhận hoàn hàng**

- Nút **"Xác nhận hoàn hàng"** chỉ kích hoạt sau khi đã chọn ít nhất một sản phẩm
- Chuyển hướng đến màn hình thanh toán

![Chọn sản phẩm và xác nhận hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots6_mbase.png)

**Thanh toán hoàn hàng — Hỗ trợ eWallet**

Ngoài các phương thức Tiền mặt, Thẻ, Tài khoản khách hàng, hệ thống còn hỗ trợ:

- **Hoàn tiền qua eWallet**: hoàn tiền trực tiếp vào ví điện tử của khách hàng
- Phù hợp với mô hình bán lẻ hiện đại, giảm thiểu xử lý tiền mặt
- Cho phép xử lý hoàn tiền nhanh chóng, chính xác và dễ quản lý

![Màn hình thanh toán hoàn hàng với eWallet](cns_pos_order_return/static/description/screen_shots/screen_shot_payment.png)

---

#### Bước 4 · Tính Năng Đổi Hàng

**Bật tính năng đổi hàng toàn hệ thống**

- Trong cài đặt Point of Sale, thêm tùy chọn bật/tắt đổi hàng
- Khi bật: áp dụng cho tất cả POS và tích hợp tính năng đổi hàng vào chức năng hoàn hàng mới

![Bật tính năng đổi hàng toàn hệ thống](cns_pos_order_return/static/description/screen_shots/screen_shots_exchange_1.png)

**Cấu hình đổi hàng theo từng POS**

- Cho phép cấu hình tùy chỉnh theo từng POS
- Phù hợp với cửa hàng không cần cài đặt đồng nhất
- Hỗ trợ cả đổi hàng ngang giá và đổi hàng có chênh lệch giá (thu thêm khi cần)

![Cấu hình đổi hàng theo từng POS](cns_pos_order_return/static/description/screen_shots/screen_shots_exchange_2.png)

**Sử dụng tính năng đổi hàng**

- Nút **"Đổi hàng"** hiển thị trực tiếp trong dialog hoàn hàng

![Nút đổi hàng trong dialog hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_exchange_3.png)

---

#### Bước 5 · Ẩn Danh Sách Đơn Hàng

**Bật "Ẩn danh sách đơn hàng" cho toàn hệ thống**

Tối ưu hiệu suất bằng cách chỉ tải đơn hàng khi tìm kiếm, tránh lag do dữ liệu lớn.

- Thêm tùy chọn toggle trong cài đặt Point of Sale: **"Chỉ tải đơn hàng khi tìm kiếm"**
- Khi bật: áp dụng toàn bộ các phiên POS, đơn hàng không được tải sẵn mặc định

![Cài đặt ẩn danh sách đơn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_hide_1.png)

![Giao diện khi ẩn danh sách](cns_pos_order_return/static/description/screen_shots/screen_shots_hide_2.png)

**Bắt buộc tìm kiếm để lấy đơn hàng**

- Danh sách đơn hàng ẩn khi vào màn hình hoàn hàng
- Bắt buộc nhập từ khóa tìm kiếm để hiển thị dữ liệu
- Hỗ trợ tìm theo: mã đơn hàng, tên đơn, ngày, điểm bán hàng

![Màn hình tìm kiếm bắt buộc](cns_pos_order_return/static/description/screen_shots/screen_shots_hide_3.png)

- Sau khi tìm kiếm, hệ thống hiển thị danh sách đơn phù hợp để chọn xử lý hoàn hàng

![Kết quả tìm kiếm](cns_pos_order_return/static/description/screen_shots/screen_shots_hide_4.png)

---

#### Bước 6 · Giới Hạn Thời Gian Hoàn Hàng

**Cài đặt số ngày tối đa hoàn hàng**

Thiết lập số ngày tối đa được phép hoàn hàng trên toàn hệ thống POS để thực thi chính sách và ngăn giao dịch quá hạn.

- Cấu hình **"Số ngày hoàn hàng tối đa"** trong cài đặt Point of Sale
- Áp dụng toàn bộ đơn hàng trong hệ thống

![Cài đặt số ngày hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_limit_1.png)

**Hiển thị hạn hoàn hàng trong danh sách đơn**

- Thêm cột **"Hạn hoàn hàng"** trong danh sách đơn hàng
- Hiển thị ngày hết hạn hoàn hàng cụ thể cho từng đơn

![Danh sách đơn với cột hạn hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_limit_2.png)

- Khi mở chi tiết đơn hàng, hiển thị thông báo tình trạng đủ điều kiện hoàn hàng theo thời gian thực

![Thông báo tình trạng hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_limit_3.png)

---

### 🔹 Tính Năng Không Cho Hoàn Hàng

---

#### Sản Phẩm Không Hoàn Hàng

**Thiết lập sản phẩm không được hoàn**

- Thêm tùy chọn cấu hình trong cài đặt Point of Sale để định nghĩa sản phẩm không được hoàn
- Có thể cấu hình trực tiếp từ: form tạo sản phẩm (tab Point of Sale) hoặc trang chi tiết sản phẩm

![Cài đặt sản phẩm không hoàn trong POS Settings](cns_pos_order_return/static/description/screen_shots/screen_shots_product_1.png)

![Cấu hình trên form sản phẩm](cns_pos_order_return/static/description/screen_shots/screen_shots_product_2.png)

**Áp dụng khi xử lý hoàn hàng**

- Hiển thị thông báo khi sản phẩm không đủ điều kiện hoàn
- Vô hiệu hóa tương tác với dòng sản phẩm trong dialog hoàn hàng
- Đảm bảo nhân viên không thể chọn sản phẩm này để xử lý hoàn

![Sản phẩm bị chặn trong dialog hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_product_3.png)

---

#### Danh Mục Không Hoàn Hàng

**Thiết lập danh mục không được hoàn**

- Thêm tùy chọn cấu hình trong cài đặt Point of Sale để định nghĩa danh mục bị hạn chế
- Có thể cấu hình từ: form tạo danh mục hoặc trang chi tiết danh mục sản phẩm

![Cài đặt danh mục không hoàn trong POS Settings](cns_pos_order_return/static/description/screen_shots/screen_shots_category_1.png)

![Cấu hình trên form danh mục](cns_pos_order_return/static/description/screen_shots/screen_shots_category_2.png)

**Áp dụng khi xử lý hoàn hàng**

Sản phẩm thuộc danh mục bị hạn chế không thể hoàn trong POS — hiển thị thông báo, vô hiệu hóa dòng sản phẩm và ngăn nhân viên chọn để xử lý.

![Danh mục bị chặn trong dialog hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_category_3.png)

---

#### Chương Trình Khuyến Mãi Không Hoàn Hàng

**Chặn hoàn hàng cho sản phẩm trong chương trình khuyến mãi**

- Cấu hình trực tiếp trong form **"Chương trình Khuyến mãi"**
- Áp dụng tự động cho tất cả sản phẩm trong chương trình

![Cài đặt không hoàn trong form Khuyến mãi](cns_pos_order_return/static/description/screen_shots/screen_shots_discount_1.png)

- Hiển thị thông báo khi sản phẩm không được hoàn
- Tự động vô hiệu hóa dòng sản phẩm trong dialog hoàn hàng

![Sản phẩm khuyến mãi bị chặn hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_discount_2.png)

**Chặn hoàn hàng ở cấp độ đơn hàng**

Vô hiệu hóa hoàn hàng cho toàn bộ đơn hàng có chứa chương trình khuyến mãi.

- Cấu hình trong cài đặt Chương trình Khuyến mãi, áp dụng ở cấp độ đơn hàng

![Chặn hoàn hàng cấp đơn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_discount_3.png)

- Hiển thị thông báo rõ ràng khi đơn hàng bị đánh dấu không được hoàn

![Thông báo đơn hàng không được hoàn](cns_pos_order_return/static/description/screen_shots/screen_shots_discount_4.png)

---

#### Quà Tặng Buy X Get Y Không Hoàn Hàng

**Thiết lập**

- Kích hoạt trực tiếp trong cài đặt chương trình Buy X Get Y

![Cài đặt không hoàn quà tặng Buy X Get Y](cns_pos_order_return/static/description/screen_shots/screen_shots_discount_5.png)

**Áp dụng khi xử lý hoàn hàng**

- Hiển thị nhãn **"Quà tặng"** rõ ràng bên cạnh sản phẩm khuyến mãi
- Hiển thị thông báo sản phẩm quà tặng không được hoàn
- Tự động vô hiệu hóa dòng sản phẩm quà tặng trong dialog hoàn hàng

![Sản phẩm quà tặng bị chặn trong dialog](cns_pos_order_return/static/description/screen_shots/screen_shots_discount_6.png)

**Hoàn hàng có điều kiện cho sản phẩm quà tặng**

Cho phép hoàn hàng với sản phẩm quà tặng nếu khách đã mua thêm số lượng vượt quá mức tặng miễn phí.

- Áp dụng cho dòng sản phẩm quà có số lượng vượt mức thưởng miễn phí
- Phân biệt rõ đơn vị **"Miễn phí"** và đơn vị **"Đã mua"** của cùng một sản phẩm

![Cài đặt hoàn hàng có điều kiện cho quà tặng](cns_pos_order_return/static/description/screen_shots/screen_shots_discount_7.png)

- Giới hạn số lượng được hoàn chỉ tính phần đơn vị mua thêm
- Hiển thị ghi chú chi tiết để theo dõi tình trạng và lịch sử hoàn hàng

![Hoàn hàng có điều kiện cho quà tặng](cns_pos_order_return/static/description/screen_shots/screen_shots_discount_8.png)

---

### 🔹 Tính Năng Phê Duyệt

---

#### Thiết Lập Quyền Truy Cập & Phê Duyệt

**Hạn chế quyền truy cập POS theo người dùng**

Định nghĩa terminal POS nào mỗi người dùng được phép truy cập, kiểm soát chặt chẽ hoạt động bán hàng.

- Thêm trường cấu hình trong Cài đặt Người dùng để chọn terminal POS được phép
- Nếu không cấu hình: người dùng có thể truy cập tất cả terminal
- Áp dụng toàn bộ quy trình bán hàng và hoàn hàng

![Cấu hình hạn chế POS theo người dùng](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_1.png)

**Phân quyền trong quy trình phê duyệt**

Thiết lập quy trình phê duyệt với phân quyền theo vai trò, kiểm soát chính xác hành động của từng người dùng.

- Phân quyền cho phép người dùng: xem yêu cầu hoàn hàng / phê duyệt hoặc từ chối / xem tất cả yêu cầu toàn hệ thống

![Phân quyền phê duyệt](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_2.png)

- Hiển thị tab **"Phê duyệt hoàn hàng POS"** mới trong giao diện POS

![Tab phê duyệt hoàn hàng POS](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_3.png)

---

#### Bật Tính Năng Phê Duyệt Hoàn Hàng

**Kích hoạt toàn hệ thống**

- Thêm tùy chọn trong cài đặt Point of Sale
- Khi **"Yêu cầu phê duyệt của quản lý"** được bật: áp dụng tất cả POS, bắt buộc gửi yêu cầu phê duyệt trước khi xử lý bất kỳ hoàn hàng nào

![Bật yêu cầu phê duyệt toàn hệ thống](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_4.png)

**Cấu hình theo từng POS**

- Cho phép bật/tắt linh hoạt theo từng terminal
- Phù hợp với cửa hàng không cần cài đặt đồng nhất

![Cấu hình phê duyệt theo từng POS](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_5.png)

---

#### Quy Trình Gửi & Xử Lý Yêu Cầu

**Gửi yêu cầu hoàn hàng**

Nhân viên phải gửi yêu cầu phê duyệt trước khi xử lý hoàn hàng.

- Trong dialog hoàn hàng, nút **"Xác nhận hoàn hàng"** được thay bằng **"Gửi yêu cầu hoàn hàng"**
- Áp dụng cho tất cả đơn hàng cần hoàn

![Giao diện gửi yêu cầu hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_6.png)

**Tạo yêu cầu phê duyệt**

- Sau khi chọn sản phẩm, gửi yêu cầu đến người dùng có quyền phê duyệt
- Hệ thống ghi lại: đơn hàng, sản phẩm, số tiền hoàn

![Tạo yêu cầu phê duyệt](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_7.png)

**Quản lý danh sách yêu cầu**

- Tab **"Phê duyệt hoàn hàng POS"** hiển thị danh sách yêu cầu, chỉ bao gồm terminal POS người dùng được phép
- Cho phép xem thông tin chi tiết từng yêu cầu

**Phê duyệt hoàn hàng**

- Nút hành động: **Phê duyệt hoàn hàng** / **Từ chối hoàn hàng**
- Khi phê duyệt: cập nhật trạng thái yêu cầu và ghi nhận người phê duyệt

![Phê duyệt hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_8.png)

**Từ chối yêu cầu**

- Khi nhấn "Từ chối hoàn hàng": bắt buộc nhập ghi chú lý do từ chối
- Lý do từ chối được lưu lại trong hệ thống

![Từ chối yêu cầu hoàn hàng](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_10.png)

**Đồng bộ trạng thái về POS**

Hiển thị kết quả phê duyệt trực tiếp trong giao diện hoàn hàng của thu ngân — không cần tải lại trang.

- **Nếu được phê duyệt**: hiển thị thông báo đã duyệt và kích hoạt lại nút "Xác nhận hoàn hàng"

![Thông báo phê duyệt thành công](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_11.png)

- **Nếu bị từ chối**: hiển thị thông báo từ chối kèm ghi chú lý do và vô hiệu hóa toàn bộ hành động hoàn hàng

![Thông báo từ chối](cns_pos_order_return/static/description/screen_shots/screen_shots_approval_12.png)

---

## Tóm Tắt Cấu Hình

| Tính năng | Nơi cấu hình |
|---|---|
| Bật/tắt hoàn hàng | Cài đặt Point of Sale → toàn hệ thống hoặc theo terminal |
| Đổi hàng | Cài đặt Point of Sale → toàn hệ thống hoặc theo terminal |
| Ẩn danh sách đơn khi tải | Cài đặt Point of Sale → "Chỉ tải đơn khi tìm kiếm" |
| Số ngày hoàn hàng tối đa | Cài đặt Point of Sale → "Số ngày hoàn hàng tối đa" |
| Sản phẩm không hoàn được | Form sản phẩm → tab Point of Sale |
| Danh mục không hoàn được | Form danh mục sản phẩm |
| Khuyến mãi không hoàn được | Form Chương trình Khuyến mãi |
| Quà tặng Buy X Get Y không hoàn | Cài đặt chương trình Buy X Get Y |
| Phê duyệt hoàn hàng | Cài đặt Point of Sale → "Yêu cầu phê duyệt của quản lý" |
| Phân quyền người dùng | Cài đặt Người dùng → terminal được phép + quyền phê duyệt |

---

## Điểm Nổi Bật Kỹ Thuật

- **Không cần truy cập backend** trong khi vận hành POS.
- **Phê duyệt thời gian thực qua WebSocket** — không cần tải lại trang.
- **Tối ưu tải dữ liệu lớn** — đơn hàng chỉ tải khi tìm kiếm, giữ giao diện luôn nhanh.
- **Audit trail đầy đủ** — mọi phê duyệt, từ chối, danh tính người duyệt và thời gian đều được ghi lại.
- **Cấu hình độc lập theo từng POS** — mỗi terminal có cài đặt riêng, không phụ thuộc cấu hình toàn hệ thống.
- **Gộp chiết khấu chính xác** — tất cả chiết khấu theo dòng được gộp thành một mức duy nhất để tính tiền hoàn chính xác.
