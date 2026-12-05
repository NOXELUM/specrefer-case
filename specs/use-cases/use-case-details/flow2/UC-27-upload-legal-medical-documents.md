---
id: UC-27
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-004
      why: "Thao tác trên giao diện Web responsive"
    - ref: BR-032
      why: "Kiểm tra hiệu lực và thẩm định chứng từ"
    - ref: BR-039
      why: "Nhiều tệp chung một phiên bản chứng từ"
    - ref: BR-079
      why: "Endpoint phân cấp theo hồ sơ và giấy tờ"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: ENT-ComplianceDocument
      why: "Metadata và trạng thái chứng từ đã nộp"
    - ref: ENT-DocumentVersion
      why: "Tệp và số phiên bản chứng từ"
    - ref: ENT-DocumentAttachment
      why: "Nhiều tệp thuộc một phiên bản chứng từ"
    - ref: ENT-DocumentRequest
      why: "Yêu cầu sửa hoặc nộp lại chứng từ"
    - ref: API-F2-NOP-CAP-NHAT-COMPLIANCEDOCUMENT
      why: "U1/U2/U2b nộp chứng từ và xem trước"
---
# UC-27: Nộp chứng từ giấy tờ cho hồ sơ (Upload Documents for Legal Requirement)

## Metadata

- **Story**: Là Customer, tôi muốn tải lên các tệp tin chứng từ scan hoặc chụp ảnh để đáp ứng các `DossierRequirement` quy định trong `ComplianceDossier` của chuyến đi.
- **Context**: Khi `ComplianceDossier` của chuyến đi đang trong giai đoạn chuẩn bị, Customer xem danh sách các `DossierRequirement` cần cung cấp và tải lên `ComplianceDocument` đính kèm (như scan Hộ chiếu ngựa, Giấy chứng nhận sức khỏe, Sổ ATA Carnet). Mỗi lần nộp có thể đính kèm 1 hoặc nhiều tệp ảnh/trang rời (tối đa 10MB mỗi tệp, định dạng PDF, JPG, PNG). Transport Specialist không được nộp giấy tờ thay cho Customer để đảm bảo tính pháp lý. Ngày hết hạn của giấy tờ phải còn hiệu lực cho đến ngày xe khởi hành.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

  - **Kiến trúc RESTful Phân cấp (Hierarchical Dossier Endpoints - BR-079)**:
    - Thao tác nộp tài liệu lần đầu: `POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/document`.
    - Thao tác nộp phiên bản bổ sung: `POST /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/document/versions`.
    - Thao tác sửa metadata tại chỗ (khi chưa review): `PATCH /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/document/metadata`.
    - Lấy link xem trước bảo mật có chữ ký: `GET /api/v1/compliance-dossiers/{dossierId}/requirements/{requirementId}/versions/{versionId}/preview`.

### Preconditions

- Customer đã đăng nhập và là người sở hữu đơn vận chuyển.
- `ComplianceDossier` của chuyến đi đang ở trạng thái đang chuẩn bị (`IN_PREPARATION`).
- `DossierRequirement` chọn nộp đang ở trạng thái Chưa nộp (`PENDING`), Đã yêu cầu nộp (`REQUESTED` — sau UC-31), hoặc Bị từ chối (`REJECTED`).
- Customer đã chuẩn bị tệp tin định dạng PDF, JPG, JPEG hoặc PNG (dung lượng không vượt quá 10MB mỗi tệp).

### Trigger

- Customer chọn "Tải lên chứng từ" tại một `DossierRequirement` cần nộp.

## Flow

### Main Flow: Nộp chứng từ lần đầu

1. Customer xem danh sách các `DossierRequirement` trong `ComplianceDossier` và chọn nút "Tải lên chứng từ" tại mục cần nộp.
2. Hệ thống hiển thị biểu mẫu nộp chứng từ bao gồm:
   - Nút chọn tệp đính kèm từ máy tính/điện thoại (cho phép chọn 1 hoặc nhiều tệp đại diện cho các trang scan).
   - Tên chứng từ (tùy chọn, mặc định lấy theo tên loại giấy tờ quy định).
   - Số hiệu chứng từ (ví dụ: Số hộ chiếu, Số biên nhận kiểm dịch).
   - Ngày cấp và Ngày hết hạn (bắt buộc nhập nếu loại giấy tờ yêu cầu thời hạn hiệu lực).
   - Cơ quan cấp (ví dụ: Cục Thú y, Hiệp hội Quản lý Hộ chiếu).
3. Customer chọn tệp chứng từ và điền đầy đủ các thông tin.
4. Customer chọn "Nộp chứng từ".
5. Hệ thống xác thực dữ liệu:
   - Kiểm tra định dạng tệp (PDF, JPG, JPEG, PNG) và dung lượng từng tệp (không vượt quá 10MB/tệp).
   - Kiểm tra ngày hết hạn của chứng từ phải bằng hoặc sau ngày chuyến đi dự kiến khởi hành, đồng thời đáp ứng đủ số ngày hiệu lực tối thiểu của quy định.
   - Kiểm tra `ComplianceDossier` đang ở trạng thái đang chuẩn bị.
