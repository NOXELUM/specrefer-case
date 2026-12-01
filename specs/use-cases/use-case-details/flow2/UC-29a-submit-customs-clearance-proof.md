# UC-29a: Nộp nhanh bằng chứng thông quan hải quan tại cửa khẩu (Submit Customs Clearance Proof)

## Metadata

- **Story**: Là Driver (Tài xế), tôi muốn chụp ảnh và nộp nhanh chứng từ thông quan (Tờ khai hải quan / Sổ ATA Carnet đã đóng mộc) tại cửa khẩu trên giao diện di động để hệ thống kịp thời ghi nhận bằng chứng thông quan mà không làm ngưng trệ hành trình xe.
- **Context**: Khi xe vận chuyển chở ngựa đến cửa khẩu hải quan (như Dover, Calais, Coquelles), Driver xuất trình Sổ tạm nhập tái xuất ATA Carnet hoặc tờ khai hải quan cho công chức Hải quan. Sau khi Hải quan đóng mộc thông quan, Driver sử dụng giao diện di động trên điện thoại để chụp ảnh chứng từ đã đóng mộc và gửi kết quả sơ bộ về hệ thống trung tâm.
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: HoangNT20
- **Assignee**:
  - Frontend/Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Chuyến xe đã di chuyển đến cửa khẩu hải quan biên giới.
- `ComplianceDossier` của chuyến đi đã hoàn tất và ở trạng thái đã được phê duyệt; kết quả kiểm dịch thực tế `QuarantineProof` gần nhất phải ở trạng thái Đạt hoặc Đạt kèm điều kiện. `ComplianceDossier` chỉ dùng để đối chiếu, còn minh chứng tại Hải quan được ghi nhận riêng trong `CustomsClearanceProof`.
- Driver được phân công chính thức cho chuyến đi và đã đăng nhập vào hệ thống Pegaxus trên trình duyệt di động.

### Trigger

- Driver nhấp chọn "Nộp bằng chứng hải quan" (Submit Customs Proof) tại điểm dừng cửa khẩu trên giao diện di động.

## Flow

### Main Flow: Nộp nhanh bằng chứng thông quan cửa khẩu

1. Driver mở màn hình "Chuyến đi hiện tại" trên giao diện di động, chọn điểm dừng Cửa khẩu Hải quan.
2. Driver nhấp chọn "Nộp bằng chứng hải quan".
3. Hệ thống hiển thị biểu mẫu nộp nhanh tối giản:
   - Tên cửa khẩu hải quan (Tự động gợi ý theo vị trí GPS hoặc chọn tuyến đường).
   - Mã tờ khai / Số MRN (Tùy chọn nhập nếu đã có).
   - Phân luồng hải quan nếu có (Luồng Xanh, Luồng Vàng, Luồng Đỏ).
   - Đánh dấu chuyến xe / ngựa có bị giữ lại kiểm tra hay không.
   - Ghi chú nhanh (Bắt buộc nhập nếu đánh dấu chuyến xe bị giữ lại).
   - Tệp ảnh đính kèm (Chụp trực tiếp Sổ ATA Carnet / Tờ khai đã đóng mộc Hải quan, hỗ trợ tải nhiều tệp ảnh, tối đa 10MB/tệp).
4. Driver chụp ảnh tờ khai đã đóng mộc và nhấn nộp bằng chứng.
5. Hệ thống khởi tạo bản ghi minh chứng thông quan hải quan mới trong entity `CustomsClearanceProof` đính kèm với `ComplianceDossier` của chuyến đi.
6. Hệ thống cập nhật trạng thái của `CustomsClearanceProof` thành chờ xác minh (hoặc trạng thái bị giữ lại nếu Driver đánh dấu giữ xe) và giữ nguyên trạng thái của `ComplianceDossier`. Driver không có quyền tự chốt kết quả thông quan chính thức.
7. Hệ thống tự động phát thông báo Web Notification và gửi Email cho Transport Specialist để tiến hành thẩm định chính thức.
8. Màn hình di động hiển thị thông báo thành công: "Nộp bằng chứng hải quan thành công. Đang chờ Transport Specialist xác minh."

### Alternative Flow

#### ALT-01: Hải quan giữ xe kiểm tra thực tế tại cửa khẩu

1. Hải quan yêu cầu chuyển xe sang bãi kiểm tra thực tế (Luồng Đỏ).
2. Driver chọn đánh dấu xe bị giữ lại, chọn luồng kiểm tra (Luồng Đỏ) và nhập ghi chú vị trí bãi kiểm tra.
3. Hệ thống cập nhật trạng thái minh chứng trong entity `CustomsClearanceProof` thành bị giữ lại, giữ nguyên trạng thái `ComplianceDossier`, đồng thời gửi thông báo Email và Web Notification khẩn tới Transport Specialist và Logistics Manager để phối hợp theo dõi.

### Exception Flow

