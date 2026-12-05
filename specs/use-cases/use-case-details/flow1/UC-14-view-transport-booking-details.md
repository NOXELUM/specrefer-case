---
id: UC-14
links:
  depends_on:
    - ref: BR-003
      why: "Quyền thao tác theo vai trò người dùng"
    - ref: BR-004
      why: "Giao diện hoạt động trên Web responsive"
    - ref: BR-005
      why: "Phạm vi EU/UK và giao diện tiếng Anh"
    - ref: BR-024
      why: "Cách ly dữ liệu Booking theo Customer"
    - ref: ENT-Booking
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: ENT-BookingHorse
      why: "Liên kết ngựa với yêu cầu vận chuyển"
    - ref: ENT-Horse
      why: "Định danh và quyền sở hữu ngựa"
    - ref: API-F1-YEU-CAU-VAN-CHUYEN
      why: "B8 xem chi tiết Booking"
---
# UC-14: Xem chi tiết yêu cầu vận chuyển (View Transport Booking Details)

## Metadata

- **Story**: Là Khách hàng (David Michael) hoặc Quản lý Điều hành Logistics (Trần Anh Tuấn), tôi muốn truy xuất xem toàn bộ thông tin chi tiết của một yêu cầu vận chuyển cụ thể bao gồm lịch trình, danh sách ngựa, yêu cầu đặc biệt và trạng thái phê duyệt để nắm rõ bức tranh toàn cảnh của đơn hàng.
- **Context**: UC-14 thuộc Flow 1 (Quản lý Tài khoản và Yêu cầu Vận chuyển). Khách hàng (`CUSTOMER` - chỉ đơn của mình) sử dụng giao diện này để theo dõi tiến độ và kiểm tra dữ liệu đơn hàng; Logistics Manager (`LOGISTICS_MANAGER` - toàn bộ đơn) xem chi tiết để Phê duyệt (UC-15), Từ chối (UC-16), thực hiện Hủy đàm phán (UC-12 ALT-02), tạo `TransportPlan` (UC-44) hoặc liên kết sang Hóa đơn/Hồ sơ/Hành trình (`GET /api/v1/bookings/{bookingId}`). *(Chuyên viên thủ tục `TS` và Điều phối viên `RC` xem chi tiết booking được giao qua Flow 3 UC-42 / API `AB2`)*. Truy cập chéo đơn của khách hàng khác trả về `404 BOOKING_NOT_FOUND` (BR-024). Giao diện responsive (BR-004) bằng Tiếng Anh (BR-005).
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Người dùng đã đăng nhập thành công với vai trò `CUSTOMER` hoặc `LOGISTICS_MANAGER`.
- Yêu cầu vận chuyển hợp lệ tồn tại trên hệ thống và người dùng có quyền truy cập (Customer sở hữu đơn hàng hoặc Manager).

### Trigger

- Người dùng nhấp chọn mã đơn hàng hoặc nút "View Details" trên bảng danh sách yêu cầu (UC-13).

## Flow

### Main Flow

1. Người dùng nhấp chọn mã yêu cầu `REQ-YYYYMMDD-XXXX` hoặc nút "View Details" tại trang danh sách.
2. Hệ thống kiểm tra quyền truy cập chi tiết đơn hàng của người dùng phía server (`GET /api/v1/bookings/{bookingId}`):
   - **Nếu là `CUSTOMER`**: Kiểm tra đơn hàng thuộc về chính khách hàng đó (`created_by == Current Customer ID`). Nếu không khớp, trả về `404 NOT_FOUND` (`BOOKING_NOT_FOUND`) để bảo mật tránh dò ID.
   - **Nếu là `LOGISTICS_MANAGER`**: Cho phép xem toàn bộ.
