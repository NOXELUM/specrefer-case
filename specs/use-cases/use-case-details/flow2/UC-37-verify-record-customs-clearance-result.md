---
id: UC-37
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: ENT-CustomsClearanceProof
      why: "Minh chứng và kết quả thông quan hải quan"
    - ref: ENT-Transport
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: API-F2-THONG-QUAN-HAI-QUAN
      why: "X2/X3/X4 thẩm định kết quả thông quan"
    - ref: UC-36
      why: "Thẩm định minh chứng hải quan do Driver nộp"
---
# UC-37: Phê duyệt & Chốt bản ghi thông quan hải quan (Verify & Finalize Customs Clearance Result)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn thẩm định bằng chứng thông quan hải quan do Driver nộp, đối chiếu thông tin mã MRN, phân luồng hải quan, hạn hiệu lực Sổ ATA Carnet và chốt kết quả trong `CustomsClearanceProof` để chính thức hoàn tất thủ tục hải quan của chuyến đi.
- **Context**: Sau khi Driver nộp bằng chứng thông quan sơ bộ từ cửa khẩu (UC-36), bản ghi minh chứng trong entity `CustomsClearanceProof` ở trạng thái chờ xác minh. Transport Specialist mở giao diện hệ thống, đối chiếu hình ảnh con mộc trên Sổ ATA Carnet / Tờ khai hải quan, kiểm tra hạn hiệu lực Sổ ATA Carnet đối chiếu với `ComplianceDocument` của `ComplianceDossier`, nhập mã MRN và xác nhận kết quả thông quan chính thức.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend/Web: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Chuyến đi đã có bằng chứng thông quan do Driver nộp từ cửa khẩu (bản ghi entity `CustomsClearanceProof` ở trạng thái `PENDING_VERIFICATION` hoặc `HELD` từ UC-36).
- Transport Specialist có quyền quản lý hồ sơ pháp lý (`ComplianceDossier`) trên hệ thống.

### Trigger

- Transport Specialist nhấp chọn "Xác minh & Chốt kết quả hải quan" (Verify & Finalize Customs Result) trên giao diện quản lý `ComplianceDossier` của chuyến đi.

## Flow

### Main Flow: Phê duyệt & Chốt kết quả Đã thông quan

1. Transport Specialist mở giao diện Thẩm định Hải quan thuộc `ComplianceDossier` của chuyến đi. Hệ thống gọi API `GET /api/v1/compliance-dossiers/{dossierId}/customs-clearance-proofs?status=PENDING_VERIFICATION` để tải danh sách các bản ghi minh chứng thông quan hải quan đang chờ xác minh (hoặc lọc theo trạng thái `PENDING_VERIFICATION`, `CLEARED`, `HELD`, `REJECTED`, bỏ trống lấy tất cả).
2. Transport Specialist chọn một bản ghi minh chứng từ danh sách. Hệ thống gọi API `GET /api/v1/customs-clearance-proofs/{proofId}` và hiển thị chi tiết minh chứng chờ duyệt từ entity `CustomsClearanceProof`:
   - Ảnh chụp Sổ ATA Carnet / Tờ khai Hải quan đã đóng mộc do Driver gửi lên.
   - Thông tin cửa khẩu và phân luồng sơ bộ do Driver cung cấp.
   - Thông tin ngày hết hạn Sổ ATA Carnet (từ `ComplianceDocument` của chuyến đi nếu có) để Transport Specialist đối chiếu.
3. Transport Specialist thực hiện kiểm tra nghiệp vụ hải quan:
   - Kiểm tra tính rõ ràng của con mộc Hải quan cửa khẩu.
   - Kiểm tra hạn hiệu lực thực tế của Sổ tạm nhập tái xuất ATA Carnet.
   - Kiểm tra mã hiệu MRN (Movement Reference Number) trên hệ thống hải quan điện tử.
