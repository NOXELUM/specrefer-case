---
id: UC-40
links:
  required_by:
    - ref: UC-41
      why: "Dòng giá thuộc bảng giá đã tạo"
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-073
      why: "Kích hoạt, khóa và định giá bảng giá"
    - ref: ENT-PriceList
      why: "Trạng thái kích hoạt và thuế suất bảng giá"
    - ref: ENT-PriceListItem
      why: "Mã, đơn vị tính và giá từng dòng"
    - ref: ENT-Invoice
      why: "Thuế suất và bảng giá chụp tại lúc lập"
    - ref: API-F2-PRICE-LIST
      why: "API tạo, sửa, kích hoạt và nhân bản bảng giá"
---
# UC-40: Quản lý bảng giá định mức (Manage PriceList)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn tạo, chỉnh sửa và kích hoạt/vô hiệu hoá bảng giá định mức vận chuyển ngựa đua, để admin có thể cập nhật đơn giá và cấu hình thuế/cọc trong database mà không cần thay đổi source code.
- **Context**: UC-40 thuộc Flow 2 (Tài chính & Báo cáo Quản trị). Hệ thống bổ sung bảng `PriceList` và `PriceListItem` để lưu trữ định mức giá tập trung, thay thế việc hard-code đơn giá trong source code. `PriceList` đóng vai trò header chứa thông tin currency, tax_rate, deposit_rate và trạng thái kích hoạt (`is_active`). Mỗi thời điểm chỉ được có một `PriceList` đang `is_active = true`. Khi Booking ở trạng thái `APPROVED` và Logistics Manager lập hóa đơn Báo giá (`QUOTATION` trong Flow 2, `IV2`), hệ thống tự động tính toán và điền sẵn các dòng phí (`InvoiceItem`) theo bảng giá đang active (với booking 1–9 ngựa) mà không cho phép chỉnh sửa thủ công; các khoản thu phát sinh sau này sẽ thu qua hóa đơn phụ thu (`SUPPLEMENTARY`). Khi cần thay đổi định mức giá, Logistics Manager tạo bảng giá mới và kích hoạt nó — bảng giá cũ tự động bị vô hiệu hoá.
- **Sprint**: 5
- **Priority**: Must
- **Status**: In Review (backend đã triển khai, chưa merge)
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập với vai trò `LOGISTICS_MANAGER`. Các role khác không có quyền tạo hoặc chỉnh sửa bảng giá.
- Màn hình quản lý bảng giá ("Price List Management") đã được triển khai trên Admin Dashboard.

### Trigger

- Logistics Manager điều hướng vào mục **"Settings → Price Lists"** trên Sidebar Admin Dashboard và chọn **"Tạo bảng giá mới"** (Create New Price List) hoặc nhấn **"Chỉnh sửa"** (Edit) trên bảng giá hiện có.

## Flow

### Main Flow — Tạo bảng giá mới

1. Logistics Manager truy cập mục **"Settings → Price Lists"** trên Sidebar. Hệ thống hiển thị danh sách tất cả bảng giá với các cột: `name`, `currency`, `tax_rate`, `deposit_rate`, `is_active`, `created_at`.
2. Manager nhấn **"Tạo bảng giá mới"** (Create New Price List). Hệ thống hiển thị form tạo mới với các trường:
   - `name` (bắt buộc, varchar 200): Tên bảng giá định danh, ví dụ "Bảng Giá Q1-2026".
   - `currency` (bắt buộc, varchar 3): Đơn vị tiền tệ, mặc định `VND`.
   - `tax_rate` (bắt buộc, decimal 5,2): Thuế suất VAT, ví dụ `20.00` (%).
   - `deposit_rate` (bắt buộc, decimal 5,2): Tỷ lệ đặt cọc, ví dụ `40.00` (%).
   - `is_active` (boolean, mặc định `false`): Trạng thái kích hoạt.
3. Manager điền đầy đủ thông tin và nhấn **"Lưu"** (Save).
4. Hệ thống thực hiện validation server-side:
   - `name` không được để trống.
   - `tax_rate` phải nằm trong khoảng `0.00` đến `100.00`.
   - `deposit_rate` phải nằm trong khoảng `0.00` đến `100.00`.
   - `currency` phải là mã ISO 4217 hợp lệ (3 ký tự).
