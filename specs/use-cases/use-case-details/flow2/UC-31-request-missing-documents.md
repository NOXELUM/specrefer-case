---
id: UC-31
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-079
      why: "Endpoint phân cấp theo hồ sơ và giấy tờ"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: ENT-MissingDocumentReminder
      why: "Lịch sử nhắc nộp giấy tờ còn thiếu"
    - ref: API-F2-NHAC-NOP-BO-SUNG
      why: "V5 nhắc nộp giấy tờ còn thiếu"
---
# UC-31: Nhắc nộp bổ sung giấy tờ còn thiếu (Request Missing Documents)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn kiểm tra các `DossierRequirement` còn thiếu trong `ComplianceDossier` và gửi thông báo nhắc nhở nộp bổ sung kèm hạn chót cho Customer để đảm bảo hoàn thành hồ sơ đúng tiến độ.
- **Context**: Khi ngày khởi hành của chuyến đi đang đến gần, nếu trong `ComplianceDossier` vẫn còn các `DossierRequirement` chưa được nộp, Transport Specialist có thể chủ động chọn các mục này để gửi thông báo hối thúc (Email và thông báo Web) kèm theo hạn chót. Trạng thái các mục giấy tờ được nhắc sẽ chuyển sang trạng thái đã yêu cầu nộp. Hệ thống cũng tự động quét nhắc nhở định kỳ theo lịch trình quy định.
- **Sprint**: 2
- **Priority**: Should
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

  - **Quy chuẩn Nhắc nhở Nộp Giấy tờ Còn thiếu (Missing Document Reminders - BR-079)**:
    - TS gửi thông báo và email nhắc nhở Khách hàng qua endpoint `POST /api/v1/compliance-dossiers/{dossierId}/missing-document-reminders`.
    - Lấy danh sách các yêu cầu còn thiếu để hiển thị trên màn hình hồ sơ: `GET /api/v1/compliance-dossiers/{dossierId}/requirements?status=PENDING` (API D8, hoặc lọc `REQUESTED`).
    - Hệ thống lưu vết lịch sử nhắc nhở vào bảng `MissingDocumentReminder` phục vụ kiểm toán (`due_date` bắt buộc ở mức CSDL: nếu TS không nhập tay thì mặc định lấy theo ngày khởi hành dự kiến hoặc hạn hợp lệ của yêu cầu).

### Preconditions

- `ComplianceDossier` của chuyến đi đang có ít nhất 1 `DossierRequirement` chưa được nộp.
- `ComplianceDossier` đang ở trạng thái đang chuẩn bị.
- Transport Specialist đang xem giao diện quản lý hồ sơ.

### Trigger

- Transport Specialist chọn "Nhắc nộp giấy tờ còn thiếu".

## Flow

### Main Flow: Gửi thông báo hối thúc nộp giấy tờ còn thiếu

1. Transport Specialist xem danh sách các `DossierRequirement` trong `ComplianceDossier` và phát hiện còn các mục chưa nộp.
2. Transport Specialist chọn "Nhắc nộp giấy tờ còn thiếu".
3. Hệ thống hiển thị danh sách các mục giấy tờ chưa nộp để Transport Specialist lựa chọn:
   - Tích chọn các `DossierRequirement` cần gửi nhắc nhở.
   - Thiết lập Ngày hạn nộp bổ sung.
   - Nhập ghi chú nhắc nhở thêm cho Customer (ví dụ: "Vui lòng nộp trước ngày khởi hành 2 tuần để kịp làm thủ tục.").
4. Transport Specialist chọn "Gửi thông báo nhắc nhở".
5. Hệ thống cập nhật ngày hạn nộp cho các `DossierRequirement` được chọn, đồng thời chuyển trạng thái của các mục giấy tờ đó sang trạng thái đã yêu cầu nộp.
6. Hệ thống tự động gửi Email và thông báo ứng dụng Web cho Customer đính kèm danh sách giấy tờ cần nộp gấp và hạn chót.
7. Hệ thống hiển thị thông báo thành công: "Đã gửi thông báo nhắc nộp bổ sung giấy tờ thành công cho khách hàng."

### Alternative Flow

#### ALT-01: Tự động gửi nhắc nhở định kỳ theo lịch hệ thống

1. Tác vụ ngầm của hệ thống định kỳ quét các `ComplianceDossier` có ngày khởi hành sắp đến (còn 21 ngày với tuyến nội địa hoặc 60 ngày với tuyến quốc tế).
2. Nếu phát hiện hồ sơ còn mục giấy tờ chưa nộp, hệ thống tự động sinh thông báo Email hối thúc Customer nộp bổ sung mà không cần nhân viên bấm thủ công.

### Exception Flow

#### EXC-01: Không có mục giấy tờ nào ở trạng thái chưa nộp

1. Transport Specialist chọn gửi nhắc nhở nhưng tất cả các mục giấy tờ trong hồ sơ đều đã được nộp hoặc đã được duyệt.
2. Hệ thống hiển thị thông báo: "Tất cả các mục giấy tờ đã được tải lên hoặc đã được duyệt. Không có giấy tờ nào cần nhắc nộp."

#### EXC-02: Hồ sơ đã bị đóng hoặc đã hoàn tất

1. Transport Specialist cố gắng gửi nhắc nhở khi `ComplianceDossier` không còn ở trạng thái đang chuẩn bị.
2. Hệ thống từ chối thao tác: "Không thể gửi nhắc nhở khi hồ sơ đã hoàn tất hoặc đã đóng."

## Acceptance Criteria

#### AC-001: Gửi thông báo nhắc nộp bổ sung giấy tờ thành công

- **Given**: `ComplianceDossier` có 2 mục giấy tờ chưa nộp.
- **When**: Transport Specialist chọn 2 mục này, nhập ngày hạn nộp và bấm Gửi.
- **Then**: Trạng thái 2 `DossierRequirement` chuyển sang đã yêu cầu nộp, đồng thời Customer nhận được thông báo qua Email và ứng dụng Web.

#### AC-002: Tự động chạy lịch quét nhắc nhở hệ thống

- **Given**: Chuyến đi còn 45 ngày khởi hành nhưng chứng từ EHC vẫn chưa được nộp.
- **When**: Lịch quét tự động của hệ thống thực thi.
- **Then**: Hệ thống tự động gửi Email hối thúc Customer hoàn thiện chứng từ.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-017: Quy định thời gian chuẩn bị tối thiểu trước khởi hành
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Thời gian xử lý tạo và gửi thông báo nhắc nhở dưới 3 giây.
- Reliability: Đảm bảo dịch vụ gửi thông báo hoạt động ổn định và tin cậy.

## Out of Scope

- Gửi tin nhắn tự động qua các ứng dụng tin nhắn bên thứ ba (Zalo, WhatsApp).


