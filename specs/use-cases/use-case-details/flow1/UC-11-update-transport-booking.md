---
id: UC-11
links:
  depends_on:
    - ref: BR-003
      why: "Quyền thao tác theo vai trò người dùng"
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-017
      why: "Thời gian đặt trước ngày khởi hành"
    - ref: BR-018
      why: "Kiểm tra địa chỉ và tọa độ bản đồ"
    - ref: BR-020
      why: "Chỉ sửa Booking và danh sách ngựa khi hợp lệ"
    - ref: BR-030
      why: "Ngưỡng 21 hoặc 60 ngày đặt trước"
    - ref: ENT-Booking
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: ENT-BookingStatusHistory
      why: "Lưu chuyển trạng thái yêu cầu vận chuyển"
    - ref: API-F1-YEU-CAU-VAN-CHUYEN
      why: "B5 cập nhật Booking"
---
# UC-11: Cập nhật thông tin yêu cầu (Update Transport Booking Information)

## Metadata

- **Story**: Là Khách hàng (David Michael - Chủ sở hữu hoặc đại diện CLB Đua ngựa), tôi muốn thay đổi các thông tin tổng quan của yêu cầu vận chuyển (Điểm đi, Điểm đến, Ngày khởi hành/ngày đến mong muốn, Yêu cầu đặc biệt toàn chuyến, Ghi chú) khi yêu cầu đang ở trạng thái `PENDING` để đảm bảo thông tin luôn chính xác trước khi Logistics Manager phê duyệt.
- **Context**: UC-11 thuộc Flow 1 (Quản lý Tài khoản và Yêu cầu Vận chuyển). Khách hàng có thể cần điều chỉnh địa điểm hoặc ngày di chuyển do thay đổi lịch thi đấu hoặc lịch kiểm dịch (`PATCH /api/v1/bookings/{bookingId}`). Điều kiện tiên quyết là yêu cầu vận chuyển phải ở trạng thái `PENDING` (chỉ Customer sở hữu mới được cập nhật; nếu đã `APPROVED`, khách hàng liên hệ CS/LM để xử lý hủy theo đàm phán ở UC-12 ALT-02 — hệ thống không hoàn nguyên đơn về `DRAFT`). Khi cập nhật, hệ thống sử dụng khóa lạc quan (`lastUpdatedAt`) chống ghi đè, giữ nguyên trạng thái `PENDING`, cập nhật `updated_at` và **không** sinh bản ghi mới trong `BookingStatusHistory`. Hệ thống chạy trên nền tảng Web responsive (BR-004) với giao diện Tiếng Anh và phạm vi 27 nước EU + UK (`GB`) (BR-005).
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Khách hàng đã đăng nhập thành công với vai trò `CUSTOMER`.
- Yêu cầu vận chuyển tồn tại trên hệ thống và đang ở trạng thái `PENDING`.
- Khách hàng là người sở hữu (người tạo) của yêu cầu vận chuyển này.

### Trigger

- Khách hàng nhấp chọn nút "Edit Booking" trên màn hình Danh sách yêu cầu hoặc Chi tiết yêu cầu.

## Flow

### Main Flow

1. Khách hàng xem thông tin chi tiết một yêu cầu vận chuyển ở trạng thái `PENDING`.
2. Khách hàng nhấp chọn nút "Edit Booking".
3. Hệ thống hiển thị biểu mẫu chỉnh sửa thông tin yêu cầu vận chuyển chứa dữ liệu hiện tại (`PATCH /api/v1/bookings/{bookingId}`):
   - Pickup Address, Country & Map Picker (`originAddress`, `originCountry`, `originLatitude`, `originLongitude` dạng `decimal(10,4)`)
   - Destination Address, Country & Map Picker (`destinationAddress`, `destinationCountry`, `destinationLatitude`, `destinationLongitude` dạng `decimal(10,4)`)
   - Requested Departure Date (`requestedDepartureDate`, định dạng `date` `YYYY-MM-DD`)
   - Requested Arrival Date (`requestedArrivalDate`, định dạng `date` `YYYY-MM-DD`, tùy chọn)
   - Special Requirements (`specialRequirements` - yêu cầu đặc biệt cho cả chuyến)
   - Customer Note (`customerNote` - ghi chú của khách hàng)
   *(Ghi chú: Hệ thống đính kèm `lastUpdatedAt` — giá trị `updatedAt` hiện tại mà FE đang giữ — để kiểm tra đồng thời khi lưu).*
