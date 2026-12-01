# UC-07: Tạo yêu cầu vận chuyển mới (Create New Transport Booking)

## Metadata

- **Story**: Là Khách hàng (David Michael - Chủ sở hữu hoặc đại diện CLB Đua ngựa), tôi muốn khởi tạo một yêu cầu vận chuyển ngựa đua mới trên ứng dụng Web responsive bao gồm thông tin điểm đi, điểm đến và thời gian khởi hành mong muốn để yêu cầu công ty logistics kiểm tra và xử lý chuyến vận chuyển.
- **Context**: UC-07 thuộc Flow 1 (Quản lý Tài khoản và Yêu cầu Vận chuyển). Khách hàng sau khi đăng nhập thành công có thể khởi tạo yêu cầu đặt dịch vụ vận chuyển ngựa đua xuyên biên giới Châu Âu (BR-005). Yêu cầu được hệ thống sinh mã định danh duy nhất (Booking Code format `REQ-YYYYMMDD-XXXX`), mặc định chuyển sang trạng thái "Chờ duyệt" (`PENDING`) và lưu trữ mốc thời gian tạo. Hệ thống vận hành trên nền tảng Web responsive (BR-004) với giao diện Tiếng Anh (BR-005).
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: HoangNT20
- **Assignee**:
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Khách hàng đã đăng nhập thành công vào hệ thống với vai trò `CUSTOMER` và có phiên làm việc hợp lệ.
- Khách hàng đang ở giao diện Bảng điều khiển Khách hàng (Customer Dashboard) hoặc Trang danh sách yêu cầu.

### Trigger

- Khách hàng nhấp chọn nút "Create Transport Booking" hoặc "+ New Booking" trên giao diện Web app.

## Flow

### Main Flow

1. Khách hàng nhấp nút "+ New Booking" trên thanh menu hoặc giao diện quản lý yêu cầu.
2. Hệ thống hiển thị biểu mẫu "Create Transport Booking" với các thông tin cần nhập:
   - Pickup Address & Map Picker (Địa chỉ điểm đón kèm bản đồ Geoapify - tự động xác định `origin_latitude`, `origin_longitude` dạng `decimal(10,4)`)
   - Destination Address & Map Picker (Địa chỉ điểm đến kèm bản đồ Geoapify - tự động xác định `destination_latitude`, `destination_longitude` dạng `decimal(10,4)`)
   - Expected Departure Date & Time (Ngày và giờ mong muốn khởi hành)
   - Transport Type (Loại hình vận chuyển: Đường bộ / Kết hợp hàng không - đường biển)
   - General Notes (Ghi chú chung cho đơn hàng - không bắt buộc)
3. Khách hàng tìm kiếm địa chỉ hoặc ghim vị trí trên bản đồ Geoapify, chọn thời gian khởi hành và loại hình vận chuyển.
4. Khách hàng nhấp chọn "Save & Continue to Add Racehorses" hoặc "Submit Booking".
5. Hệ thống kiểm tra dữ liệu đầu vào phía client:
   - Điểm đi và điểm đến không được để trống, tọa độ hợp lệ và phải thuộc phạm vi địa lý Châu Âu (BR-005, BR-018).
   - Thời gian khởi hành mong muốn phải tuân thủ thời gian đăng ký trước tối thiểu (BR-017, BR-030): tối thiểu 21 ngày với nội địa và 60 ngày với vận chuyển xuyên biên giới.
6. Hệ thống tạo mã yêu cầu vận chuyển duy nhất (`REQ-YYYYMMDD-XXXX`), lưu thông tin cùng 4 trường tọa độ (`origin_latitude/longitude`, `destination_latitude/longitude`) vào CSDL với trạng thái `PENDING` (Chờ duyệt) và gắn thông tin người tạo (`created_by = Customer ID`).
7. Hệ thống hiển thị thông báo thành công: "Transport booking REQ-YYYYMMDD-XXXX created successfully as PENDING."
8. Hệ thống điều hướng khách hàng sang màn hình Thêm danh sách ngựa và yêu cầu đặc biệt (UC-08) hoặc màn hình Chi tiết yêu cầu (UC-12).

