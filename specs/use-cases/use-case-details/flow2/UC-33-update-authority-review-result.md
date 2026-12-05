---
id: UC-33
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-048
      why: "Vòng đời MAIN và EXTRA của hồ sơ pháp lý"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-AuthoritySubmission
      why: "Lần nộp và kết quả cơ quan chức năng"
    - ref: ENT-AuthoritySubmissionEvidenceFile
      why: "Tệp chứng minh việc nộp hồ sơ"
    - ref: API-F2-NOP-CAP-NHAT-KET-QUA-CO-QUAN-CHUC-NANG
      why: "S3 cập nhật kết quả cơ quan"
---
# UC-33: Cập nhật kết quả xét duyệt của cơ quan chức năng (Update Authority Review Result)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn cập nhật kết quả phản hồi chính thức từ cơ quan chức năng (Phê duyệt, Từ chối hẳn, hoặc Trả về yêu cầu sửa đổi) để cập nhật trạng thái pháp lý chính thức của chuyến đi.
- **Context**: Sau khi nộp `ComplianceDossier` tới cơ quan kiểm dịch/hải quan chính phủ, cơ quan chức năng sẽ đưa ra văn bản trả lời. Transport Specialist tiếp nhận và ghi nhận kết quả lên hệ thống vào entity `AuthoritySubmission` kèm tệp minh chứng văn bản (`AuthoritySubmissionEvidenceFile`). Nếu tất cả các cơ quan bắt buộc đều Phê duyệt, `ComplianceDossier` chuyển sang `APPROVED` (nếu mới duyệt một phần cơ quan bắt buộc, hồ sơ chuyển `PENDING` chờ các cơ quan còn lại). Khi hồ sơ chính (`MAIN`) đạt `APPROVED`, chuyến vận chuyển đủ điều kiện pháp lý để chuyển `Transport.status = READY` và thực hiện bàn giao xuất phát (`PICKUP` ở UC-72). Nếu bị Trả về, hồ sơ quay lại trạng thái `IN_PREPARATION` để Customer bổ sung và nộp lại. Nếu bị Cơ quan bắt buộc từ chối hẳn, toàn bộ `ComplianceDossier` sẽ bị chuyển sang trạng thái Đóng vĩnh viễn (`CLOSED`) và không được nộp lại.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- `ComplianceDossier` của chuyến đi đang ở trạng thái đã nộp hoặc đang xét duyệt.
- Transport Specialist đã nhận được văn bản phản hồi chính thức từ cơ quan chức năng.

### Trigger

- Transport Specialist chọn "Cập nhật kết quả xét duyệt của cơ quan chức năng".

## Flow

### Main Flow: Cập nhật kết quả Phê duyệt

1. Transport Specialist xem màn hình `ComplianceDossier` của chuyến vận chuyển.
2. Transport Specialist chọn "Cập nhật kết quả xét duyệt".
3. Hệ thống hiển thị biểu mẫu cập nhật kết quả bao gồm:
   - Quyết định chính thức (Phê duyệt Đạt, Từ chối hẳn, Trả về yêu cầu sửa đổi).
   - Số giấy phép / Mã phê duyệt chính thức (bắt buộc nhập nếu Phê duyệt).
   - Ngày cấp và Ngày hết hạn giấy phép (nếu có).
   - Tệp tin văn bản quyết định chính thức của cơ quan nhà nước (bắt buộc đính kèm, lưu vào `AuthoritySubmissionEvidenceFile`).
   - Ghi chú thẩm định.
4. Transport Specialist chọn kết quả "Phê duyệt Đạt", nhập số giấy phép và tải lên bản scan văn bản phê duyệt.
5. Transport Specialist chọn "Lưu kết quả xét duyệt".
6. Hệ thống kiểm tra: Nếu tất cả các cơ quan chức năng bắt buộc đều đã Phê duyệt Đạt, hệ thống cập nhật trạng thái `ComplianceDossier` sang trạng thái đã phê duyệt (`APPROVED`); nếu vẫn còn cơ quan bắt buộc khác đang chờ quyết định, hồ sơ chuyển sang trạng thái `PENDING`.
7. Khi `ComplianceDossier` đạt `APPROVED`: hệ thống tự động gửi thông báo (Email + Web Notification) cho Logistics Manager, Route Coordinator và Customer; đồng thời mở khóa điều kiện cho phép `Transport` chuyển sang `READY` và thực hiện bàn giao xuất phát (`PICKUP` - UC-72) nếu RoutePlan đã `CONFIRMED` và Đợt 2 đã phân công đủ Driver/Escort (việc phân công Driver/Escort/Xe ở UC-46 đã mở từ lúc RoutePlan `CONFIRMED`).
8. Hệ thống hiển thị thông báo thành công: "Đã ghi nhận kết quả Phê duyệt thành công. Hồ sơ Pháp lý đã sẵn sàng 100%."