4. Transport Specialist nhập/xác nhận các thông tin chính thức: Mã MRN, Phân luồng hải quan (Luồng Xanh, Luồng Vàng, Luồng Đỏ), Ngày hết hạn Sổ ATA Carnet (nếu có).
5. Transport Specialist chọn kết quả thông quan "Đã thông quan" và chọn chốt kết quả.
6. Hệ thống cập nhật bản ghi entity `CustomsClearanceProof` thành trạng thái đã thông quan, được đánh dấu chốt chính thức hoàn tất, khóa chỉnh sửa bản ghi và tự động ghi nhật ký sự kiện vào `AuditDossier`.
7. Trạng thái của `ComplianceDossier` được giữ nguyên không thay đổi (kết quả hải quan được lưu trữ riêng biệt tại `CustomsClearanceProof`).
8. Hệ thống tự động phát thông báo Web Notification và gửi Email cho Driver, Escort, và Logistics Manager.
9. Màn hình hiển thị thông báo thành công: "Kết quả thông quan hải quan đã được xác minh và chốt chính thức."

### Alternative Flow

#### ALT-01: Hải quan giữ xe kiểm tra thực tế

1. Giấy tờ hoặc thông báo hải quan xác nhận chuyến hàng bị Hải quan giữ lại để kiểm tra thực tế (Luồng Đỏ).
2. Transport Specialist chọn kết quả "Bị giữ lại", chọn luồng kiểm tra (Luồng Đỏ), nhập ghi chú kiểm tra và chọn chốt kết quả.
3. Hệ thống cập nhật trạng thái của `CustomsClearanceProof` thành bị giữ lại, được đánh dấu chốt chính thức hoàn tất, giữ nguyên trạng thái `ComplianceDossier`, đồng thời gửi thông báo cho Logistics Manager để cập nhật lại kế hoạch vận tải ở Flow 3.

#### ALT-02: Yêu cầu Driver chụp lại chứng từ hải quan (Từ chối minh chứng mờ / thiếu)

1. Transport Specialist phát hiện ảnh chụp Sổ Carnet bị mờ, không thấy mộc đóng cửa khẩu hoặc thiếu trang xác nhận.
2. Transport Specialist chọn từ chối minh chứng và nhập lý do chi tiết (ví dụ: "Ảnh mờ không thấy rõ mộc đóng của Hải quan Calais").
3. Hệ thống cập nhật trạng thái `CustomsClearanceProof` thành từ chối, nhưng giữ cờ hoàn tất là chưa chốt, đồng thời phát thông báo Email và Web Notification yêu cầu Driver nộp lại ảnh bằng chứng mới qua UC-36 (không kích hoạt cảnh báo sự cố Flow 4).

### Exception Flow

#### EXC-01: Hải quan chính thức từ chối thông quan

1. Hải quan cửa khẩu từ chối cho thông quan chính thức (do sai lệch chứng từ nghiêm trọng hoặc Sổ ATA Carnet không hợp lệ).
2. Transport Specialist chọn kết quả "Từ chối thông quan", nhập lý do từ chối chính thức của Hải quan và chọn chốt kết quả.
3. Hệ thống cập nhật `CustomsClearanceProof` thành trạng thái từ chối, được đánh dấu chốt chính thức hoàn tất, lưu lý do từ chối, khóa bản ghi và giữ nguyên trạng thái của `ComplianceDossier`.
4. Do bản ghi đã chốt chính thức bị từ chối (`status = REJECTED` và `isFinalized = true`), hệ thống tự động phát thông báo cảnh báo mức độ khẩn cấp (`URGENT` Notification - Email + Web Notification) tới **Logistics Manager** (R18), đồng thời kích hoạt luồng xử lý sự cố khẩn cấp (Flow 4). *(Thông báo cho Customer nếu có được xử lý theo quy tắc bảo mật/làm sạch của Flow 4 BR-065).*

## Acceptance Criteria

#### AC-001: Chốt bản ghi thông quan thành công

