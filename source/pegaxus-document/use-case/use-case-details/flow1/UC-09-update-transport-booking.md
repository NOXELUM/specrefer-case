# UC-09: Cập nhật thông tin yêu cầu (Update Transport Booking Information)

## Metadata

- **Story**: Là Khách hàng (David Michael - Chủ sở hữu hoặc đại diện CLB Đua ngựa), tôi muốn thay đổi các thông tin tổng quan của yêu cầu vận chuyển (Điểm đi, Điểm đến, Thời gian khởi hành mong muốn, Loại hình vận chuyển, Ghi chú) khi yêu cầu đang ở trạng thái Chờ duyệt để đảm bảo thông tin luôn chính xác trước khi Logistics Manager phê duyệt.
- **Context**: UC-09 thuộc Flow 1 (Quản lý Tài khoản và Yêu cầu Vận chuyển). Khách hàng có thể cần điều chỉnh địa điểm hoặc thời gian di chuyển do thay đổi lịch thi đấu hoặc lịch kiểm dịch. Điều kiện tiên quyết là yêu cầu vận chuyển phải ở trạng thái "Chờ duyệt" (`PENDING`). Khi cập nhật, hệ thống ghi nhận mốc thời gian cập nhật (`updated_at`) và thông tin phiên bản dữ liệu mới nhất. Hệ thống chạy trên nền tảng Web responsive (BR-004) với giao diện Tiếng Anh (BR-005).
- **Sprint**: 1
- **Priority**: Must
- **Status**: Todo
- **Creator**: HoangNT20
- **Assignee**:
  - Backend: Nguyễn Tiến Hoàng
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
3. Hệ thống hiển thị biểu mẫu chỉnh sửa thông tin yêu cầu vận chuyển chứa dữ liệu hiện tại:
   - Pickup Address & Map Picker (Địa chỉ & tọa độ điểm đón `origin_latitude`, `origin_longitude`)
   - Destination Address & Map Picker (Địa chỉ & tọa độ điểm đến `destination_latitude`, `destination_longitude`)
   - Expected Departure Date & Time (Thời gian khởi hành mong muốn)
   - Transport Type (Loại hình vận chuyển)
   - General Notes (Ghi chú chung)
4. Khách hàng thực hiện chỉnh sửa các thông tin cần thay đổi (ví dụ: ghim lại tọa độ mới trên bản đồ Geoapify hoặc điều chỉnh ngày khởi hành).
5. Khách hàng nhấp chọn "Save Changes".
6. Hệ thống thực hiện kiểm tra tính hợp lệ dữ liệu đầu vào:
   - Trạng thái yêu cầu vẫn đang là `PENDING` tại thời điểm lưu.
   - Địa chỉ điểm đi và điểm đến không được để trống, tọa độ hợp lệ và phải thuộc Châu Âu (BR-005, BR-018).
   - Thời gian khởi hành mới phải tuân thủ quy định tối thiểu 21 ngày với nội địa và 60 ngày với vận chuyển quốc tế (BR-017, BR-030).
7. Hệ thống cập nhật các trường thông tin mới và 4 trường tọa độ vào CSDL:
   - **Bảo toàn trạng thái PENDING & Cập nhật Booking:** Đơn hàng **giữ nguyên trạng thái `PENDING`** (tuyệt đối không có trạng thái `DRAFT` trong CSDL, tuân thủ BR-016 & BR-020). Hệ thống cập nhật trực tiếp dữ liệu và tọa độ mới vào bảng `Booking`, đồng thời cập nhật mốc `updated_at = UTC NOW`. Không ghi thêm bản ghi vào `BookingStatusHistory` do không có sự thay đổi trạng thái (tuân thủ DB V9 `booking_history_type` chỉ gồm `SUBMIT, APPROVE, REJECT, CANCEL`).
   - **Thông báo real-time:** Nếu Logistics Manager đang mở xem chi tiết đơn hàng này, hệ thống gửi tín hiệu cập nhật thời gian thực qua WebSocket/SSE để LM thấy ngay nội dung mới (BR-020).
8. Hệ thống hiển thị thông báo thành công: "Transport booking REQ-YYYYMMDD-XXXX has been updated successfully."
9. Hệ thống điều hướng khách hàng về lại màn hình Chi tiết yêu cầu với thông tin mới vừa cập nhật.

### Alternative Flow

#### ALT-01: Hủy bỏ thao tác chỉnh sửa (Cancel Editing)

1. Tại bước 4 của Luồng chính, khách hàng thay đổi ý định và nhấp nút "Cancel".
2. Hệ thống bỏ qua các thay đổi chưa lưu và giữ nguyên dữ liệu ban đầu.
3. Hệ thống đưa khách hàng quay lại màn hình Chi tiết yêu cầu.

