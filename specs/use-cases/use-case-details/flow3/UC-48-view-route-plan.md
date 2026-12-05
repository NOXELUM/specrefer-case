---
id: UC-48
links:
  depends_on:
    - ref: API-F3-ROUTE-PLAN
      why: "API RP2, RP3: danh sách và chi tiết Route Plan"
    - ref: BR-003
      why: "Phân quyền theo vai trò cho thao tác"
  related:
    - ref: UC-66
      why: "Vị trí thời gian thực trên lộ trình"
---
# UC-48: Xem lộ trình (View Route Plan)

## Metadata

- **Story**: Là Điều phối viên Lộ trình (Phạm Hoàng Nam) hoặc Quản lý Logistics (Trần Anh Tuấn), tôi muốn xem toàn bộ thông tin chi tiết của một Kế hoạch Lộ trình (`RoutePlan`), bao gồm tuyến đường di chuyển, danh sách các chặng, thời gian dự kiến/thực tế, trạm dừng nghỉ, phương tiện chuyên dụng, hãng hàng không/bên thứ 3 và nhân sự phụ trách để kiểm tra và giám sát.
- **Context**: UC-48 thuộc Flow 3. Tính năng này cho phép các vai trò quản lý nội bộ xem tổng thể bức tranh lộ trình của chuyến vận chuyển ở mọi giai đoạn (soạn thảo, chờ duyệt, đã duyệt, đang di chuyển, hoàn tất). Dữ liệu thể hiện trực quan trên bản đồ kèm bảng dòng thời gian (Timeline).
- **Sprint**: 3
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập với vai trò `FLEET_ROUTE_COORDINATOR` hoặc `LOGISTICS_MANAGER`.
- `RoutePlan` của `TransportPlan` đã được khởi tạo.

### Trigger

- Người dùng chọn "Xem Lộ trình" (View Route Plan) từ trang chi tiết Transport Plan hoặc danh sách Kế hoạch Lộ trình.

## Flow

### Main Flow

1. Người dùng chọn xem lộ trình của một Kế hoạch vận chuyển (`TransportPlan`).
2. Hệ thống gửi yêu cầu lấy toàn bộ dữ liệu `RoutePlan` liên quan.
3. Hệ thống hiển thị giao diện Chi tiết Lộ trình gồm 2 vùng chính:
   - **Bản đồ Tuyến đường (Interactive Map View)**: Hiển thị sơ đồ di chuyển, vị trí các điểm mốc (Điểm xuất phát, Trạm dừng nghỉ 45 phút, Trạm BCP kiểm dịch, Cửa khẩu hải quan, Trạm nghỉ 24h, Điểm đích).
   - **Bảng Danh sách Chặng (Route Segment List & Timeline)**:
     - Thứ tự các chặng (`sequence_number`)
     - Điểm đi - Điểm đến của từng chặng
     - Quãng đường (km) và Thời gian di chuyển dự kiến (ETA)
     - Phương tiện gán cho chặng (Biển số xe / Loại container / Mã chuyến bay)
     - Nhân sự phụ trách (Tài xế, Escort nội bộ) HOẶC Nhà cung cấp bên thứ 3 (`provider_id` - nếu chặng thuê ngoài)
     - Trạng thái chặng (`PENDING` / `IN_PROGRESS` / `COMPLETED`)
4. Người dùng có thể chuyển đổi giữa các `RoutePlan` khác nhau thuộc cùng `TransportPlan`. Hệ thống xác định **lộ trình chính** là `RoutePlan` mà toàn bộ `RoutePlanRoute` cấu thành có loại `PRIMARY`; **lộ trình dự phòng** là `RoutePlan` có chứa các `RoutePlanRoute` mang loại khác `PRIMARY` 

### Alternative Flow

#### ALT-01: Xuất file sơ đồ lộ trình (Export PDF Route Summary)

1. Tại bước 3, người dùng nhấp chọn "Xuất Báo cáo Lộ trình (PDF)".
2. Hệ thống tổng hợp dữ liệu bản đồ và lịch trình, sinh tệp PDF tóm tắt lộ trình để in ấn hoặc đính kèm hồ sơ.

### Exception Flow

#### EXC-01: Lộ trình chưa được khởi tạo

1. Người dùng cố gắng xem lộ trình của một `TransportPlan` nhưng Coordinator chưa bấm tạo `RoutePlan`.
2. Hệ thống hiển thị thông báo: "This transport plan does not have a Route Plan created yet. Please create a Route Plan first."

## Acceptance Criteria

### AC-001: Hiển thị đầy đủ thông tin lộ trình và đối tác bên thứ 3

- **Given**: `RoutePlan` có 2 chặng nội bộ và 1 chặng thuê ngoài đối tác hàng không Lufthansa.
- **When**: Manager xem chi tiết lộ trình.
- **Then**: Hệ thống hiển thị rõ ràng tài xế nội bộ cho 2 chặng xe và hiển thị Provider Lufthansa (`provider_id`) cho chặng hàng không, không có lỗi thiếu thông tin tài xế.

### AC-002: Phân biệt và hiển thị đúng Tuyến chính và Tuyến dự phòng

- **Given**: Chuyến đi có 2 `RoutePlan`: một `RoutePlan` có toàn bộ segment là `PRIMARY` (lộ trình chính) và một `RoutePlan` có các segment là `CONTINGENCY` (lộ trình dự phòng).
- **When**: Người dùng xem danh sách `RoutePlan` và chọn `RoutePlan` dự phòng.
- **Then**: Hệ thống vẽ đúng sơ đồ tuyến đường dự phòng và danh sách chặng `CONTINGENCY` tương ứng, phân biệt rõ với lộ trình chính.

## References

### TDDs

- TDD-003: Kiến trúc Lập Kế hoạch Lộ trình & Điều phối Phương tiện

### Rules

- BR-003: Phân quyền RBAC
- Quy tắc 3rd Party Provider: Gắn `provider_id` trực tiếp với tuyến đường, hiển thị thông tin nhà cung cấp trên giao diện.

### Dependencies

- Map API Service (OpenStreetMap / Mapbox), PDF Export Engine

## Non-Functional

- Performance: Hiển thị bản đồ và dòng thời gian chặng dưới 2.0 giây.
- Usability: Trực quan hóa lộ trình bằng mã màu trạng thái chuẩn Châu Âu.

## Out of Scope

- Theo dõi GPS vị trí xe thời gian thực của tài xế (thuộc Flow 4 / UC-66).
