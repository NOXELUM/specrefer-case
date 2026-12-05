---
id: UC-42
links:
  depends_on:
    - ref: API-F3-BOOKING-DA-DUYET
      why: "API AB1, AB2: danh sách và chi tiết booking đã duyệt"
    - ref: BR-003
      why: "Phân quyền theo vai trò cho thao tác"
    - ref: BR-005
      why: "Giới hạn địa lý và ngôn ngữ hiển thị"
    - ref: BR-016
      why: "Định dạng mã booking REQ"
---
# UC-42: Xem danh sách yêu cầu vận chuyển đã được phê duyệt (View Approved Transport Bookings List)

## Metadata

- **Story**: Là Điều phối viên Đội xe & Lộ trình (Route Coordinator) và Chuyên viên Vận tải (Transport Specialist), tôi muốn xem danh sách các yêu cầu vận chuyển đã được phân công sau khi khách hàng duyệt báo giá, để nắm bắt thông tin tổng thể của Booking và Transport Plan trước khi tiến hành lập Route Plan và Compliance Dossier.
- **Context**: UC-42 thuộc Flow 3. Khi một Booking được Logistics Manager duyệt, LM sẽ lập một Transport Plan (Kế hoạch vận tải tổng thể) và gửi báo giá. Nếu khách hàng duyệt báo giá, LM sẽ phân công Route Coordinator (RC) và Transport Specialist (TS). Lúc này, RC và TS sẽ nhìn thấy thông tin của Booking và Transport Plan trong danh sách công việc được phân công. Dữ liệu hiển thị bao gồm thông tin khách hàng, số lượng ngựa, điểm đi, điểm đến, yêu cầu đặc biệt từ khách hàng, cùng các thông tin từ Transport Plan (`planned start at`, `planned end at`, `planning note`, `estimated_duration_minutes`, `estimated_distance_km`).
- **Sprint**: 3
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập hệ thống với vai trò `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST` hoặc `LOGISTICS_MANAGER`.
- Có các Booking đã được khách hàng duyệt báo giá và được LM phân công cho người dùng hiện tại.

### Trigger

- Người dùng chọn menu "Assigned Bookings" hoặc "Danh sách Phân công" trên Web Dashboard.

## Flow

### Main Flow

1. Người dùng truy cập màn hình Danh sách Yêu cầu Vận chuyển được Phân công.
2. Hệ thống gửi truy vấn lấy danh sách các Booking/Transport Plan đã được gán cho người dùng.
3. Hệ thống hiển thị bảng danh sách với các thông tin:
   - Mã Booking (`REQ-YYYYMMDD-XXXX`)
   - Khách hàng (Tên CLB / Mã `CUS-XXXX-XXX`)
   - Tuyến đường (Điểm đi - Điểm đến, Quốc gia đi - Quốc gia đến)
   - Số lượng ngựa (`total_racehorses`)
   - Yêu cầu đặc biệt từ khách hàng
   - Thời gian dự kiến (`planned start at`, `planned end at`)
   - Thông tin lộ trình tổng thể (`estimated_distance_km`, `estimated_duration_minutes`)
   - Ghi chú kế hoạch (`planning note`)
   - Trạng thái Lập Lộ trình và Hồ sơ Pháp lý
4. Người dùng có thể lọc danh sách theo khoảng thời gian, trạng thái, hoặc tìm kiếm theo Mã Booking / Tên khách hàng.
5. Người dùng nhấp chọn một dòng để xem thông tin chi tiết và chuyển sang bước lập Route Plan (RC) hoặc Compliance Dossier (TS).

### Alternative Flow

#### ALT-01: Lọc các Kế hoạch vận chuyển đã được khách duyệt

1. Tại bước 4, người dùng chọn bộ lọc "Trạng thái Kế hoạch: Khách đã duyệt (`APPROVED`)".
2. Hệ thống lọc và chỉ hiển thị các Booking/Transport Plan đã được khách hàng phê duyệt báo giá.

### Exception Flow

#### EXC-01: Không có Booking nào ở trạng thái APPROVED

1. Hệ thống truy vấn CSDL và trả về danh sách rỗng.
2. Hệ thống hiển thị giao diện trống kèm thông báo: "Hiện chưa có yêu cầu vận chuyển nào ở trạng thái Đã duyệt cần lập lộ trình."

## Acceptance Criteria

### AC-001: Hiển thị đúng các đơn hàng APPROVED

- **Given**: Có 3 Booking ở trạng thái `APPROVED` và 2 Booking ở trạng thái `PENDING`.
- **When**: Route Coordinator mở màn hình UC-42.
- **Then**: Hệ thống chỉ hiển thị đúng 3 Booking ở trạng thái `APPROVED`.

### AC-002: Tìm kiếm và lọc chính xác

- **Given**: Danh sách chứa các Booking quốc tế và nội địa.
- **When**: Coordinator chọn lọc "Quốc tế Xuyên biên giới".
- **Then**: Hệ thống chỉ hiển thị các đơn hàng có điểm đi và điểm đến nằm ở hai quốc gia khác nhau thuộc khu vực Châu Âu.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện (Fleet & Route Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (RBAC - Coordinator & Manager)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (Châu Âu & Tiếng Anh)
- BR-016: Quy định Mã định danh Booking (`REQ-YYYYMMDD-XXXX`)

### Dependencies

- Dịch vụ Quản lý Booking (Booking Management Service)

## Non-Functional

- Performance: Tải và hiển thị danh sách 100 booking dưới 1.5 giây.
- Usability: Giao diện Web Responsive phân loại màu sắc trạng thái rõ ràng.

## Out of Scope

- Chỉnh sửa thông tin Booking của khách hàng (chỉ đọc).
