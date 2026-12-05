---
id: UC-52
links:
  depends_on:
    - ref: API-F3-TRANSPORT-PROVIDER-THUE-NGOAI
      why: "API OS1: gán hoặc gỡ thuê ngoài cho chặng"
    - ref: UC-51
      why: "Chọn nhà cung cấp từ danh mục đối tác"
    - ref: BR-003
      why: "Phân quyền theo vai trò cho thao tác"
    - ref: BR-043
      why: "Chặng AIR và SEA phải thuê ngoài"
---
# UC-52: Lựa chọn dịch vụ vận chuyển thuê ngoài (Select Outsource Transport Services)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Trần Anh Tuấn), tôi muốn lựa chọn đối tác vận chuyển bên thứ 3 (`TransportProvider`) và loại dịch vụ phù hợp cho chặng đường không sử dụng phương tiện nội bộ, gắn trực tiếp `transport_provider_id` với chặng lộ trình để đảm bảo chuyến đi được thực hiện thông suốt.
- **Context**: UC-52 thuộc Flow 3. Khi một chặng vận chuyển trong `RoutePlan` (ví dụ: chặng bay qua đại dương, đường thủy hoặc chặng trung chuyển nội địa tại quốc gia đặc thù) không dùng đội xe/tài xế công ty, Manager lựa chọn nhà cung cấp từ danh mục (UC-51). Hệ thống **gắn `transport_provider_id` vào chặng lộ trình (`RoutePlanRoute`)**, lưu `service_type` và `note` vào chặng đó, đồng thời ẩn yêu cầu nhập `driver_id` và `escort_id` nội bộ theo đúng quy tắc nghiệp vụ thuê ngoài.
- **Sprint**: 3
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đăng nhập với vai trò `LOGISTICS_MANAGER`.
- `TransportPlan` đã tồn tại trên hệ thống.
- `RoutePlan` đã có các chặng đường (`RoutePlanRoute`) được xác định.
- Danh mục `TransportProvider` đã có các đối tác ở trạng thái `status = 'ACTIVE'` và `is_deleted = false`.

### Trigger

- Manager bấm chọn nút "Chọn Dịch vụ Thuê ngoài" (Outsource Segment) cho một chặng đường cụ thể trên màn hình lập kế hoạch.

## Flow

### Main Flow

1. Manager mở chi tiết danh sách các chặng trong `RoutePlan` của chuyến đi (`transport_plan_id`).
2. Manager chọn một chặng di chuyển (ví dụ: Chặng bay từ Frankfurt FRK đến London LHR, hoặc chặng đường thủy từ Rotterdam đến Hull).
3. Manager đánh dấu hình thức thực hiện: "Thuê ngoài 3rd Party Provider".
4. Hệ thống hiển thị danh sách các `TransportProvider` có `status = 'ACTIVE'` và `supported_modes` phù hợp với loại hình chặng (Hàng không / Đường bộ / Đường thủy).
5. Manager chọn Nhà cung cấp (`transport_provider_id`, ví dụ: `provider_code = 'PRV-LUFTHANSA-01'`).
6. Manager nhập thông tin bổ sung:
   - Loại dịch vụ (`service_type` - ví dụ: `AIR_STALL_CHARTER`, `FERRY_SEA_CROSSING`)
   - Số hiệu chuyến bay / Mã tham chiếu booking dịch vụ thuê ngoài / AWB (`note` / Booking Reference)
7. Manager nhấp chọn "Xác nhận Liên kết Đối tác".
8. Hệ thống thực hiện:
   - Cập nhật `transport_provider_id`, `service_type`, và `note` trực tiếp vào bản ghi chặng `RoutePlanRoute`.
   - Ẩn/loại bỏ yêu cầu gán `driver_id` và `escort_id` nội bộ cho chặng này.
   - Cập nhật chi phí thuê ngoài vào kế hoạch tài chính của Transport Plan.
9. Hệ thống gửi thông báo xác nhận cho Route Coordinator và hiển thị biểu tượng "3rd Party Outsourced" kèm tên đối tác trên sơ đồ chặng.

### Alternative Flow

#### ALT-01: Hủy chọn thuê ngoài và chuyển về phương tiện nội bộ

1. Tại bước 3, Manager đổi hình thức chặng từ "Thuê ngoài" sang "Đội xe Nội bộ".
2. Hệ thống hủy liên kết `transport_provider_id` khỏi chặng `RoutePlanRoute` và bật lại yêu cầu phân công Tài xế (`driver_id`) và Escort (`escort_id`) nội bộ ở UC-46.

### Exception Flow

#### EXC-01: Chưa chọn đối tác vận chuyển

1. Manager bấm lưu chặng thuê ngoài nhưng không chọn `transport_provider_id` từ danh sách.
2. Hệ thống chặn và báo lỗi: "Please select a valid Transport Provider for this outsourced segment."

## Acceptance Criteria

### AC-001: Lưu thành công transport_provider_id vào RoutePlanRoute

- **Given**: Chặng vận chuyển đường hàng không từ Frankfurt đến London.
- **When**: Manager chọn Lufthansa Cargo (`transport_provider_id = 55`), nhập `service_type = 'AIR_CHARTER'`, nhập mã AWB vào `note` và bấm Xác nhận.
- **Then**: Hệ thống cập nhật `transport_provider_id = 55`, `service_type = 'AIR_CHARTER'`, và `note` vào `RoutePlanRoute`, bỏ qua yêu cầu gán tài xế nội bộ.

### AC-002: Tuyệt đối không yêu cầu driver_id và escort_id nội bộ khi thuê ngoài

- **Given**: Chặng được đánh dấu là Thuê ngoài 3rd Party và đã gán `provider_id`.
- **When**: Hệ thống kiểm tra điều kiện hoàn thành phân công (UC-46).
- **Then**: Chặng thuê ngoài được tính là hoàn thành phân công ngay khi đã gắn `transport_provider_id` hợp lệ.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- Quy tắc 3rd Party Provider: `escort_id` + `driver_id` $\rightarrow$ `transport_provider_id`, không quản lý chi tiết đơn hàng với bên thứ 3.
- BR-003: Phân quyền RBAC

### Dependencies

- Services: Transport Provider Service, Route Management Service

## Non-Functional

- Data Integrity: Đảm bảo tính nhất quán dữ liệu khi hủy gán `transport_provider_id` thì bắt buộc yêu cầu nhập lại tài xế nội bộ cho chặng `RoutePlanRoute`.

## Out of Scope

- Quản lý API theo dõi hành trình tự động của hãng hàng không/đường thủy bên thứ 3.