4. Khách hàng thực hiện chỉnh sửa các thông tin cần thay đổi (nếu đổi vị trí trên bản đồ Geoapify, FE gửi đủ địa chỉ, quốc gia ISO-2 và cả cặp tọa độ latitude/longitude).
5. Khách hàng nhấp chọn **"Save Changes"**.
6. Hệ thống thực hiện kiểm tra tính hợp lệ phía Backend:
   - Quyền sở hữu: đúng khách hàng tạo đơn (truy cập đơn của người khác trả `404 BOOKING_NOT_FOUND`).
   - Trạng thái yêu cầu vẫn đang là `PENDING` (nếu đã đổi trạng thái trả `409 INVALID_BOOKING_STATUS`).
   - Kiểm tra đồng thời (`lastUpdatedAt`): nếu `Booking.updated_at` trong DB đã mới hơn `lastUpdatedAt`, trả `409 BOOKING_MODIFIED` (*"The booking was just modified. Please reload the page"*).
   - Địa chỉ điểm đi và điểm đến không được để trống, cặp tọa độ `lat`/`lng` (`decimal(10,4)`) phải gửi cùng nhau và cả hai quốc gia thuộc 27 nước EU + Vương quốc Anh (`GB`, chuẩn ISO 3166-1 alpha-2 - BR-005, BR-018).
   - `requestedDepartureDate` sau khi chỉnh sửa phải tuân thủ Lead Time dựa theo **tuyến sau khi sửa** (tối thiểu 21 ngày với cùng 1 quốc gia EU/UK, tối thiểu 60 ngày với khác quốc gia, tính theo UTC, **không giới hạn ngày tối đa** - BR-017, BR-030); `requestedArrivalDate` (nếu có) không được trước `requestedDepartureDate`.
7. Hệ thống cập nhật các trường thông tin mới và tọa độ vào CSDL:
   - **Bảo toàn trạng thái PENDING & Cập nhật Booking:** Đơn hàng **giữ nguyên trạng thái `PENDING`** (tuyệt đối không có trạng thái `DRAFT` trong CSDL, tuân thủ BR-016 & BR-020). Hệ thống cập nhật trực tiếp dữ liệu vào bảng `Booking`, cập nhật mốc `updated_at = UTC NOW` và trả `updatedAt` mới trong response `200 OK`. Không ghi thêm bản ghi vào `BookingStatusHistory` do không có sự thay đổi trạng thái (DB `booking_history_type` chỉ gồm `SUBMIT, APPROVE, REJECT, CANCEL`).
   - **Thông báo real-time:** Nếu Logistics Manager đang mở xem chi tiết đơn hàng này, hệ thống gửi tín hiệu cập nhật thời gian thực qua WebSocket/SSE để LM thấy ngay nội dung mới (BR-020).
8. Hệ thống hiển thị thông báo thành công và cập nhật `updatedAt` mới cho lần chỉnh sửa kế tiếp.
9. Hệ thống điều hướng khách hàng về lại màn hình Chi tiết yêu cầu (UC-14).

### Alternative Flow

#### ALT-01: Hủy bỏ thao tác chỉnh sửa (Cancel Editing)

1. Tại bước 4 của Luồng chính, khách hàng thay đổi ý định và nhấp nút "Cancel".
2. Hệ thống bỏ qua các thay đổi chưa lưu và giữ nguyên dữ liệu ban đầu.
3. Hệ thống đưa khách hàng quay lại màn hình Chi tiết yêu cầu.

### Exception Flow

#### EXC-01: Yêu cầu đã chuyển sang trạng thái Đã duyệt (`APPROVED`) hoặc bị ghi đè đồng thời

