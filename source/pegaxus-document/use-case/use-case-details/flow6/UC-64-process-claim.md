# UC-64: Xử lý và giải quyết khiếu nại bồi thường (Review and Resolve Claim)

## Metadata

- **Story**: Là Quản lý Điều hành Logistics (Logistics Manager - LM), tôi muốn thẩm định hồ sơ khiếu nại của khách hàng, đối chiếu với nhật ký sức khỏe ngựa, báo cáo sự cố và biên bản bàn giao e-POD, tiến hành thương thảo trực tiếp ngoài hệ thống và ghi nhận kết quả giải quyết chính thức (`ClaimResolution`) vào hệ thống, để kết thúc tranh chấp và xác lập số tiền bồi thường được duyệt (`approved_compensation_amount`) làm căn cứ kích hoạt thủ tục lập hóa đơn bồi thường tín dụng (Credit Note) tại Flow 6.
- **Context**: UC-64 thuộc Flow 6 (Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị).
  - Chỉ duy nhất `Logistics Manager` có quyền hạn thẩm định và phê duyệt phương án giải quyết khiếu nại của khách hàng.
  - Cấu trúc cơ sở dữ liệu DB v9: Bảng **`Claim`** và bảng **`ClaimResolution`** (quan hệ 1-1 qua `claim_id [unique]`).
  - **Triết lý Thiết kế Hệ thống DB v9 (Architecture SSOT Note)**:
    ```dbml
    Note: 'Claim: Khiếu nại do Customer gửi liên quan đến một lần bàn giao. Hệ thống chỉ lưu khiếu nại và kết quả; việc trao đổi/thương lượng giữa Customer và Manager diễn ra ngoài hệ thống.'
    Note: 'ClaimResolution: Kết quả xử lý/thỏa thuận cuối cùng của một Claim, ví dụ mức bồi thường thực tế sau khi hai bên trao đổi trực tiếp.'
    ```
    - Hệ thống phần mềm chỉ lưu trữ hồ sơ khiếu nại gốc (`Claim`) và văn bản hóa kết quả giải quyết cuối cùng (`ClaimResolution`).
    - Toàn bộ quá trình tiếp nhận chứng từ chi tiết, đàm phán, hòa giải hoặc đối thoại với khách hàng diễn ra **ngoài hệ thống (Off-system)** qua điện thoại, gặp mặt trực tiếp hoặc văn bản pháp lý.
  - **Quy trình Thẩm định Đối chiếu Đa chiều**:
    - Đối chiếu ghi chú tình trạng ngựa tại Biên bản đón (`PICKUP`) với Biên bản giao (`DELIVERY`) kèm chữ ký e-POD (`sender_signature_url`, `receiver_signature_url`).
    - Kiểm tra nhật ký sức khỏe ngựa dọc đường (`HorseHealthLog` từ UC-51/UC-54) và các báo cáo sự cố (`IncidentReport` từ UC-55/UC-56).
    - Xem xét nội dung `evidence_note` và yêu cầu `customer_note` do khách hàng gửi.
  - **Danh mục Kết quả Giải quyết (`resolution_type` - theo DB v9)**:
    - `COMPENSATION`: Đồng ý bồi thường toàn bộ số tiền yêu cầu.
    - `PARTIAL_COMPENSATION`: Đồng ý bồi thường một phần sau khi thương thảo.
    - `REFUND`: Hoàn trả một phần hoặc toàn bộ cước phí vận chuyển.
    - `SERVICE_RECOVERY`: Khắc phục dịch vụ (tặng voucher/giảm giá cho chuyến vận chuyển kế tiếp, không đền bù tiền mặt).
    - `NO_COMPENSATION`: Bác bỏ khiếu nại, từ chối bồi thường (do lỗi ngoại cảnh bất khả kháng hoặc chứng minh thương tật đã có từ trước khi đón ngựa).
    - `OTHER`: Phương án hòa giải khác.
  - **Liên kết Tài chính và Ràng buộc Nghiêm ngặt (BR-054, BR-057, BR-063)**:
    - Khi kết quả giải quyết có phát sinh chi trả tiền bồi thường (`approved_compensation_amount > 0`), hệ thống không chi tiền mặt trực tiếp mà Quản lý sẽ tạo Hóa đơn Ghi có (**`CREDIT_NOTE`** tại UC-67).
    - **Điều kiện tiên quyết bắt buộc (BR-057)**: Hóa đơn quyết toán cuối cùng (**`FINAL`** Invoice) của Booking đó **phải ở trạng thái đã thanh toán (`PAID`)** thì hệ thống mới cho phép tạo hóa đơn `CREDIT_NOTE` để khấu trừ hoặc hoàn trả tiền cho khách hàng.
