---
id: UC-08
links:
  depends_on:
    - ref: BR-003
      why: "Quyền thao tác theo vai trò người dùng"
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-016
      why: "Mã định danh và trạng thái Booking ban đầu"
    - ref: BR-017
      why: "Thời gian đặt trước ngày khởi hành"
    - ref: BR-018
      why: "Kiểm tra địa chỉ và tọa độ bản đồ"
    - ref: BR-030
      why: "Ngưỡng 21 hoặc 60 ngày đặt trước"
    - ref: BR-BOOKING-02
      why: "Giới hạn một đến chín ngựa mỗi Booking"
    - ref: ENT-Booking
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: ENT-BookingHorse
      why: "Liên kết ngựa với yêu cầu vận chuyển"
    - ref: ENT-BookingStatusHistory
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: ENT-Horse
      why: "Định danh và quyền sở hữu ngựa"
    - ref: API-F1-YEU-CAU-VAN-CHUYEN
      why: "B1 tạo Booking"
---
# UC-08: Tạo yêu cầu vận chuyển mới (Create New Transport Booking)

## Metadata

- **Story**: Là Khách hàng (David Michael - Chủ sở hữu hoặc đại diện CLB Đua ngựa), tôi muốn khởi tạo một yêu cầu vận chuyển ngựa đua mới trên ứng dụng Web responsive bao gồm thông tin điểm đi, điểm đến và thời gian khởi hành mong muốn để yêu cầu công ty logistics kiểm tra và xử lý chuyến vận chuyển.
- **Context**: UC-08 thuộc Flow 1 (Quản lý Tài khoản và Yêu cầu Vận chuyển). Khách hàng sau khi đăng nhập thành công có thể khởi tạo yêu cầu đặt dịch vụ vận chuyển ngựa đua trong phạm vi **27 quốc gia EU + Vương quốc Anh (`GB`)** (BR-005). Yêu cầu được hệ thống sinh mã định danh duy nhất (Booking Code format `REQ-YYYYMMDD-XXXX`), mặc định chuyển sang trạng thái `PENDING` (ghi 1 dòng lịch sử `SUBMIT`: `null` $\rightarrow$ `PENDING`) và lưu trữ mốc thời gian tạo. Việc chọn loại hình vận chuyển (`ROAD`, `SEA`, `AIR`) cho từng chặng do Coordinator thiết lập ở Flow 3 (`UC-43`), và mốc giờ khởi hành chi tiết được lập ở `TransportPlan` (`UC-44`). Hệ thống vận hành trên nền tảng Web responsive (BR-004) với giao diện Tiếng Anh (BR-005).
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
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
2. Hệ thống hiển thị biểu mẫu "Create Transport Booking" gồm các thông tin (`POST /api/v1/bookings`):
   - **Pickup Address, Country & Map Picker**: Địa chỉ (`originAddress`), quốc gia chuẩn ISO 3166-1 alpha-2 (`originCountry`), bản đồ Geoapify tự động lấy cặp tọa độ `originLatitude`, `originLongitude` dạng `decimal(10,4)` (bắt buộc đủ cả 4 trường tọa độ).
   - **Destination Address, Country & Map Picker**: Địa chỉ (`destinationAddress`), quốc gia chuẩn ISO 3166-1 alpha-2 (`destinationCountry`), bản đồ Geoapify tự động lấy cặp tọa độ `destinationLatitude`, `destinationLongitude` dạng `decimal(10,4)`.
   - **Requested Departure Date** (`requestedDepartureDate`): Ngày khởi hành mong muốn theo định dạng `date` (`YYYY-MM-DD`, không bao gồm giờ/phút).
   - **Requested Arrival Date** (`requestedArrivalDate` - tùy chọn): Ngày mong muốn đến nơi theo định dạng `date` (`YYYY-MM-DD`, không được trước `requestedDepartureDate`).
   - **Racehorses** (`horses` - tùy chọn khi tạo, tối đa **9 con ngựa/đơn**; có thể bổ sung sau ở UC-10 trước khi duyệt): Mảng `[{ horseId, specialHandlingNotes }]` chọn từ danh sách ngựa của chính khách hàng.
   - **Trip-level Special Requirements** (`specialRequirements` - tùy chọn): Yêu cầu đặc biệt cho cả chuyến (xe điều hòa, khoang đơn, bác sĩ thú y...).
   - **Customer Note** (`customerNote` - tùy chọn): Ghi chú bổ sung của khách hàng.