3. Hệ thống truy vấn CSDL và trả về đầy đủ các khối thông tin của yêu cầu vận chuyển:
   - **Header Summary**: Mã yêu cầu (`bookingCode`: `REQ-YYYYMMDD-XXXX`), Trạng thái đơn hàng hiện tại (`status`: `PENDING`, `APPROVED`, `REJECTED`, `CANCELLED`; `statusName` Tiếng Anh), Thông tin Chuyến vận chuyển (`transport`: `transportId`, `transportCode` `TR-YYYYMMDD-XXXX`, `status` khi đã duyệt), `submittedAt`, `createdAt`, `updatedAt`.
   - **Customer Information**: `customerId`, `fullName`, `email`, `phone`.
   - **Route, Dates & Map**:
     - Pickup Address, Country & Tọa độ (`originAddress`, `originCountry` ISO-2, `originLatitude`, `originLongitude` `decimal(10,4)`).
     - Destination Address, Country & Tọa độ (`destinationAddress`, `destinationCountry` ISO-2, `destinationLatitude`, `destinationLongitude` `decimal(10,4)`).
     - Bản đồ Geoapify trực quan hiển thị ghim điểm đón và điểm đến.
     - Ngày khởi hành mong muốn (`requestedDepartureDate`: `YYYY-MM-DD`) và Ngày đến mong muốn (`requestedArrivalDate`: `YYYY-MM-DD`, nếu có). *(Không có trường `Transport Mode` trên Booking — do Coordinator chọn theo từng chặng ở Flow 3 `UC-43`).*
   - **Racehorses List (`totalHorses`, 1–9 con)**: Bảng chi tiết từng con ngựa (`horseId`, `horseName`, `passportNumber`, `microchipNumber`, `breed`, `sex` `{MALE, FEMALE, GELDING}`, `dateOfBirth` — có thể hiển thị kèm tuổi tham chiếu từ `dateOfBirth`, `weightKg`, `heightCm`, `avatarUrl`, và ghi chú chăm sóc riêng `specialHandlingNotes`).
   - **Special Requirements & Notes**: Yêu cầu đặc biệt chung của chuyến (`specialRequirements`) và ghi chú khách hàng (`customerNote`).
   - **Approval & Decision Log**: Nhân sự xử lý (`assignedEmployee`: LM đã duyệt/từ chối), `approvedAt` / `rejectedAt` / `cancelledAt`, `rejectionReason` / `cancellationReason` (nếu có).
4. Hệ thống hiển thị các nút thao tác & tab điều hướng liên luồng dựa trên vai trò và trạng thái đơn hàng:
   - **Mọi trạng thái**: Nút **"View Status History"** (UC-17).
   - **Khi `Booking.status == PENDING`**:
     - `CUSTOMER`: **"Edit Booking"** (UC-11, bảo toàn trạng thái `PENDING`), **"Manage Racehorses"** (UC-10), **"Cancel Booking"** (UC-12).
     - `LOGISTICS_MANAGER`: **"Approve Booking"** (UC-15), **"Reject Booking"** (UC-16).
   - **Khi `Booking.status == APPROVED`**: Thông tin gốc của Booking ở chế độ chỉ đọc (Read-only), đồng thời hiển thị đầy đủ tác nghiệp & tab liên luồng:
     - `LOGISTICS_MANAGER`: Nút **"Hủy Đơn Đã Duyệt (Đàm phán)"** (UC-12 ALT-02 khi `Transport` chưa `IN_TRANSIT`/`COMPLETED`), **"Create / View Transport Plan"** (UC-44), **"Invoices / Quotation"** (UC-18).
     - `CUSTOMER` & `LOGISTICS_MANAGER`: Tab **"Legal Dossier"** (Flow 2 UC-26 / UC-27 — *lưu ý: hồ sơ pháp lý chỉ khởi tạo sau khi đã có `TransportPlan`, thanh toán cọc `DEPOSIT PAID`, phân công `TS` ở UC-46 và `TS` thực hiện UC-24; riêng Customer chỉ xem/upload sau khi TS thẩm định RoutePlan `RP7` chuyển hồ sơ từ `DRAFT` sang `IN_PREPARATION`*), Tab **"Tracking / Live Progress"** (Flow 4 UC-63 / UC-66), Tab **"Invoices"** (UC-20).
   - **Khi `Booking.status == REJECTED` hoặc `CANCELLED`**: Toàn bộ ở chế độ chỉ đọc kèm lý do từ chối/hủy và lịch sử trạng thái (UC-17).