- **Sprint**: 4
- **Priority**: Must
- **Status**: Ready for Review
- **Creator**: HoangNT20
- **Assignee**:
  - Frontend: Đội ngũ Frontend SWP391
  - Backend: Nguyễn Tiến Hoàng
  - QA: Đội ngũ QA SWP391

---

## Conditions

### Preconditions

1. Người dùng đã đăng nhập với vai trò duy nhất là `LOGISTICS_MANAGER`. Các vai trò khác bị từ chối truy cập.
2. Hồ sơ khiếu nại (`Claim`) đang ở trạng thái chờ xử lý (`status = PENDING`).
3. Khách hàng chưa hủy khiếu nại (`status != CANCELLED`).

### Trigger

Logistics Manager nhấp vào thông báo khiếu nại mới (UC-57/UC-63) hoặc chọn mục **"Claims Management"** trên thanh điều hướng Sidebar.

---

## Flow

### Main Flow: Thẩm định và chốt kết quả giải quyết khiếu nại

1. Logistics Manager mở trang danh sách khiếu nại và nhấp chọn hồ sơ khiếu nại cần xử lý.
2. Hệ thống tải toàn diện thông tin vụ việc:
   - Thông tin khiếu nại: Mã `claim_code`, Loại khiếu nại (`claim_type`), Số tiền yêu cầu bồi thường (`requested_compensation_amount` VND), Tiêu đề, Mô tả sự việc, Ghi chú bằng chứng (`evidence_note`), Ý kiến khách hàng (`customer_note`).
   - Dữ liệu đối chiếu nội bộ:
     - Biên bản bàn giao đón ban đầu (`PICKUP`) và bàn giao trả ngựa (`DELIVERY`) kèm chữ ký e-POD và ghi chú thể trạng ngựa (`horse_condition_note`, `discrepancy_note`).
     - Lịch sử nhật ký sức khỏe ngựa trong suốt chuyến đi (`HorseHealthLog`).
     - Danh sách sự cố phát sinh trên đường (`IncidentReport`) nếu có.
   - Trạng thái thanh toán của Booking: Kiểm tra hóa đơn `FINAL` đã thanh toán (`PAID`) hay chưa.
3. Logistics Manager bắt đầu thẩm định: Hệ thống tự động ghi nhận thời điểm xem xét `Claim.reviewed_at = now()`.
4. Logistics Manager tiến hành đối thoại và đàm phán giải pháp với Khách hàng ngoài hệ thống (qua điện thoại, gặp mặt trực tiếp hoặc email chính thức).
5. Sau khi hai bên thống nhất phương án, Logistics Manager nhấn nút **"Chốt Kết Quả Giải Quyết"** (Resolve Claim).
6. Hệ thống hiển thị biểu mẫu ghi nhận kết quả giải quyết (`ClaimResolution`):
   - Loại hình giải quyết (`resolution_type`): Manager chọn từ danh mục chuẩn hóa (`COMPENSATION`, `PARTIAL_COMPENSATION`, `REFUND`, `SERVICE_RECOVERY`, `NO_COMPENSATION`, `OTHER`).
   - Số tiền bồi thường phê duyệt (`approved_compensation_amount`): Nhập số tiền bồi thường thỏa thuận (số nguyên VND, ví dụ: 18.000.000). Nếu chọn `NO_COMPENSATION` hoặc `SERVICE_RECOVERY`, trường này là 0 hoặc để trống.
   - Đơn vị tiền tệ: Mặc định là **`VND`** (theo BR-058).
   - Tóm tắt thỏa thuận giải quyết (`resolution_summary`): Diễn giải nội dung thỏa thuận đạt được giữa hai bên (ví dụ: *Hai bên thống nhất công ty hỗ trợ chi phí điều trị thú y là 18.000.000 VND thông qua Hóa đơn bồi thường Credit Note.*).
   - Biện pháp khắc phục nội bộ (`corrective_action`): Chỉ đạo rút kinh nghiệm cho tổ lái/escort hoặc rà soát lại quy trình chèn đệm khoang xe.
   - Ghi chú nội bộ (`internal_note`): Ghi chú bảo mật cho ban quản lý.