#### EXC-01: Tệp ảnh không hợp lệ hoặc quá dung lượng

1. Tệp ảnh đính kèm vượt quá 10MB/tệp hoặc không thuộc định dạng tệp ảnh được hỗ trợ (PDF, JPG, JPEG, PNG).
2. Hệ thống hiển thị thông báo lỗi yêu cầu Driver chụp lại hoặc tải tệp ảnh đúng dung lượng và quy định.
3. Driver tải lại ảnh và thực hiện nộp lại.

#### EXC-02: Không thuộc chuyến đi được phân công

1. Driver không nằm trong danh sách phân công nhiệm vụ cho chuyến đi này.
2. Hệ thống từ chối quyền truy cập và hiển thị thông báo không có quyền thực hiện.

## Acceptance Criteria

#### AC-001: Nộp bằng chứng thông quan thành công trên giao diện di động

- **Given**: Driver thuộc chuyến đi đang ở cửa khẩu và có ảnh chụp Sổ ATA Carnet / Tờ khai đã đóng mộc.
- **When**: Driver gửi ảnh đính kèm và điền thông tin cửa khẩu trên trình duyệt di động.
- **Then**: Hệ thống tạo bản ghi entity `CustomsClearanceProof` ở trạng thái chờ xác minh, không làm thay đổi trạng thái của `ComplianceDossier`, và gửi thông báo Email + Web Notification cho Transport Specialist.

#### AC-002: Kiểm soát dung lượng tệp ảnh di động

- **Given**: Driver chụp ảnh chứng từ từ điện thoại di động.
- **When**: Tải các tệp ảnh lên hệ thống.
- **Then**: Hệ thống đảm bảo mỗi tệp ảnh đính kèm không vượt quá 10MB và gửi thành công trên mạng di động.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-003: Phân quyền Truy cập theo Vai trò (Role-Based Access Control - RBAC)
- BR-032: Quy định về Sổ tạm nhập tái xuất ATA Carnet & Tờ khai CDS/AIS

## Non-Functional

- Performance: Thời gian tải ảnh và tạo bản ghi sơ bộ trong vòng 3 giây trên mạng di động.
- Usability: Giao diện Web di động tối giản, hoàn thành thao tác nộp bằng chứng trong tối đa 3 bước.

## Out of Scope

- Kiểm tra tính hợp lệ pháp lý chi tiết của mã MRN và chốt kết quả hải quan chính thức (Thuộc phạm vi UC-29b của Transport Specialist).

---

## Rationale & Business Context (Lý do cần UC-29a)

1. **Loại bỏ điểm nghẽn thông tin tại cửa khẩu (Zero Bottleneck):** Driver là người trực tiếp làm việc với công chức Hải quan và nhận lại Sổ ATA Carnet đã đóng mộc. Việc cho phép Driver chụp nộp bằng chứng ngay tại luồng thông quan giúp dữ liệu được truyền về trung tâm tức thì, tránh ngưng trệ hành trình.
2. **Đáp ứng chính xác vai trò Driver:** Driver có nhiệm vụ báo cáo mốc di chuyển và nộp minh chứng thông quan thực tế ngay tại cửa khẩu.
3. **Tối ưu trải nghiệm Web di động (Mobile Responsive UX):** Thao tác được thiết kế cực kỳ tối giản (chụp ảnh + chọn thông tin sơ bộ), hoàn thành nhanh chóng mà không làm ảnh hưởng đến việc điều khiển xe di chuyển rời cửa khẩu.
tra tính pháp lý chi tiết của mã MRN và chốt bản ghi bất biến (Thuộc phạm vi UC-29b).

---

## Rationale & Business Context (Lý do cần UC-29a)

1. **Loại bỏ điểm nghẽn thông tin tại cửa khẩu (Zero Bottleneck):** Driver là người trực tiếp làm việc với công chức Hải quan và nhận lại Sổ ATA Carnet đã đóng mộc. Việc cho phép Driver chụp nộp bằng chứng ngay tại luồng thông quan giúp dữ liệu được truyền về trung tâm tức thì, tránh ngưng trệ hành trình.
2. **Đáp ứng chính xác vai trò Driver theo `overall.md`:** Tài liệu kiến trúc tổng quan `overall.md` (Mục 1.4) quy định Driver có nhiệm vụ báo cáo mốc di chuyển *"Đã hoàn thành thông quan"*. UC-29a cụ thể hóa trách nhiệm này bằng thao tác gửi bằng chứng thực tế từ trình duyệt di động.
3. **Tối ưu trải nghiệm Web di động (Mobile Responsive UX):** Thao tác được thiết kế cực kỳ tối giản (chụp ảnh + chọn kết quả sơ bộ), mất dưới 30 giây, giúp tài xế hoàn thành nhanh chóng mà không làm ảnh hưởng đến việc điều khiển xe di chuyển rời cửa khẩu.