- **Given**: Chuyến đi có minh chứng thông quan hợp lệ từ Driver trong entity `CustomsClearanceProof`.
- **When**: Transport Specialist xác minh mã MRN, chọn luồng hải quan, chọn trạng thái Đã thông quan và chốt kết quả.
- **Then**: Hệ thống cập nhật `CustomsClearanceProof` sang trạng thái Đã thông quan, được đánh dấu chốt chính thức hoàn tất, lưu nhật ký vào `AuditDossier`, không thay đổi trạng thái của `ComplianceDossier`, và gửi thông báo Email + Web Notification cho Driver và Logistics Manager.

#### AC-002: Khóa chỉnh sửa bản ghi sau khi chốt (Immutable Record Lock)

- **Given**: Bản ghi `CustomsClearanceProof` đã được Transport Specialist chốt hoàn tất.
- **When**: Bất kỳ người dùng nào cố gắng chỉnh sửa hoặc thay đổi thông tin bản ghi này qua API hoặc giao diện.
- **Then**: Hệ thống từ chối yêu cầu, hiển thị thông báo bản ghi đã chốt chính thức và chỉ cho phép xem (Read-only).

#### AC-003: Phân quyền thực hiện

- **Given**: Người dùng vai trò Customer hoặc Driver truy cập chức năng chốt kết quả hải quan.
- **When**: Gửi yêu cầu chốt kết quả.
- **Then**: Hệ thống từ chối truy cập và phản hồi lỗi phân quyền (403 Forbidden).

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### APIs

- X2: `GET /api/v1/compliance-dossiers/{dossierId}/customs-clearance-proofs?status=...` (Danh sách proof thông quan)
- X3: `GET /api/v1/customs-clearance-proofs/{proofId}` (Chi tiết proof chờ duyệt)
- X4: `PATCH /api/v1/customs-clearance-proofs/{proofId}/finalize` (Chốt hoặc từ chối kết quả)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Xử lý Giấy tờ Pháp lý & Sổ ATA Carnet

## Non-Functional

- Performance: Thời gian xử lý và lưu kết quả thông quan hải quan trong vòng 1.5 giây.
- Audit Log: Lưu vết 100% lịch sử kiểm tra mã MRN và hình ảnh chứng từ hải quan vào `AuditDossier`.

## Out of Scope

- Tự động nộp tiền thuế / phí bảo lãnh hải quan (Thuộc phạm vi xử lý sự cố tài chính ở Flow 4).

---

## Rationale & Business Context (Lý do cần UC-37)

1. **Phân định Trách nhiệm & Quản trị Rủi ro Hải quan:** Driver chỉ có nhiệm vụ chụp ảnh chứng từ tại cửa khẩu. Transport Specialist là người có chuyên môn nghiệp vụ về Hải quan quốc tế, phải rà soát mã MRN, tính hợp pháp của con mộc và thời hạn Sổ ATA Carnet trước khi chốt hồ sơ, tránh nguy cơ xe bị tạm giữ hoặc phạt tiền ở các cửa khẩu tiếp theo.
2. **Tính bất biến và sẵn sàng Kiểm toán:** Thao tác chốt của Transport Specialist đánh dấu bất biến bản ghi `CustomsClearanceProof` (đã được chốt chính thức) và ghi sự kiện vào `AuditDossier`, giúp hệ thống sẵn sàng cung cấp bằng chứng cho cơ quan Hải quan và Thuế đối soát sau chuyến đi.
3. **Phân biệt rõ ràng từ chối minh chứng và hải quan từ chối:** Giúp hệ thống xử lý đúng quy trình: yêu cầu tài xế nộp lại ảnh nếu ảnh mờ (chưa chốt chính thức), hoặc kích hoạt ngay quy trình xử lý sự cố khẩn cấp ở Flow 4 nếu Hải quan cửa khẩu chính thức từ chối thông quan (đã được chốt chính thức).