7. Logistics Manager nhấn nút **"Xác Nhận & Hoàn Tất Giải Quyết"** (Confirm & Finalize Resolution).
8. Hệ thống thực hiện kiểm tra và lưu trữ trong một Transaction nguyên tử:
   - Tạo bản ghi `ClaimResolution`:
     - `claim_resolution_id`: UUID mới
     - `claim_id`: ID của khiếu nại (đảm bảo tính duy nhất 1-1)
     - `resolution_type`: Loại giải quyết đã chọn
     - `resolution_summary`: Tóm tắt thỏa thuận
     - `approved_compensation_amount`: Số tiền bồi thường phê duyệt
     - `currency`: `'VND'`
     - `corrective_action`: Biện pháp khắc phục
     - `internal_note`: Ghi chú nội bộ
     - `resolved_at`: `now()`
     - `created_at`, `updated_at`: `now()`
   - Cập nhật bản ghi `Claim`:
     - `status`:
       - Chuyển sang `claim_status.RESOLVED` (hoặc `APPROVED` nếu có bồi thường tiền và đang chờ thủ tục xuất Credit Note).
       - Nếu bác bỏ khiếu nại (`NO_COMPENSATION`): Chuyển sang `claim_status.REJECTED`.
     - `resolved_at = now()`
     - `updated_at = now()`
   - Tạo bản ghi `Notification` và gửi Email tự động thông báo kết quả giải quyết cho Khách hàng:
     - `notification_type`: `CLAIM`
     - `priority`: `NORMAL`
     - `title`: `[KẾT QUẢ XỬ LÝ KHIẾU NẠI] Mã hồ sơ: [claim_code]`
     - `message`: `Hồ sơ khiếu nại [claim_code] của quý khách đã được giải quyết với phương án: [resolution_type]. Vui lòng xem chi tiết biên bản thỏa thuận.`
     - `action_url`: `/claims/{claimId}`
   - **Liên kết tài chính (BR-054, BR-057)**:
     - Nếu có bồi thường tiền (`approved_compensation_amount > 0`): Hệ thống mở khóa tính năng tạo hóa đơn `CREDIT_NOTE` cho Booking này tại UC-67 khi hóa đơn `FINAL` của booking đạt trạng thái `PAID`.
9. Màn hình hiển thị thông báo thành công và chuyển trạng thái hồ sơ khiếu nại sang hoàn tất giải quyết.

---

### Alternative Flows

#### ALT-01: Bác bỏ hoàn toàn khiếu nại (Từ chối bồi thường - NO_COMPENSATION)
1. Qua đối chiếu dữ liệu e-POD đón và bàn giao, Manager chứng minh vết trầy xước của ngựa đã có từ trước khi bốc lên xe tại điểm xuất phát (đã ghi nhận rõ trong e-POD đón), hoặc thương tích do lỗi tự cắn của ngựa không phải lỗi chuyên chở.
2. Manager chọn `resolution_type = NO_COMPENSATION`, `approved_compensation_amount = 0`.
3. Nhập căn cứ từ chối chi tiết vào `resolution_summary` dẫn chứng số liệu e-POD.
4. Hệ thống cập nhật `Claim.status = REJECTED`, `Claim.resolved_at = now()`, gửi thông báo văn bản từ chối chính thức kèm bằng chứng phản hồi cho khách hàng.

---

### Exception Flows