5. Hệ thống lưu bản ghi `PriceList` mới vào CSDL với `is_active = false` (chưa kích hoạt), `created_at = now()` và `created_by_account_id` là tài khoản đang thao tác, đồng thời ghi một dòng `CatalogAuditLog`. Trả về `price_list_id`.
6. Hệ thống hiển thị thông báo thành công và chuyển hướng Manager vào màn hình chi tiết `PriceList` vừa tạo (để tiếp tục thêm các dòng giá — xem UC-41).

---

### Alternative Flow

#### ALT-01: Chỉnh sửa bảng giá chưa kích hoạt

1. Tại danh sách bảng giá, Manager nhấn **"Chỉnh sửa"** trên một `PriceList` có `is_active = false`.
2. Hệ thống mở form chỉnh sửa với dữ liệu hiện tại được nạp sẵn.
3. Manager điều chỉnh `name`, `currency`, `tax_rate`, hoặc `deposit_rate` theo nhu cầu và nhấn **"Lưu"**.
4. Hệ thống validate, so `lastUpdatedAt` của request với `updated_at` hiện tại (lệch thì trả `409 PRICE_LIST_MODIFIED`), cập nhật bản ghi `PriceList`, đặt `updated_at = now()` và ghi `CatalogAuditLog`. Gửi lại đúng dữ liệu cũ thì không đổi `updated_at` và không ghi audit.
5. Hệ thống hiển thị thông báo cập nhật thành công.

> [!NOTE]
> Bảng giá đang `is_active = true` bị khóa hoàn toàn 100% (cả header và toàn bộ dòng giá): sửa header hay sửa/xóa dòng đều trả `422 ACTIVE_PRICELIST_LOCKED`. Muốn thay đổi bất kỳ thông tin nào thì nhân bản (UC-41 ALT-03), sửa bản sao rồi kích hoạt.

#### ALT-02: Kích hoạt bảng giá (Activate)

1. Manager mở chi tiết `PriceList` đang `is_active = false` (đã có ít nhất một `PriceListItem`) và nhấn **"Kích hoạt"** (Activate).
2. Hệ thống kiểm tra điều kiện: `PriceList` phải có ít nhất một `PriceListItem`, có dòng giá cho cả ba `vehicle_tier` S, M và L (booking 1–3, 4–6, 7–9 ngựa chọn tier theo số ngựa), và `currency = VND` (hóa đơn chỉ phát hành bằng VND).
3. Hệ thống thực hiện trong một **Atomic Transaction**:
   - Tìm tất cả `PriceList` đang `is_active = true` (nếu có) và cập nhật `is_active = false`.
   - Cập nhật `PriceList` hiện tại sang `is_active = true`.
4. Hệ thống ghi `CatalogAuditLog` cho cả bảng được kích hoạt (`ACTIVATE`) lẫn bảng bị vô hiệu hoá (`DEACTIVATE`).
5. Hệ thống hiển thị thông báo: "Bảng giá đã được kích hoạt. Bảng giá cũ đã tự động vô hiệu hoá."

Kích hoạt lại bảng đã active không làm gì. Hệ thống **không** có thao tác vô hiệu hoá riêng: luôn có đúng một bảng active, muốn thay bảng giá thì kích hoạt bảng khác.



---

### Exception Flow

#### EXC-01: Dữ liệu bảng giá không hợp lệ

1. Manager nhập `tax_rate = 150` (vượt quá 100%) hoặc bỏ trống `name`.
2. Hệ thống từ chối lưu và hiển thị thông báo lỗi validation cụ thể trên từng trường:
   - `name`: "Tên bảng giá không được để trống."
   - `tax_rate`: "Thuế suất VAT phải nằm trong khoảng 0% đến 100%."
   - `deposit_rate`: "Tỷ lệ đặt cọc phải nằm trong khoảng 0% đến 100%."
3. Form giữ nguyên dữ liệu đã nhập để Manager sửa lại, không mất dữ liệu.

#### EXC-02: Tài khoản không có thẩm quyền

1. Người dùng với vai trò khác `LOGISTICS_MANAGER` cố gắng gọi API tạo hoặc chỉnh sửa `PriceList`.
2. Hệ thống trả về mã lỗi `403 FORBIDDEN` (kiểm tra bằng policy `LogisticsManagerPolicy` của hệ thống).

