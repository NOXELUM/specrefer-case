---
id: UC-34
links:
  required_by:
    - ref: UC-35
      why: "Thẩm định minh chứng đã nộp ở trạm BCP"
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-004
      why: "Thao tác trên giao diện Web responsive"
    - ref: ENT-Transport
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-QuarantineProof
      why: "Minh chứng và kết quả kiểm dịch BCP"
    - ref: API-F2-KIEM-DICH-BCP
      why: "Q1 nộp minh chứng kiểm dịch"
---
# UC-34: Nộp nhanh bằng chứng kiểm dịch tại trạm (Submit BCP Quarantine Inspection Proof)

## Metadata

- **Story**: Là Escort hoặc Driver, tôi muốn chụp ảnh và tải lên nhanh Tờ khai kiểm dịch cửa khẩu (BCP Clearance Sheet) ngay tại trạm kiểm dịch BCP để trung tâm kịp thời tiếp nhận bằng chứng mà không làm gián đoạn hành trình xe.
- **Context**: Khi xe chở ngựa đến Trạm Kiểm soát Biên giới (BCP), Bác sĩ thú y cửa khẩu kiểm tra và cấp tờ khai thông quan y tế. Escort hoặc Driver nhận tờ khai, chụp ảnh và gửi nhanh về hệ thống qua giao diện di động vào entity `QuarantineProof`. Người nộp chỉ có nhiệm vụ gửi tệp ảnh, thông báo trạm kiểm dịch và đánh dấu nếu xe/ngựa đang bị giữ lại kiểm tra thêm; người nộp không tự đưa ra kết luận kiểm dịch chính thức. Kết quả chính thức do Transport Specialist thẩm định ở UC-35. Việc báo cáo chi tiết sự cố y tế (ngựa nào bị bệnh gì) sẽ được xử lý riêng ở Quy trình xử lý sự cố (UC-68, UC-69, UC-70).
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Mobile/Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Xe chở ngựa đã đến trạm kiểm soát BCP (`Transport` đang `IN_TRANSIT`).
- `ComplianceDossier` (`MAIN`) của chuyến đi đã được phê duyệt hoàn tất (`APPROVED`).
- Escort hoặc Driver được phân công đúng chuyến đi và đã đăng nhập hệ thống trên trình duyệt Web di động (Responsive Web App, BR-004).

### Trigger

- Escort hoặc Driver chọn "Nộp nhanh bằng chứng kiểm dịch BCP" trên giao diện di động.

## Flow

### Main Flow: Nộp nhanh bằng chứng kiểm dịch tại trạm BCP

1. Escort hoặc Driver mở giao diện chuyến đi trên điện thoại di động, chọn điểm dừng trạm BCP.
2. Chọn "Nộp nhanh bằng chứng BCP".
3. Hệ thống hiển thị biểu mẫu nộp nhanh tối giản:
   - Tên trạm BCP (tự động gợi ý theo định vị hoặc tuyến đường).
   - Đánh dấu "Trạm BCP đang giữ xe/ngựa để kiểm tra thêm" (nếu có) kèm ô nhập ghi chú nhanh giải thích lý do.
   - Nút chụp/tải tệp ảnh Tờ khai kiểm dịch BCP (tối đa 10MB mỗi tệp).
   - Ghi chú nhanh cho chuyến đi (tùy chọn).
4. Người nộp chụp ảnh tờ khai BCP và chọn "Gửi bằng chứng".
5. Hệ thống xác thực tệp ảnh hợp lệ (không vượt quá 10MB/tệp) và tài khoản nộp thuộc đúng chuyến đi được phân công.
6. Hệ thống lưu bản ghi entity `QuarantineProof` ở trạng thái chờ xác minh — hoặc trạng thái bị giữ kiểm tra nếu có đánh dấu giữ xe.
7. Trạng thái tổng thể của `ComplianceDossier` chuyến đi không bị thay đổi.
8. Hệ thống phát cảnh báo (Email + Web Notification) cho Transport Specialist trên ứng dụng Web để tiến hành thẩm định chính thức.
9. Màn hình di động hiển thị thông báo: "Đã gửi bằng chứng kiểm dịch thành công. Đang chờ nhân viên chuyên trách thẩm định."

### Alternative Flow

#### ALT-01: Ghi nhận trạm BCP tạm giữ xe/ngựa để kiểm tra thêm

1. Bác sĩ thú y tại BCP yêu cầu giữ lại xe hoặc ngựa để kiểm tra theo dõi thêm.
2. Escort hoặc Driver đánh dấu xe/ngựa bị giữ lại, nhập ghi chú nhanh lý do bị giữ và chụp ảnh giấy báo tạm giữ của trạm BCP.
3. Hệ thống lưu bản ghi `QuarantineProof` ở trạng thái bị giữ kiểm tra và gửi thông báo khẩn cho Transport Specialist và bộ phận Điều xe để chuẩn bị phương án điều chỉnh lịch trình.

### Exception Flow

#### EXC-01: Tải ảnh thất bại hoặc ảnh mờ không rõ

1. Tệp ảnh chụp bị mất kết nối mạng hoặc quá mờ.
2. Hệ thống báo lỗi: "Tải ảnh thất bại hoặc ảnh quá mờ. Vui lòng chụp lại hình ảnh tờ khai."
3. Người dùng chụp lại và chọn nộp lại.

#### EXC-02: Nhân viên không thuộc chuyến đi

1. Driver hoặc Escort không được phân công chuyến đi này thực hiện nộp.
2. Hệ thống từ chối và thông báo người dùng không được phân công chuyến xe này.

## Acceptance Criteria

#### AC-001: Nộp bằng chứng kiểm dịch thành công trên thiết bị di động

- **Given**: Xe đang dừng tại BCP Calais và nhân viên nhận được Tờ khai kiểm dịch.
- **When**: Nhân viên chụp ảnh tờ khai và chọn Gửi bằng chứng.
- **Then**: Hệ thống tạo bản ghi `QuarantineProof` ở trạng thái chờ xác minh, không làm thay đổi trạng thái `ComplianceDossier` và gửi thông báo cho Transport Specialist trong vòng 2 giây.

#### AC-002: Tự động nén dung lượng ảnh di động

- **Given**: Nhân viên chụp ảnh trực tiếp từ điện thoại.
- **When**: Tải ảnh lên hệ thống.
- **Then**: Ứng dụng tự động nén dung lượng ảnh (không vượt quá 10MB/tệp) đảm bảo gửi nhanh qua mạng di động biên giới.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)
- TDD-005: Giao diện Web Responsive tối ưu thao tác di động cho Driver & Escort

### Rules

- BR-004: Quy định nền tảng Web đáp ứng (Responsive Web App Only)
- BR-019: Quy định định danh và mã microchip ngựa
- BR-034: Quy định thông quan tại trạm biên giới

## Non-Functional

- Performance: Thời gian tải ảnh và lưu bản ghi dưới 3 giây trên kết nối di động.
- Usability: Giao diện di động tối giản, hoàn thành thao tác dưới 30 giây.

## Out of Scope

- Thẩm định pháp lý chi tiết và chốt kết quả kiểm dịch chính thức (thuộc UC-35).
- Báo cáo chi tiết sự cố y tế hoặc chi tiết bệnh lý từng con ngựa (thuộc Quy trình xử lý sự cố ở UC-68, UC-69, UC-70).


