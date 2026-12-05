---
id: UC-51
links:
  depends_on:
    - ref: API-F3-TRANSPORT-PROVIDER-THUE-NGOAI
      why: "API PV1–PV6: quản lý đối tác vận chuyển"
    - ref: BR-003
      why: "Chỉ Logistics Manager quản lý danh mục đối tác"
  required_by:
    - ref: UC-52
      why: "Chọn nhà cung cấp từ danh mục đối tác"
---
# UC-51: Quản lý đối tác vận chuyển (Manage Transport Providers)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Trần Anh Tuấn), tôi muốn quản lý danh mục các đối tác vận chuyển bên thứ 3 (`TransportProvider` - hãng hàng không, đơn vị xe tải/đường thủy thuê ngoài chuyên dụng) để thiết lập danh sách đối tác tin cậy và sẵn sàng gán `transport_provider_id` vào các kế hoạch và chặng vận chuyển thuê ngoài.
- **Context**: UC-51 thuộc Flow 3. Khi các chuyến vận chuyển xuyên biên giới cần sử dụng đường hàng không (Air Charter / Stall flight), đường thủy hoặc chặng đường bộ thuê ngoài đối tác local, hệ thống sử dụng danh mục Master Data `TransportProvider`. Dữ liệu bảng `TransportProvider` phục vụ cho việc gắn `transport_provider_id` trực tiếp vào chặng `RoutePlanRoute` (UC-43, UC-46, UC-52). **Hệ thống không quản lý chi tiết đơn hàng hay tài xế nội bộ của bên thứ 3**, mà chỉ quản lý thông tin nhà cung cấp và năng lực phương thức vận chuyển hỗ trợ.
- **Sprint**: 3
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập với vai trò `LOGISTICS_MANAGER`.

### Trigger

- Manager chọn menu "Quản lý Đối tác Vận chuyển" (Transport Providers) trên Web Dashboard.

## Flow

### Main Flow

1. Manager truy cập màn hình Quản lý Đối tác Vận chuyển.
2. Hệ thống hiển thị danh sách các Nhà cung cấp dịch vụ vận tải bên thứ 3 (`TransportProvider`):
   - Mã nhà cung cấp (`provider_code` - ví dụ: `PRV-EUR-001`, PK: `transport_provider_id`)
   - Tên đơn vị đối tác (`provider_name` - ví dụ: Lufthansa Cargo, Jan de Rijk Logistics)
   - Trạng thái hoạt động (`status` - `ACTIVE` / `INACTIVE` / `SUSPENDED`)
   - Người liên hệ (`contact_name`), Số điện thoại (`phone`), Email (`email`)
   - Địa chỉ (`address`), Quốc gia (`country`)
   - Mã số thuế (`tax_code`)
   - Phương thức hỗ trợ (`supported_modes` - ví dụ: `ROAD`, `AIR`, `SEA` hoặc chuỗi kết hợp)
   - Ghi chú (`note`)
3. Manager có thể chọn các thao tác:
   - **Thêm Đối tác Mới**: Nhập `provider_code`, `provider_name`, `tax_code`, `supported_modes` (AIR/ROAD/SEA), `contact_name`, `phone`, `email`, `address`, `country`, `note`.
   - **Cập nhật Thông tin**: Chỉnh sửa thông tin liên hệ, địa chỉ, bổ sung `supported_modes`, cập nhật `note`.
   - **Đổi Trạng thái / Xóa mềm**: Chuyển `status` sang `INACTIVE`/`SUSPENDED`, hoặc thực hiện xóa mềm (`is_deleted = true`, ghi nhận `deleted_at`, `deleted_by_account_id`).
4. Manager nhấn "Lưu Thông tin Đối tác".
5. Hệ thống kiểm tra dữ liệu phía server (kiểm tra duy nhất `provider_code` và `tax_code`) và lưu vào bảng `TransportProvider`.
6. Hệ thống hiển thị thông báo thành công và cập nhật danh sách đối tác sẵn sàng cho việc chọn dịch vụ thuê ngoài (`RoutePlanRoute` - UC-52).

### Alternative Flow

#### ALT-01: Lọc đối tác theo phương thức vận chuyển (supported_modes) và trạng thái

1. Tại bước 2, Manager chọn bộ lọc "Phương thức: `AIR`" hoặc "Trạng thái: `ACTIVE`".
2. Hệ thống lọc và chỉ hiển thị các đối tác có `supported_modes` chứa từ khóa được chọn và `is_deleted = false`.

#### ALT-02: Đổi trạng thái hoặc xóa mềm nhà cung cấp

1. Tại bước 3, Manager chọn một nhà cung cấp và bấm "Ngừng hoạt động" hoặc "Xóa".
2. Hệ thống cập nhật `status = 'INACTIVE'` hoặc `is_deleted = true`, lưu vết `deleted_at` và `deleted_by_account_id`. Bản ghi bị ẩn khỏi danh sách chọn mới nhưng giữ nguyên tính toàn vẹn dữ liệu tham chiếu quá khứ.

### Exception Flow

#### EXC-01: Thêm trùng mã đối tác hoặc mã số thuế

1. Manager nhập `provider_code` hoặc `tax_code` đã tồn tại trong CSDL (với `is_deleted = false`).
2. Hệ thống từ chối lưu và báo lỗi: "Transport Provider with this Code / Tax ID already exists."

## Acceptance Criteria

### AC-001: Thêm mới đối tác bên thứ 3 thành công theo cấu trúc CSDL

- **Given**: Manager nhập thông tin hãng Lufthansa Cargo với `provider_code = 'PRV-LUFTHANSA-01'`, `tax_code = 'DE123456789'`, `supported_modes = 'AIR'`.
- **When**: Nhấn lưu thông tin.
- **Then**: Hệ thống tạo bản ghi `TransportProvider` mới với `transport_provider_id` tự tăng, `status = 'ACTIVE'`, `is_deleted = false`, lưu đúng các trường contact/address/country.

### AC-002: Đảm bảo không quản lý chi tiết đơn hàng nội bộ của 3rd Party

- **Given**: Đối tác `TransportProvider` được chọn.
- **When**: Xem thông tin chi tiết đối tác trên hệ thống.
- **Then**: Hệ thống chỉ hiển thị thông tin master (`provider_code`, `provider_name`, `supported_modes`, liên hệ), tuyệt đối không yêu cầu cấu hình danh sách tài xế hay phương tiện nội bộ của đối tác.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-003: Phân quyền RBAC (Chỉ `LOGISTICS_MANAGER` quản lý Provider catalog)
- Quy tắc 3rd Party Provider: Không quản lý chi tiết đơn hàng với bên thứ 3, chỉ quản lý danh mục `TransportProvider`.

### Dependencies

- Services: Transport Provider Master Service

## Non-Functional

- Security: Phân quyền bảo vệ thông tin hợp đồng thương mại đối tác.
- Data Integrity: Mã `provider_code` duy nhất, xóa mềm qua `is_deleted` bảo vệ lịch sử giao dịch.

## Out of Scope

- Quản lý công nợ hóa đơn chi tiết hàng ngày với từng nhà cung cấp (thuộc Flow 1).