1. Khách hàng mở biểu mẫu chỉnh sửa khi trạng thái đang là `PENDING`. Trong lúc khách hàng nhập liệu, Logistics Manager thực hiện phê duyệt/từ chối đơn (`PENDING` $\rightarrow$ `APPROVED`/`REJECTED`) hoặc thiết bị khác vừa lưu bản cập nhật mới hơn.
2. Khách hàng nhấp nút **"Save Changes"**.
3. Hệ thống phát hiện trạng thái không còn `PENDING` (`409 INVALID_BOOKING_STATUS`) hoặc `lastUpdatedAt` không khớp (`409 BOOKING_MODIFIED`).
4. Hệ thống chặn thao tác lưu và thông báo lỗi tương ứng. Nếu đơn đã `APPROVED`, khách hàng không thể tự chỉnh sửa và phải liên hệ CS/LM để xử lý đàm phán (UC-12 ALT-02).
5. Hệ thống làm mới trang để hiển thị trạng thái/dữ liệu mới nhất.

#### EXC-02: Ngày khởi hành mới hoặc ngày đến không hợp lệ

1. Tại bước 4 của Luồng chính, `requestedDepartureDate` mới không đáp ứng đủ 21 ngày (nội địa EU/UK) hoặc 60 ngày (quốc tế) theo tuyến sau chỉnh sửa, hoặc `requestedArrivalDate < requestedDepartureDate`.
2. Tại bước 6, hệ thống trả `400 DEPARTURE_DATE_OUT_OF_RANGE` hoặc `400 ARRIVAL_DATE_INVALID`.
3. Khách hàng chọn lại ngày hợp lệ và tiếp tục.

## Acceptance Criteria

### AC-001: Cập nhật thông tin yêu cầu thành công khi trạng thái `PENDING` & Bảo toàn `PENDING`

- **Given**: Khách hàng đang ở biểu mẫu chỉnh sửa yêu cầu `REQ-20260915-0002` (`PENDING`) với `lastUpdatedAt` hiện hành.
- **When**: Khách hàng đổi Destination Address thành `"Chantilly Racecourse, FR"` kèm tọa độ Geoapify mới (`49.1931`, `2.4853`), đổi `requestedDepartureDate` (`YYYY-MM-DD`) hợp lệ và nhấn **"Save Changes"**.
- **Then**: Hệ thống lưu dữ liệu và tọa độ `decimal(10,4)` mới vào bảng `Booking`, cập nhật `updated_at`, **giữ nguyên trạng thái `PENDING`**, không tạo dòng `BookingStatusHistory` mới và trả `updatedAt` mới.

### AC-002: Chặn cập nhật khi yêu cầu đã được phê duyệt hoặc từ chối

- **Given**: Yêu cầu `REQ-20260915-0002` đã được đổi trạng thái sang `APPROVED` hoặc `REJECTED`.
- **When**: Khách hàng cố gắng gửi `PATCH /api/v1/bookings/{bookingId}`.
- **Then**: Hệ thống từ chối lưu với mã lỗi `409 INVALID_BOOKING_STATUS` và cập nhật lại giao diện chỉ đọc.

## References

### TDDs

- TDD-002: Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (European Scope & English Only)
- BR-017 & BR-030: Quy định Thời gian Khởi hành Mong muốn Tối thiểu (Lead Time 21/60 ngày)
- BR-018: Quy định Địa điểm Khởi hành, Điểm đến & Tọa độ Bản đồ (Geoapify Map Coordinates)
- BR-020: Quy định Chỉnh sửa Yêu cầu Vận chuyển Chờ duyệt & Xử lý sau Phê duyệt (Bảo toàn PENDING)

### Dependencies

- Cơ sở dữ liệu Yêu cầu Vận chuyển (Transport Booking Entity)

## Non-Functional

- Security: Kiểm tra nghiêm ngặt quyền truy cập phía server (chỉ chính khách hàng tạo đơn mới được phép cập nhật).
- Compatibility: Hoạt động mượt mà trên Responsive Web App.

## Out of Scope

- Thay đổi mã yêu cầu (`Booking Code`) hoặc thông tin người tạo (`created_by`).
- Cập nhật thông tin của các đơn hàng đã được khởi hành hoặc hoàn tất.