#### EXC-03: Kích hoạt bảng giá rỗng (chưa có dòng giá)

1. Manager cố kích hoạt `PriceList` chưa có `PriceListItem` nào.
2. Hệ thống từ chối với `422 PRICE_LIST_EMPTY` và hiển thị lỗi: "Không thể kích hoạt bảng giá chưa có dòng giá nào. Vui lòng thêm ít nhất một dòng giá trước."

#### EXC-04: Kích hoạt bảng giá thiếu tier hoặc không phải VND

1. Manager kích hoạt `PriceList` không có dòng nào cho một `vehicle_tier` (ví dụ L), hoặc có `currency` khác `VND`.
2. Hệ thống từ chối với `422 PRICE_LIST_TIER_MISSING` (nêu tier còn thiếu) hoặc `422 PRICE_LIST_CURRENCY_UNSUPPORTED`. `is_active` không đổi.

#### EXC-05: Sửa bảng giá đang kích hoạt

1. Manager sửa header của `PriceList` có `is_active = true`.
2. Hệ thống trả `422 ACTIVE_PRICELIST_LOCKED`.

#### EXC-06: Vượt giới hạn tần suất

1. Một người dùng gửi quá 30 request trong một phút tới API quản lý bảng giá (`/price-lists`, kể cả thao tác đọc).
2. Hệ thống trả `429 TOO_MANY_REQUESTS` kèm header `Retry-After`. Giới hạn tính riêng cho từng người dùng.

---

## Acceptance Criteria

#### AC-001: Tạo bảng giá mới thành công

- **Given**: Manager đăng nhập với role `LOGISTICS_MANAGER` và điều hướng vào "Settings → Price Lists".
- **When**: Manager điền đầy đủ `name`, `currency = VND`, `tax_rate = 20.00`, `deposit_rate = 40.00` và nhấn "Lưu".
- **Then**: Hệ thống tạo bản ghi `PriceList` mới với `is_active = false`, `created_at` được ghi nhận, trả về `price_list_id` hợp lệ.
- **And**: Manager được chuyển hướng vào màn hình chi tiết bảng giá để thêm các dòng giá.

#### AC-002: Kích hoạt bảng giá — tự động vô hiệu hoá bảng giá cũ

- **Given**: Hệ thống đang có `PriceList A` với `is_active = true`. `PriceList B` vừa được tạo và có ít nhất một `PriceListItem`.
- **When**: Manager kích hoạt `PriceList B`.
- **Then**: `PriceList B.is_active = true`; `PriceList A.is_active = false`. Toàn bộ thao tác diễn ra trong một Atomic Transaction, không có trạng thái trung gian nào ghi nhận hai bảng giá cùng `is_active = true`.

#### AC-003: Validation thuế suất và tỷ lệ cọc

- **Given**: Manager nhập `tax_rate = -5` hoặc `deposit_rate = 110`.
- **When**: Nhấn "Lưu".
- **Then**: Hệ thống trả về lỗi validation `400 BAD_REQUEST` với thông báo mô tả chính xác trường bị sai. Bản ghi `PriceList` không được tạo.

#### AC-004: Chặn kích hoạt bảng giá rỗng

- **Given**: `PriceList` mới tạo chưa có `PriceListItem` nào.
- **When**: Manager cố kích hoạt bảng giá này.
- **Then**: Hệ thống từ chối với thông báo lỗi rõ ràng. `is_active` không thay đổi.

#### AC-006: Hoá đơn dùng bảng giá đang kích hoạt

- **Given**: `PriceList` đang active có `tax_rate = 10`, `deposit_rate = 30` và dòng `TRUCK_S` đơn giá 2,000.
- **When**: Manager lập hóa đơn `QUOTATION` cho booking 1 ngựa, 2 ngày, rồi hóa đơn `DEPOSIT`.
- **Then**: `QUOTATION` có dòng cước xe 2,000, subtotal 2,920, thuế 10% (292), mỗi `InvoiceItem` mang `price_list_item_id` của dòng giá nguồn. `DEPOSIT` bằng 30% subtotal của báo giá đã phát hành. Đổi bảng giá sau đó không đổi hóa đơn đã lưu (kể cả `tax_rate` đã ghi trên hóa đơn).