### Exception Flow

#### EXC-01: Yêu cầu đã chuyển sang trạng thái Đã duyệt (APPROVED) trong lúc khách hàng đang chỉnh sửa

1. Khách hàng mở biểu mẫu chỉnh sửa khi trạng thái đang là `PENDING`. Trong lúc khách hàng nhập liệu, Logistics Manager thực hiện phê duyệt yêu cầu trên hệ thống (`PENDING` $\rightarrow$ `APPROVED`).
2. Khách hàng nhấp nút "Save Changes".
3. Hệ thống kiểm tra phía server và phát hiện trạng thái yêu cầu đã chuyển thành `APPROVED`.
4. Hệ thống chặn thao tác lưu, giữ nguyên dữ liệu đã phê duyệt và hiển thị thông báo lỗi: "This transport booking has just been Approved by Logistics Manager and can no longer be updated directly. Please contact Customer Support."
5. Hệ thống làm mới trang và hiển thị giao diện Chi tiết yêu cầu ở chế độ chỉ đọc.

#### EXC-02: Thời gian khởi hành mới không đáp ứng quy định Lead Time (21/60 ngày)

1. Tại bước 4 của Luồng chính, khách hàng thay đổi thời gian khởi hành mới không đáp ứng đủ 21 ngày (nội địa) hoặc 60 ngày (quốc tế).
2. Tại bước 6, hệ thống kiểm tra và phát hiện khoảng thời gian không đủ điều kiện.
3. Hệ thống hiển thị thông báo lỗi: "New departure date must be at least 21 days in advance for domestic or 60 days for international transport."
4. Khách hàng chọn lại thời gian phù hợp và tiếp tục.

## Acceptance Criteria

### AC-001: Cập nhật thông tin yêu cầu thành công khi trạng thái PENDING & Giữ nguyên PENDING

- **Given**: Khách hàng đang ở biểu mẫu chỉnh sửa yêu cầu `REQ-20260915-0002` ở trạng thái `PENDING`.
- **When**: Khách hàng đổi Destination Address thành "Chantilly Racecourse, France" kèm tọa độ Geoapify mới (`49.1931`, `2.4853`), chọn thời gian khởi hành mới hợp lệ và nhấn "Save Changes".
- **Then**: Hệ thống lưu dữ liệu và tọa độ mới vào bảng `Booking`, cập nhật `updated_at`, giữ nguyên trạng thái `PENDING`, hiển thị thông báo "Transport booking has been updated successfully" và hiển thị thông tin mới.

### AC-002: Chặn cập nhật khi yêu cầu đã được phê duyệt hoặc từ chối

- **Given**: Yêu cầu `REQ-20260915-0002` đã được đổi trạng thái sang `APPROVED` hoặc `REJECTED`.
- **When**: Khách hàng cố gắng gửi yêu cầu lưu thay đổi.
- **Then**: Hệ thống từ chối lưu, hiển thị lỗi "This transport booking has just been Approved by Logistics Manager and can no longer be updated directly. Please contact Customer Support." và cập nhật lại giao diện chỉ đọc.

## References

### TDDs

- TDD-002: Quản lý Yêu cầu Vận chuyển & Quy trình Phê duyệt (Transport Booking Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-004: Quy định Nền tảng Truy cập (Responsive Web App Only)
- BR-005: Quy định Giới hạn Địa lý & Ngôn ngữ Hệ thống (European Scope & English Only)
- BR-017 & BR-030: Quy định Thời gian Khởi hành Mong muốn Tối thiểu (Lead Time 21/60 ngày)
- BR-018: Quy định Địa điểm Khởi hành, Điểm đến & Tọa độ Bản đồ (Geoapify Map Coordinates)
- BR-020: Quy định Chỉnh sửa Yêu cầu Vận chuyển Chờ duyệt & Thương lượng sau Phê duyệt (Bảo toàn PENDING & UPDATE Action)

### Dependencies

- Cơ sở dữ liệu Yêu cầu Vận chuyển (Transport Booking Entity)

## Non-Functional

- Security: Kiểm tra nghiêm ngặt quyền truy cập phía server (chỉ chính khách hàng tạo đơn mới được phép cập nhật).
- Compatibility: Hoạt động mượt mà trên Responsive Web App.

## Out of Scope

- Thay đổi mã yêu cầu (`Booking Code`) hoặc thông tin người tạo (`created_by`).
- Cập nhật thông tin của các đơn hàng đã được khởi hành hoặc hoàn tất.