### Alternative Flow

#### ALT-01: Chuyển hướng sang xem lịch sử trạng thái hoặc các tab liên luồng

1. Tại màn hình chi tiết, người dùng nhấp nút **"View Status History"** (mở UC-17) hoặc chọn các tab **Legal Dossier** (Flow 2), **Tracking** (Flow 4), **Invoices** (UC-20) khi Booking ở trạng thái `APPROVED`.

### Exception Flow

#### EXC-01: Yêu cầu không tồn tại hoặc đã bị xóa

1. Người dùng truy cập vào URL chi tiết yêu cầu với ID không hợp lệ hoặc không tồn tại trong hệ thống.
2. Hệ thống trả về lỗi HTTP `404` (`BOOKING_NOT_FOUND` — *"Booking not found"*) và hiển thị thông báo: *"Transport booking not found."*
3. Người dùng nhấp nút "Back to List" để quay về danh sách.

#### EXC-02: Truy cập trái phép đơn hàng của khách hàng khác (Unauthorized Data Isolation)

1. Khách hàng A nhập thủ công URL hoặc gọi API xem chi tiết đơn hàng thuộc sở hữu của Khách hàng B (`created_by != Customer A ID`).
2. Hệ thống kiểm tra và phát hiện khách hàng không sở hữu đơn hàng này.
3. Để tránh rò rỉ sự tồn tại của mã đơn (BR-024), hệ thống chặn truy cập và trả về lỗi HTTP **`404 NOT_FOUND`** (`BOOKING_NOT_FOUND` — *"Booking not found"*).

## Acceptance Criteria

### AC-001: Hiển thị đầy đủ thông tin chi tiết yêu cầu chuẩn DB cho Customer hợp lệ

- **Given**: Khách hàng David Michael mở xem chi tiết đơn hàng `REQ-20260915-0001` do chính mình khởi tạo.
- **When**: Trang chi tiết tải xong.
- **Then**: Hệ thống hiển thị chính xác điểm đi/đến kèm tọa độ `decimal(10,4)`, `requestedDepartureDate` (`YYYY-MM-DD`), danh sách ngựa với `passportNumber`, `microchipNumber`, `dateOfBirth`, `weightKg`, `heightCm`, `specialHandlingNotes` (không có `Estimated Value` hay `Transport Mode`), `specialRequirements` và trạng thái `PENDING`.

### AC-002: Chặn khách hàng xem đơn hàng của người khác bằng `404 BOOKING_NOT_FOUND` (Data Isolation)

- **Given**: Khách hàng A cố gắng truy cập `GET /api/v1/bookings/{bookingId}` của Khách hàng B.
- **When**: Gửi yêu cầu GET API.
- **Then**: Hệ thống từ chối với mã lỗi **`404 NOT_FOUND`** (`BOOKING_NOT_FOUND` — *"Booking not found"*).

### AC-003: Hiển thị nút phê duyệt/từ chối khi `PENDING` và điều hướng liên luồng khi `APPROVED`

- **Given**: Logistics Manager mở xem đơn hàng `REQ-20260915-0001`.
- **When**: (a) Đơn đang `PENDING`; (b) Đơn đã `APPROVED`.
- **Then**: Ở (a), hiển thị nút **"Approve Booking"** và **"Reject Booking"**; ở (b), hiển thị nút **"Create / View Transport Plan"** (UC-44), **"Hủy Đơn Đã Duyệt (Đàm phán)"** (UC-12 ALT-02) và các tab Legal Dossier / Tracking / Invoices.

## References

### TDDs

- TDD-002: Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (European Scope & English Only)

### Dependencies

- API Truy vấn Chi tiết Đơn hàng (Booking Detail Query Endpoint)

## Non-Functional

- Security: Kiểm tra quyền sở hữu và phân quyền RBAC nghiêm ngặt phía Backend.
- Compatibility: Hiển thị tối ưu trên giao diện Web responsive.

## Out of Scope

- Thực hiện trực tiếp việc lập kế hoạch lộ trình chi tiết (được xử lý ở Flow 3 bởi Coordinator).