#### AC-005: Phân quyền độc quyền Logistics Manager

- **Given**: Người dùng với role `TRANSPORT_SPECIALIST` hoặc `DRIVER` cố gọi API `POST /price-lists`.
- **When**: Request được gửi lên server.
- **Then**: Hệ thống trả về `403 FORBIDDEN`. Không có bản ghi `PriceList` nào được tạo.

---

## References

### TDDs

- TDD-006: Kiến trúc Bàn giao, Tài chính & Báo cáo Quản trị

### Rules

- **BR-010 (Single Active PriceList)**: Tại mỗi thời điểm chỉ tồn tại đúng một `PriceList` có `is_active = true`. Khi kích hoạt bảng giá mới, hệ thống phải vô hiệu hoá toàn bộ bảng giá cũ trong cùng một Atomic Transaction.
- **BR-011 (PriceList Activation Guard)**: Không thể kích hoạt `PriceList` chưa có `PriceListItem` nào.
- **BR-012 (Tax & Deposit Rate Boundary)**: `tax_rate` và `deposit_rate` phải là số dương hoặc bằng 0, không vượt quá 100 (%).
- **BR-001 (RBAC)**: Chỉ `LOGISTICS_MANAGER` được phép tạo, chỉnh sửa, kích hoạt hoặc vô hiệu hoá `PriceList`.
- **BR-PL-01 (Tax Rate Applies to Invoices)**: `tax_rate` của `PriceList` đang active là thuế suất cho mọi hóa đơn tạo hoặc lưu lại sau đó (trừ `CREDIT_NOTE` luôn 0%). Thuế suất được ghi vào `Invoice.tax_rate`, nên hóa đơn đã lập không đổi khi đổi bảng giá.
- **BR-PL-02 (Active PriceList Lock)**: Bảng giá active bị khóa hoàn toàn 100% (cả header và toàn bộ dòng giá, xem BR-015 của UC-41). Muốn thay đổi bất kỳ thông tin nào thì nhân bản, sửa bản sao rồi kích hoạt.
- **BR-PL-03 (Activation Currency)**: Chỉ bảng giá `currency = VND` được kích hoạt.
- **BR-PL-04 (No Active List)**: Nếu DB đã có bảng giá nhưng không bảng nào active thì tạo hóa đơn sinh tự động trả `422 NO_ACTIVE_PRICE_LIST`. Nếu DB chưa có bảng giá nào, hệ thống dùng bảng giá mặc định trong code (giá của `business/quotation.md`).

### Dependencies

- **UC-41**: Quản lý dòng giá `PriceListItem` (bước tiếp theo sau khi tạo `PriceList`).
- **Quotation Generation Engine (Backend Automated Service)**: Khi LM tạo hoặc cập nhật bản nháp hóa đơn `QUOTATION` (IV2/IV3 trong Flow 2 cho Booking `APPROVED`, 1–9 ngựa), hệ thống tự động tra cứu `PriceList` đang `is_active` để dựng sẵn các dòng phí cố định (không cho phép sửa dòng); các chi phí phát sinh khác sẽ được thu qua hóa đơn phụ thu (`SUPPLEMENTARY`).
- **Services**: PriceList Service, Auth/RBAC Service.

---

## Non-Functional

- **Performance**: Tạo/cập nhật `PriceList` hoàn thành trong `<= 300ms`.
- **Security**: Toàn bộ endpoint quản lý `PriceList` yêu cầu JWT hợp lệ với claim role `LOGISTICS_MANAGER`.
- **Rate Limiting**: Tối đa 30 request/phút/user cho API quản lý bảng giá (cửa sổ cố định 1 phút, vượt thì `429 TOO_MANY_REQUESTS`).

---

## Out of Scope

- Màn hình/API xem lịch sử thay đổi bảng giá. Thay đổi đã được ghi vào `CatalogAuditLog` (`entity_type = PriceList`) nhưng chưa có API đọc.
- Import bảng giá từ file Excel/CSV.
- Phê duyệt đa cấp khi thay đổi bảng giá.
- Bảng giá theo từng khách hàng (customer-specific pricing).