6. Hệ thống khởi tạo chứng từ `ComplianceDocument` mới với mã định danh tự động (ví dụ: `DOC-20260925-1183`), tạo phiên bản `DocumentVersion` đầu tiên (Phiên bản 1) chứa toàn bộ các tệp đính kèm được chọn, và lưu trữ an toàn trên hệ thống.
7. Hệ thống cập nhật trạng thái `DossierRequirement` từ Chưa nộp (`PENDING`) / Đã yêu cầu nộp (`REQUESTED`) / Bị từ chối (`REJECTED`) sang trạng thái đã nộp (`PROVIDED` - chờ thẩm định), đồng thời nếu có `MissingDocumentReminder` / `DocumentRequest` đang `OPEN` liên quan thì chuyển sang `FULFILLED`.
8. Hệ thống gửi thông báo (Email + Web Notification) cho Transport Specialist để tiến hành thẩm định và hiển thị thông báo thành công: "Chứng từ đã được tải lên thành công. Đang chờ nhân viên chuyên trách thẩm định."

### Alternative Flow

#### ALT-01: Đính kèm nhiều trang/ảnh trong cùng một chứng từ

1. Chứng từ bao gồm nhiều trang chụp rời (như Hộ chiếu ngựa gồm trang thông tin, trang tiêm phòng, trang mã chip).
2. Customer chọn thêm tệp đính kèm tại biểu mẫu nộp.
3. Hệ thống cho phép chọn thêm các tệp ảnh/PDF và gom toàn bộ các tệp đính kèm này vào cùng Phiên bản 1 (`DocumentVersion` v1) của chứng từ đó.

### Exception Flow

#### EXC-01: Tệp tin vượt quá dung lượng cho phép (> 10MB)

1. Customer chọn tệp đính kèm có dung lượng lớn hơn 10MB.
2. Hệ thống chặn tải lên và báo lỗi: "Dung lượng tệp vượt quá giới hạn 10MB. Vui lòng nén tệp trước khi tải lên."

#### EXC-02: Sai định dạng tệp tin

1. Customer đính kèm tệp văn bản Word (.docx), tệp nén (.zip) hoặc tệp cài đặt (.exe).
2. Hệ thống từ chối và thông báo: "Định dạng tệp không hợp lệ. Hệ thống chỉ chấp nhận tệp PDF, JPG, JPEG và PNG."

#### EXC-03: Ngày hết hạn không hợp lệ

1. Customer nhập Ngày hết hạn của chứng từ rơi vào trước ngày khởi hành dự kiến.
2. Hệ thống chặn lưu và thông báo: "Ngày hết hạn của chứng từ phải bằng hoặc sau ngày khởi hành dự kiến của chuyến đi."

#### EXC-04: Nhân viên cố gắng nộp chứng từ thay khách hàng

1. Transport Specialist cố gắng tải lên chứng từ thay cho Customer.
2. Hệ thống từ chối truy cập và thông báo: "Chỉ có Khách hàng sở hữu đơn vận chuyển mới có quyền nộp chứng từ pháp lý."

#### EXC-05: Hồ sơ không ở trạng thái Đang chuẩn bị

1. Customer nộp chứng từ khi `ComplianceDossier` đang bị đóng hoặc đã gửi cơ quan chức năng.
2. Hệ thống chặn thao tác và báo lỗi: "Hồ sơ pháp lý hiện không ở trạng thái cho phép nộp bổ sung chứng từ."

## Acceptance Criteria

#### AC-001: Nộp chứng từ thành công

- **Given**: Customer chọn nộp Hộ chiếu cho 1 con ngựa đua.
- **When**: Upload tệp PDF 4MB, nhập số hiệu và ngày hết hạn hợp lệ sau ngày khởi hành, chọn Nộp.
- **Then**: Hệ thống lưu `ComplianceDocument` mới ở Phiên bản 1 (`DocumentVersion` v1) và chuyển trạng thái `DossierRequirement` thành đã nộp (chờ thẩm định).

#### AC-002: Kiểm tra dung lượng và định dạng tệp

- **Given**: Customer chọn tệp dung lượng lớn hơn 10MB hoặc sai định dạng.
- **When**: Bấm Nộp chứng từ.
- **Then**: Hệ thống chặn nộp và hiển thị thông báo lỗi tương ứng.

#### AC-003: Chặn nộp chứng từ đã hết hạn trước ngày khởi hành

- **Given**: Ngày khởi hành dự kiến là 20/10/2026.
- **When**: Customer nhập ngày hết hạn chứng từ là 15/10/2026.
- **Then**: Hệ thống chặn lưu và báo lỗi ngày hết hạn không đáp ứng hành trình.

#### AC-004: Chặn nhân viên nộp hộ khách hàng

- **Given**: Transport Specialist đang xem hồ sơ của Customer.
- **When**: Transport Specialist thực hiện thao tác nộp chứng từ.
- **Then**: Hệ thống từ chối và báo lỗi phân quyền.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-004: Quy định ứng dụng Web responsive
- BR-032: Xử lý Giấy tờ Pháp lý
- BR-039: Quy định đính kèm nhiều tệp tin trong một phiên bản chứng từ

## Non-Functional

- Performance: Thời gian tải tệp tin 10MB dưới 4 giây.
- Security: Tệp tin được mã hóa lưu trữ an toàn và phân quyền xem chặt chẽ.

## Out of Scope

- Tự động nhận diện chữ viết trên ảnh bằng trí tuệ nhân tạo (AI OCR).