#### EXC-01: Khiếu nại đã được giải quyết trước đó (Duplicate Resolution Conflict)
1. Yêu cầu giải quyết gửi lên khi hồ sơ khiếu nại đã có bản ghi trong `ClaimResolution`.
2. Ràng buộc duy nhất `claim_id [unique]` chặn lại và trả lỗi `409 CONFLICT`: *"Hồ sơ khiếu nại này đã được hoàn tất giải quyết trước đó."*

#### EXC-02: Vai trò không có thẩm quyền cố tình giải quyết khiếu nại
1. Tài khoản nhân viên khác (Coordinator, Specialist, Driver) cố tình gọi API giải quyết khiếu nại.
2. Hệ thống kiểm tra vai trò và từ chối ngay lập tức với mã lỗi `403 FORBIDDEN`.

---

## Acceptance Criteria

### AC-001: Giải quyết khiếu nại bồi thường thành công và tạo ClaimResolution
- **Given**: Khiếu nại `CLM-20261018-0005` yêu cầu bồi thường 30.000.000 VND đang ở trạng thái `PENDING`.
- **When**: Logistics Manager đàm phán thành công mức bồi hoàn 18.000.000 VND, chọn `resolution_type = PARTIAL_COMPENSATION`, nhập tóm tắt và xác nhận.
- **Then**:
  - Bản ghi `ClaimResolution` được tạo với `approved_compensation_amount = 18.000.000 VND`.
  - `Claim.status` cập nhật sang `RESOLVED`, lưu `resolved_at = now()`.
  - Khách hàng nhận được thông báo văn bản chính thức qua Web và Email.

### AC-002: Ràng buộc duy nhất 1-1 cho kết quả giải quyết (DB v9 SSOT)
- **Given**: Bản ghi `Claim` đã có kết quả trong `ClaimResolution`.
- **When**: Người dùng cố tình gửi request tạo thêm kết quả giải quyết thứ hai.
- **Then**: Ràng buộc duy nhất `claim_id [unique]` trong DB v9 kích hoạt từ chối thao tác, ngăn chặn duplicate kết quả giải quyết.

### AC-003: Mở khóa điều kiện lập hóa đơn bồi thường CREDIT_NOTE (BR-054, BR-057)
- **Given**: Khiếu nại đã được duyệt số tiền bồi thường 18.000.000 VND.
- **When**: Hóa đơn `FINAL` của Booking này đã thanh toán (`PAID`).
- **Then**: Hệ thống cho phép Logistics Manager tiến hành tạo hóa đơn `CREDIT_NOTE` tại UC-67 với số tiền tương ứng để thực hiện chi trả/khấu trừ cho khách hàng.

---

## References

### Rules
- **BR-037**: Quy định về thời hạn khiếu nại tối đa 24 giờ kể từ mốc hoàn thành ký nhận e-POD.
- **BR-054, BR-057**: Điều kiện bồi thường Claim qua hóa đơn CREDIT_NOTE (bắt buộc hóa đơn FINAL đã PAID).
- **BR-058**: Quy định tiền tệ VND và xử lý số nguyên.

### Database Mapping
- `Claim`: `claim_id`, `claim_code`, `status` (`claim_status: PENDING, APPROVED, REJECTED, RESOLVED, CANCELLED`), `reviewed_at`, `resolved_at`, `updated_at`.
- `ClaimResolution`: `claim_resolution_id`, `claim_id` (unique), `resolution_type` (`claim_resolution_type: COMPENSATION, PARTIAL_COMPENSATION, REFUND, SERVICE_RECOVERY, NO_COMPENSATION, OTHER`), `resolution_summary`, `approved_compensation_amount`, `currency = 'VND'`, `corrective_action`, `internal_note`, `resolved_at`, `created_at`.
- `Invoice`: `invoice_type = CREDIT_NOTE`, `status` (tạo tại UC-67 theo booking).
- `Notification`: `notification_type = CLAIM`.

### Dependencies
- **Services**: Claim Resolution Service, Notification Engine, Email Service.
- **UC-63**: Gửi khiếu nại (tiền đề nguồn tiếp nhận).
- **UC-67**: Lập hóa đơn (tạo hóa đơn CREDIT_NOTE khi có bồi thường).
