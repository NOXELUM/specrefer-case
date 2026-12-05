---
id: UC-30
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-032
      why: "Kiểm tra hiệu lực và thẩm định chứng từ"
    - ref: BR-079
      why: "Endpoint phân cấp theo hồ sơ và giấy tờ"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: ENT-ComplianceDocument
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: ENT-DocumentReview
      why: "Kết quả thẩm định phiên bản chứng từ"
    - ref: ENT-DocumentRequest
      why: "Yêu cầu sửa hoặc nộp lại chứng từ"
    - ref: ENT-DocumentRequestComment
      why: "Phản hồi về yêu cầu sửa chứng từ"
    - ref: API-F2-THAM-DINH-GIAY-TO
      why: "V2 từ chối và yêu cầu sửa chứng từ"
---
# UC-30: Yêu cầu nộp lại chứng từ (Request Document Revision)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn từ chối tệp `ComplianceDocument` không đạt yêu cầu và tạo một `DocumentRequest` gửi cho Customer kèm nội dung hướng dẫn chi tiết để Customer biết và tải lên bản chứng từ mới.
- **Context**: Khi Transport Specialist kiểm tra bản scan chứng từ và phát hiện các sai sót (tệp bị mờ, chụp thiếu trang, hết hạn, thiếu mộc đỏ...), nhân viên thực hiện từ chối chứng từ này. Hệ thống yêu cầu bắt buộc nhập nội dung hướng dẫn chi tiết (tối thiểu 15 ký tự) để Customer nắm rõ lý do. Mục `DossierRequirement` sẽ chuyển sang trạng thái Bị từ chối và `ComplianceDossier` quay về trạng thái đang chuẩn bị để Customer tải lên chứng từ thay thế.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Transport Specialist đã đăng nhập hệ thống.
- `DossierRequirement` đang có tệp chứng từ `ComplianceDocument` ở trạng thái đã nộp (chờ thẩm định).

### Trigger

- Transport Specialist chọn "Từ chối & Yêu cầu nộp lại" khi kiểm tra chứng từ.

## Flow

### Main Flow: Từ chối chứng từ và gửi yêu cầu nộp lại cho khách hàng

1. Transport Specialist xem bản scan chứng từ `ComplianceDocument` do Customer nộp và phát hiện lỗi (ví dụ: hình chụp bị mờ con mộc, thiếu trang tiêm phòng).
2. Transport Specialist chọn "Từ chối & Yêu cầu nộp lại".
3. Hệ thống hiển thị biểu mẫu tạo `DocumentRequest` nộp lại chứng từ:
   - Phân loại lý do (Ảnh mờ, Hết hạn, Thiếu mộc, Nhập sai thông tin, Khác).
   - Nội dung hướng dẫn nộp lại (bắt buộc nhập cụ thể, tối thiểu 15 ký tự, ví dụ: "Ảnh scan bị mờ con mộc của phòng lab. Vui lòng chụp lại trang 2 rõ nét hơn.").
   - Ngày hạn nộp lại (nếu có).
4. Transport Specialist nhập đầy đủ nội dung hướng dẫn và chọn "Gửi yêu cầu".
5. Hệ thống xác thực nội dung hướng dẫn đạt tối thiểu 15 ký tự.
6. Hệ thống ghi nhận kết quả `DocumentReview` từ chối, khởi tạo `DocumentRequest` nộp lại đính kèm hướng dẫn và gửi thông báo qua Email và ứng dụng Web cho Customer.
7. Hệ thống chuyển trạng thái của `DossierRequirement` thành Bị từ chối.
8. Hệ thống chuyển trạng thái `ComplianceDossier` tổng thể về trạng thái đang chuẩn bị để mở quyền cho Customer tải lên chứng từ mới.
9. Hệ thống hiển thị thông báo thành công: "Đã từ chối chứng từ và gửi yêu cầu nộp lại cho khách hàng."

### Alternative Flow

#### ALT-01: Khách hàng phản hồi thắc mắc về yêu cầu nộp lại

1. Customer xem `DocumentRequest` nộp lại trên hồ sơ nhưng có thắc mắc chưa rõ.
2. Customer gửi lời nhắn trao đổi trên mục giấy tờ đó.
3. Transport Specialist nhận thông báo và hỗ trợ giải đáp cho Customer.

### Exception Flow

#### EXC-01: Nội dung hướng dẫn quá ngắn hoặc để trống

1. Transport Specialist để trống nội dung hoặc nhập ít hơn 15 ký tự khi tạo yêu cầu nộp lại.
2. Hệ thống chặn gửi và báo lỗi: "Vui lòng nhập nội dung hướng dẫn chi tiết (tối thiểu 15 ký tự) để khách hàng hiểu rõ cần chụp/nộp lại những gì."

#### EXC-02: Hồ sơ đã nộp cho cơ quan chức năng

1. Transport Specialist cố gắng tạo yêu cầu nộp lại khi `ComplianceDossier` đã ở trạng thái đã nộp cho cơ quan chức năng.
2. Hệ thống từ chối thao tác: "Không thể yêu cầu nộp lại chứng từ sau khi hồ sơ đã được gửi cho cơ quan chức năng."

## Acceptance Criteria

#### AC-001: Từ chối chứng từ và gửi yêu cầu nộp lại thành công

- **Given**: Transport Specialist đang xem chứng từ bị mờ.
- **When**: Nhập nội dung hướng dẫn 20 ký tự và bấm Gửi yêu cầu.
- **Then**: Hệ thống ghi nhận `DocumentReview` từ chối, tạo `DocumentRequest` nộp lại, đổi `DossierRequirement` thành Bị từ chối, đưa `ComplianceDossier` về trạng thái đang chuẩn bị và gửi thông báo cho Customer.

#### AC-002: Bắt buộc nội dung hướng dẫn chi tiết

- **Given**: Biểu mẫu từ chối chứng từ.
- **When**: Transport Specialist nhập dưới 15 ký tự và bấm Gửi.
- **Then**: Hệ thống chặn gửi và yêu cầu bổ sung nội dung hướng dẫn chi tiết.

#### AC-003: Hiển thị nổi bật yêu cầu nộp lại phía Khách hàng

- **Given**: Customer xem trang `ComplianceDossier`.
- **When**: Xem `DossierRequirement` vừa bị từ chối.
- **Then**: Hệ thống hiển thị khung cảnh báo màu đỏ chứa chính xác nội dung hướng dẫn `DocumentRequest` và nút "Nộp chứng từ mới".

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Thời gian xử lý từ chối và gửi thông báo dưới 2 giây.
- Usability: Giao diện nổi bật thông tin hướng dẫn giúp Customer xử lý nhanh chóng.

## Out of Scope

- Tự động gọi điện thoại báo thoại cho khách hàng.