3. Khách hàng tìm kiếm/ghim điểm đi và điểm đến trên bản đồ Geoapify, chọn ngày khởi hành (`YYYY-MM-DD`), chọn ngựa tham gia (tối đa 9 con) và nhập ghi chú/yêu cầu đặc biệt nếu có.
4. Khách hàng nhấp chọn **"Save & Continue to Add Racehorses"** hoặc **"Submit Booking"**.
5. Hệ thống kiểm tra dữ liệu đầu vào (Client & Server):
   - Điểm đi và điểm đến không rỗng, khác nhau, đủ cả 4 trường tọa độ hợp lệ (`lat ∈ [-90, 90]`, `lng ∈ [-180, 180]`, `decimal(10,4)`) và cả `originCountry`, `destinationCountry` thuộc danh sách **27 nước EU + Vương quốc Anh (`GB`)** chuẩn ISO 3166-1 alpha-2 (BR-005, BR-018).
   - `requestedDepartureDate` tính theo ngày UTC phải cách hiện tại tối thiểu **21 ngày (3 tuần)** nếu cùng quốc gia (`originCountry == destinationCountry` — nội địa EU/UK) và tối thiểu **60 ngày (2 tháng)** nếu khác quốc gia (quốc tế), **không giới hạn ngày tối đa** (BR-017, BR-030). Nếu gửi `requestedArrivalDate`, phải `>= requestedDepartureDate`.
   - Danh sách `horses` (nếu gửi): mỗi `horseId` phải thuộc quyền sở hữu của khách hàng, không được lặp lại (`DUPLICATE_HORSE_IN_BOOKING`) và tổng số ngựa trong 1 Booking **không vượt quá 9 con** (khớp sức chứa tối đa 1 xe chuyên dụng Tier L 7–9 ngựa).
6. Hệ thống tạo mã yêu cầu vận chuyển duy nhất (`REQ-YYYYMMDD-XXXX`), lưu thông tin Booking với 4 trường tọa độ (`decimal(10,4)`) vào CSDL ở trạng thái `PENDING` (`submitted_at = UTC NOW`), đếm `total_racehorses`, đồng thời ghi nhận 1 bản ghi khởi tạo `SUBMIT` (`previous_status = null` $\rightarrow$ `new_status = PENDING`) vào `BookingStatusHistory`.
7. Hệ thống trả về `201 Created` với thông báo *"Booking created successfully"* (`bookingId`, `bookingCode`).
8. Hệ thống điều hướng khách hàng sang màn hình Chi tiết yêu cầu (UC-14) hoặc bổ sung danh sách ngựa & yêu cầu đặc biệt (UC-10).

### Alternative Flow

*Không có luồng rẽ nhánh cho chức năng này.*

### Exception Flow

#### EXC-01: Ngày khởi hành hoặc ngày đến không hợp lệ (Lead Time / Date Order)

1. Tại bước 5 của Luồng chính, `requestedDepartureDate` vi phạm lead time tối thiểu (dưới 21 ngày với tuyến nội địa cùng quốc gia EU/UK hoặc dưới 60 ngày với tuyến quốc tế) hoặc `requestedArrivalDate < requestedDepartureDate`.
2. Hệ thống từ chối và trả lỗi `400 DEPARTURE_DATE_OUT_OF_RANGE` hoặc `400 ARRIVAL_DATE_INVALID`.
3. Khách hàng chọn lại ngày hợp lệ (không bị giới hạn mức tối đa) và tiếp tục.

#### EXC-02: Địa chỉ ngoài phạm vi EU + UK, trùng lặp hoặc tọa độ thiếu / vượt 9 ngựa

1. Tại bước 5 của Luồng chính: địa chỉ đi và đến trùng nhau, ngoài phạm vi 27 nước EU + UK (`GB`), thiếu/sai tọa độ (`400 INVALID_COORDINATES`), chọn trùng ngựa (`400 DUPLICATE_HORSE_IN_BOOKING`), hoặc chọn quá **9 con ngựa**.
2. Hệ thống hiển thị thông báo lỗi tương ứng và chặn lưu.

## Acceptance Criteria

### AC-001: Khởi tạo yêu cầu vận chuyển mới thành công với tọa độ `decimal(10,4)` và ngày `YYYY-MM-DD`

- **Given**: Khách hàng đã đăng nhập và đang ở màn hình tạo yêu cầu.
- **When**: Khách hàng chọn điểm đi tại Pháp `"Paris Stables, FR"` (`48.8566`, `2.3522`), điểm đến tại Đức `"Aachen Equestrian Center, DE"` (`50.7753`, `6.0839`), chọn `requestedDepartureDate` sau 65 ngày (`YYYY-MM-DD`), chọn 2 ngựa sở hữu và nhấn **"Submit Booking"**.
- **Then**: Hệ thống trả `201 Created`, sinh mã `REQ-YYYYMMDD-XXXX`, lưu tọa độ `decimal(10,4)`, `total_racehorses = 2`, đặt trạng thái `PENDING`, ghi 1 bản ghi `SUBMIT` trong `BookingStatusHistory` và điều hướng tới UC-14/UC-10.

### AC-002: Chặn chọn ngày khởi hành không đủ Lead Time và cho phép không giới hạn ngày tối đa

- **Given**: Khách hàng chọn tuyến quốc tế (`FR` $\rightarrow$ `GB`) với `requestedDepartureDate` chỉ sau 15 ngày.
- **When**: Khách hàng nhấn **"Submit Booking"**.
- **Then**: Hệ thống trả `400 DEPARTURE_DATE_OUT_OF_RANGE` yêu cầu tối thiểu 60 ngày (21 ngày nếu nội địa trong 1 nước EU/UK). Nếu chọn ngày sau 400 ngày, hệ thống vẫn chấp nhận (không giới hạn ngày tối đa).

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
- Phê duyệt tự động yêu cầu vận chuyển (phải qua xem xét của Logistics Manager ở UC-15).