### Alternative Flow

#### ALT-01: Cơ quan chức năng trả hồ sơ yêu cầu sửa đổi/bổ sung

1. Tại bước 4, Transport Specialist chọn kết quả "Trả về yêu cầu sửa đổi".
2. Transport Specialist nhập chi tiết yêu cầu của cơ quan chức năng, đặt ngày hạn nộp lại và tải lên văn bản thông báo.
3. Transport Specialist chọn "Lưu kết quả xét duyệt".
4. Hệ thống chuyển trạng thái `ComplianceDossier` về trạng thái đang chuẩn bị để mở quyền cho Customer và Transport Specialist bổ sung chứng từ rồi nộp lại.

### Exception Flow

#### EXC-01: Cơ quan chức năng từ chối cấp phép hẳn

1. Tại bước 4, cơ quan chức năng ban hành văn bản từ chối cấp phép (do khu vực khởi hành bùng phát dịch bệnh nghiêm trọng).
2. Transport Specialist chọn "Từ chối hẳn", nhập Lý do từ chối chính thức và đính kèm văn bản từ chối.
3. Hệ thống cập nhật kết quả `AuthoritySubmission` thành Từ chối (`REJECTED`). Nếu đây là cơ quan bắt buộc (`is_required = true`), hệ thống tự động chuyển `ComplianceDossier` sang trạng thái đã đóng vĩnh viễn (`CLOSED`, lưu `rejectedAt`, `rejectionReason`, `closedAt`) và khóa vĩnh viễn không cho nộp lại.
4. Hệ thống phát cảnh báo khẩn cấp (Email + Web Notification) cho Logistics Manager và Customer để tiến hành xử lý hủy/hoãn chuyến đi.

#### EXC-02: Thiếu tệp tin văn bản quyết định chính thức

1. Transport Specialist cập nhật kết quả Phê duyệt, Từ chối hoặc Trả về nhưng để trống tệp tin đính kèm.
2. Hệ thống chặn lưu và yêu cầu: "Vui lòng tải lên tệp tin văn bản thông báo chính thức của cơ quan chức năng."

## Acceptance Criteria

#### AC-001: Cập nhật phê duyệt hồ sơ thành công

- **Given**: `ComplianceDossier` đang ở trạng thái đã nộp.
- **When**: Transport Specialist chọn Phê duyệt, nhập số giấy phép `EU-PERMIT-2026-881` và đính kèm tệp PDF.
- **Then**: Trạng thái `ComplianceDossier` chuyển sang đã phê duyệt và thông báo cho các bên liên quan.

#### AC-002: Xử lý đóng hồ sơ vĩnh viễn khi bị từ chối hẳn

- **Given**: Cơ quan chức năng ban hành văn bản từ chối cấp phép.
- **When**: Transport Specialist chọn Từ chối hẳn và nhập lý do.
- **Then**: Trạng thái `ComplianceDossier` chuyển thành đã đóng vĩnh viễn, phát cảnh báo khẩn cấp cho Logistics Manager.

#### AC-003: Bắt buộc tệp văn bản quyết định

- **Given**: Biểu mẫu cập nhật kết quả xét duyệt.
- **When**: Transport Specialist không tải lên tệp văn bản đính kèm và chọn Lưu.
- **Then**: Hệ thống từ chối lưu và yêu cầu tải lên chứng từ đính kèm.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Xử lý Giấy tờ Pháp lý

## Non-Functional

- Performance: Lưu kết quả xét duyệt dưới 2 giây.
- Traceability: Lưu trữ vĩnh viễn văn bản phê duyệt trong nhật ký hệ thống.

## Out of Scope

- Tự động thay đổi quyết định hành chính của cơ quan nhà nước.


