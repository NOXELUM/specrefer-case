---
id: UC-32
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-032
      why: "Kiểm tra hiệu lực và thẩm định chứng từ"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-AuthoritySubmission
      why: "Lần nộp và kết quả cơ quan chức năng"
    - ref: ENT-AuthoritySubmissionEvidenceFile
      why: "Tệp chứng minh việc nộp hồ sơ"
    - ref: API-F2-NOP-CAP-NHAT-KET-QUA-CO-QUAN-CHUC-NANG
      why: "S1/S2 ghi nhận nộp cho cơ quan"
---
# UC-32: Ghi nhận nộp hồ sơ tới cơ quan chức năng (Record Dossier Submission to Authorities)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn ghi nhận việc nộp `ComplianceDossier` tới các cơ quan kiểm dịch, hải quan có thẩm quyền (như TRACES-NT, APHA IPAFFS, Cổng hải quan CDS) để theo dõi tiến độ xét duyệt trực tuyến của chính phủ.
- **Context**: Sau khi tất cả các mục giấy tờ bắt buộc trong `ComplianceDossier` đã được Transport Specialist thẩm định Đạt (tiến độ hoàn thành đạt 100%) và hồ sơ chuyển sang trạng thái sẵn sàng nộp, Transport Specialist thực hiện nộp bộ hồ sơ lên cổng dịch vụ công trực tuyến của cơ quan chức năng. Sau khi nộp, Transport Specialist ghi nhận Mã tham chiếu nộp (như mã CHED-A, mã MRN) và tệp biên nhận nộp vào entity `AuthoritySubmission`.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- `ComplianceDossier` của chuyến đi đang ở trạng thái sẵn sàng nộp đối với lần nộp đầu tiên (hoặc trạng thái đã nộp / chờ duyệt đối với lần nộp bổ sung cho cơ quan khác).
- Transport Specialist đã thực hiện thao tác nộp hồ sơ trên cổng thông tin của cơ quan nhà nước bên ngoài.

### Trigger

- Transport Specialist chọn "Ghi nhận nộp hồ sơ cho cơ quan chức năng".

## Flow

### Main Flow: Ghi nhận nộp ComplianceDossier cho cơ quan nhà nước

1. Transport Specialist xem màn hình `ComplianceDossier` của chuyến vận chuyển.
2. Transport Specialist chọn "Ghi nhận nộp cơ quan chức năng".
3. Hệ thống hiển thị biểu mẫu khai báo thông tin nộp hồ sơ:
   - Tên cơ quan tiếp nhận (ví dụ: TRACES-NT của Châu Âu, APHA IPAFFS của Anh, Cổng hải quan CDS).
   - Mã tham chiếu nộp hồ sơ (ví dụ: Mã CHED-A, Mã hiệu tờ khai hải quan MRN).
   - Ngày giờ nộp hồ sơ thực tế.
   - Chọn khẳng định đây là cơ quan bắt buộc để hồ sơ được duyệt (mặc định là Đúng).
   - Tệp tin biên nhận nộp (Scan/PDF biên nhận xác nhận đã nộp trên portal chính phủ, lưu vào `AuthoritySubmissionEvidenceFile`).
   - Ghi chú thẩm định.
4. Transport Specialist nhập đầy đủ thông tin và đính kèm tệp biên nhận.
5. Transport Specialist chọn "Xác nhận nộp hồ sơ".
6. Hệ thống xác thực dữ liệu:
   - Hồ sơ phải đang ở trạng thái sẵn sàng nộp (với lần nộp đầu).
   - Mã tham chiếu không được trùng lặp với hồ sơ chuyến đi khác trên hệ thống.
7. Hệ thống cập nhật trạng thái `ComplianceDossier` thành trạng thái đã nộp (`SUBMITTED`), tạo bản ghi `AuthoritySubmission`, lưu lịch sử lần nộp và gửi thông báo (Email + Web Notification) cho Logistics Manager và Customer.
8. Hệ thống hiển thị thông báo thành công: "Đã ghi nhận thông tin nộp hồ sơ tới cơ quan chức năng thành công."

### Alternative Flow

#### ALT-01: Ghi nhận nộp bổ sung cho cơ quan nhà nước thứ hai

1. Chuyến đi xuyên biên giới yêu cầu phải nộp hồ sơ cho cả cơ quan quản lý tại Anh và cơ quan quản lý tại Châu Âu.
2. Sau khi đã ghi nhận lần nộp thứ nhất, Transport Specialist chọn "Thêm lần nộp cho cơ quan khác".
3. Hệ thống lưu thêm lượt nộp `AuthoritySubmission` thứ hai gắn với `ComplianceDossier` của chuyến đi.

### Exception Flow

#### EXC-01: Hồ sơ chưa đủ điều kiện Sẵn sàng nộp

1. Transport Specialist cố gắng ghi nhận nộp hồ sơ khi vẫn còn ít nhất 1 mục giấy tờ bắt buộc trong hồ sơ chưa đạt.
2. Hệ thống chặn thao tác và thông báo: "Không thể nộp hồ sơ. Tất cả các mục giấy tờ bắt buộc phải được thẩm định Đạt hoặc được miễn nộp trước khi nộp cho cơ quan chức năng."

#### EXC-02: Trùng lặp mã tham chiếu với hồ sơ khác

1. Transport Specialist nhập Mã tham chiếu (CHED-A / MRN) đã từng được gắn cho `ComplianceDossier` của một chuyến đi khác.
2. Hệ thống báo lỗi trùng lặp mã tham chiếu và yêu cầu kiểm tra lại.

## Acceptance Criteria

#### AC-001: Ghi nhận nộp hồ sơ thành công

- **Given**: `ComplianceDossier` ở trạng thái sẵn sàng nộp.
- **When**: Transport Specialist nhập cơ quan TRACES-NT, mã `CHEDA.GB.2026.109283`, đính kèm tệp biên nhận và chọn Xác nhận.
- **Then**: Trạng thái `ComplianceDossier` chuyển sang trạng thái đã nộp và lưu nhật ký hệ thống.

#### AC-002: Chặn ghi nhận khi chưa hoàn thành 100% giấy tờ bắt buộc

- **Given**: Hồ sơ có 1 mục giấy tờ bắt buộc chưa đạt.
- **When**: Transport Specialist chọn Ghi nhận nộp cơ quan chức năng.
- **Then**: Hệ thống ngăn chặn và hiển thị thông báo lý do chưa đủ điều kiện.

#### AC-003: Phân quyền thực hiện

- **Given**: Customer xem trang `ComplianceDossier`.
- **When**: Customer tìm chức năng ghi nhận nộp cơ quan chức năng.
- **Then**: Nút thao tác bị ẩn hoàn toàn, chỉ dành riêng cho Transport Specialist.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Thời gian xử lý ghi nhận nộp hồ sơ dưới 2 giây.
- Traceability: Lưu trữ chính xác mã tham chiếu phục vụ đối soát tại cửa khẩu.

## Out of Scope

- Tự động đẩy dữ liệu sang hệ thống cổng dịch vụ công của chính phủ nước ngoài qua API.