### Alternative Flow

*Không có luồng rẽ nhánh cho chức năng này.*

### Exception Flow

#### EXC-01: Ngày khởi hành mong muốn không đủ thời gian chuẩn bị (Lead Time)

1. Tại bước 5 của Luồng chính, khách hàng chọn ngày khởi hành không đủ thời gian đăng ký trước tối thiểu (dưới 21 ngày cho nội địa hoặc dưới 60 ngày cho quốc tế).
2. Hệ thống hiển thị thông báo lỗi dưới ô chọn thời gian: "Departure date must be at least 21 days in advance for domestic or 60 days for international transport to ensure quarantine and legal clearance."
3. Khách hàng chọn lại thời gian hợp lệ và tiếp tục.

#### EXC-02: Địa chỉ điểm đi và điểm đến trùng nhau

1. Tại bước 5 của Luồng chính, địa chỉ Pickup Address và Destination Address giống hệt nhau hoặc tọa độ cách nhau dưới 100 mét.
2. Hệ thống hiển thị thông báo lỗi: "Destination address must be different from pickup address."
3. Khách hàng điều chỉnh lại địa chỉ và thực hiện lại thao tác.

## Acceptance Criteria

### AC-001: Khởi tạo yêu cầu vận chuyển mới thành công với tọa độ bản đồ

- **Given**: Khách hàng đã đăng nhập và đang ở màn hình tạo yêu cầu.
- **When**: Khách hàng chọn điểm đi "Paris Stables, France" (tọa độ `48.8566`, `2.3522`), điểm đến "Aachen Equestrian Center, Germany" (tọa độ `50.7753`, `6.0839`), chọn ngày khởi hành sau 65 ngày và nhấn "Submit Booking".
- **Then**: Hệ thống sinh mã yêu cầu `REQ-YYYYMMDD-XXXX`, lưu 4 trường tọa độ, đặt trạng thái `PENDING`, lưu thời gian tạo và điều hướng đến bước tiếp theo kèm thông báo "Transport booking created successfully."

### AC-002: Chặn chọn thời gian khởi hành không đủ Lead Time

- **Given**: Khách hàng nhập điểm đi, điểm đến quốc tế và chọn ngày khởi hành sau 15 ngày.
- **When**: Khách hàng nhấn "Submit Booking".
- **Then**: Hệ thống báo lỗi yêu cầu thời gian chuẩn bị tối thiểu 60 ngày cho vận chuyển quốc tế và không lưu yêu cầu.

## References

### TDDs

- TDD-002: Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (European Scope & English Only)
- BR-016: Quy định Mã Yêu cầu & Trạng thái Ban đầu của Đơn hàng
- BR-017 & BR-030: Quy định Thời gian Khởi hành Mong muốn Tối thiểu (Lead Time 21/60 ngày)
- BR-018: Quy định Địa điểm Khởi hành, Điểm đến & Tọa độ Bản đồ (Geoapify Map Coordinates)

### Dependencies

- Dịch vụ bản đồ & Geocoding Geoapify API (tọa độ latitude, longitude decimal 10,4)

## Non-Functional

- Security: Xác thực vai trò `CUSTOMER` qua JWT Token, đảm bảo khách hàng chỉ tạo được yêu cầu cho chính mình.
- Compatibility: Vận hành mượt mà trên giao diện Web responsive (Desktop, Tablet, Mobile).

## Out of Scope

- Tự động lập lịch di chuyển chi tiết (do Coordinator thực hiện ở Flow 3).
- Phê duyệt tự động yêu cầu vận chuyển (phải qua xem xét của Logistics Manager ở UC-13).
