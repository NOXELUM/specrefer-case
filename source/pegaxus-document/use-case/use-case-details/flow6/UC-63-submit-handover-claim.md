# UC-63: Gửi khiếu nại và yêu cầu bồi thường khi nhận hàng (Submit Handover Claim)

## Metadata

- **Story**: Là Khách hàng (Customer - Chủ ngựa / Đại diện CLB Đua ngựa), tôi muốn gửi phiếu khiếu nại hoặc yêu cầu bồi thường sau khi nhận bàn giao ngựa nếu phát hiện ngựa bị chấn thương, suy giảm sức khỏe, mất mát thiết bị đi kèm, hoặc trễ giờ vi phạm cam kết, kèm theo mô tả, số tiền yêu cầu bồi thường và ghi chú bằng chứng trong thời hạn quy định 24 giờ sau khi ký biên bản bàn giao điện tử e-POD, để Quản lý Logistics tiếp nhận, xác minh và tiến hành quy trình thương thảo giải quyết.
- **Context**: UC-63 thuộc Flow 6 (Bàn giao, Khiếu nại, Tài chính & Báo cáo Quản trị).
  - Vận chuyển ngựa đua giá trị cao luôn đi kèm các cam kết khắt khe về an toàn và phúc lợi động vật. Tại mốc bàn giao cuối cùng (`DELIVERY`) hoặc mốc tiếp nhận, nếu ngựa bị trầy xước, sốt cao, mất nước hoặc phát sinh sự cố, khách hàng có quyền mở hồ sơ khiếu nại chính thức.
  - Cấu trúc cơ sở dữ liệu DB v9: Bảng **`Claim`**.
    - Mỗi khiếu nại bắt buộc gắn với một biên bản bàn giao cụ thể (`handover_record_id`) và định danh khách hàng (`customer_id`).
    - Khóa ngoại `Claim.handover_record_id` có quan hệ **N - 1** với `HandoverRecord`: **Một lần bàn giao CÓ THỂ phát sinh nhiều khiếu nại độc lập** cho các danh mục vi phạm khác nhau (ví dụ: khiếu nại chấn thương ngựa `HORSE_INJURY` và khiếu nại thất lạc phụ kiện `LOSS`).
    - Mã định danh sinh tự động: `claim_code` có định dạng `CLM-YYYYMMDD-XXXX`.
  - **Lưu ý Kiến trúc & Triết lý Thiết kế DB v9 (Architecture SSOT Note)**:
    - Trong DB v9, bảng `Claim` được thiết kế **tinh gọn có chủ đích (Intentionally Simple)**:
      ```dbml
      Note: 'Claim: Khiếu nại do Customer gửi liên quan đến một lần bàn giao. Hệ thống chỉ lưu khiếu nại và kết quả; việc trao đổi/thương lượng giữa Customer và Manager diễn ra ngoài hệ thống.'
      ```
    - **Hoàn toàn KHÔNG có bảng lưu tệp ảnh / bằng chứng cho Claim** (không có bảng `ClaimAttachment` hay `ClaimPhoto`; `ProofAttachment` chỉ dành cho kiểm dịch/hải quan biên giới).
    - Khách hàng cung cấp thông tin bằng chứng thông qua trường văn bản **`evidence_note text`** (mô tả bằng chứng, dẫn link lưu trữ ngoài hoặc danh mục tài liệu giám định) và ý kiến đề xuất tại **`customer_note text`**.
    - Toàn bộ hồ sơ bệnh án thú y gốc, ảnh chụp thương tật chi tiết, và quá trình trao đổi, đối thoại, thương lượng đền bù thực tế giữa Khách hàng và Logistics Manager diễn ra **ngoài hệ thống (Off-system)**.
  - **Quy tắc Thời hạn Khiếu nại Bồi thường (BR-037)**:
    - Khách hàng được quyền mở phiếu khiếu nại bồi thường tối đa **24 giờ** kể từ thời điểm hoàn tất ký biên bản bàn giao điện tử e-POD (`HandoverRecord.status = COMPLETED`, căn cứ theo `HandoverRecord.completed_at`).
    - **Sau 24 giờ**, hệ thống tự động khóa tính năng tạo khiếu nại trên giao diện Customer Portal và từ chối request API tương ứng (ngăn chặn khiếu nại về các chấn thương phát sinh sau khi ngựa đã rời khỏi sự quản lý của đơn vị vận chuyển).
  - **Quy chuẩn Tiền tệ & Số tiền theo DB v9 (BR-058)**:
    - `currency`: Mặc định lưu trữ và hiển thị là `'VND'`.
    - Số tiền yêu cầu bồi thường `requested_compensation_amount`: Kiểu dữ liệu `decimal(18,2)`, nhập theo số nguyên VND không có cents.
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

1. Người dùng đã đăng nhập với vai trò `CUSTOMER` và là chủ sở hữu hợp pháp của Booking vận chuyển.
2. Biên bản bàn giao (`HandoverRecord`) liên quan đã hoàn tất ký nhận (`status = COMPLETED` và đã có `completed_at`).
3. Thời điểm gửi khiếu nại nằm trong thời hạn **24 giờ** tính từ mốc hoàn thành ký biên bản bàn giao (`now() <= HandoverRecord.completed_at + 24 hours` theo BR-037).

### Trigger

Khách hàng nhấn nút **"Gửi Khiếu Nại / Bồi Thường"** (Submit Claim) từ màn hình Chi tiết Biên bản bàn giao (Handover Record Detail) hoặc từ mục Theo dõi Đơn hàng trên Customer Portal.

---

## Flow

### Main Flow: Khách hàng gửi hồ sơ khiếu nại bồi thường

1. Khách hàng truy cập vào màn hình Chi tiết Biên bản bàn giao (`HandoverRecord`) vừa hoàn tất ký nhận.
2. Hệ thống kiểm tra thời hạn khiếu nại theo BR-037:
   - Nếu trong vòng 24 giờ tính từ `completed_at`: Hiển thị nút **"Gửi Khiếu Nại / Bồi Thường"** kèm đồng hồ đếm ngược thời gian còn lại (ví dụ: *Thời hạn khiếu nại còn lại: 18 giờ 24 phút*).
   - Nếu đã quá 24 giờ: Nút bị vô hiệu hóa kèm thông báo thời hạn khiếu nại đã kết thúc (chuyển sang EXC-01).
3. Khách hàng nhấp vào nút gửi khiếu nại. Hệ thống hiển thị biểu mẫu tạo phiếu khiếu nại:
   - Thông tin biên bản bàn giao liên kết: Mã biên bản (`handover_code`), Thời điểm hoàn thành (`completed_at`), Bên giao, Bên nhận (hệ thống tự động liên kết).
   - Phân loại khiếu nại (`claim_type` - theo `claim_type` DB v9):
     - `HORSE_INJURY`: Ngựa bị thương tích ngoại khoa (trầy xước, rách da, què chân, chảy máu).
     - `HORSE_HEALTH`: Sức khỏe ngựa suy giảm nghiêm trọng (mất nước, sốt, đau bụng Colic, kiệt sức).
     - `DAMAGE`: Hư hỏng trang thiết bị/phụ kiện đi kèm của ngựa (yên cương, chăn nỉ bảo vệ, hộp thuốc riêng).
     - `LOSS`: Thất lạc hành lý, giấy tờ gốc hoặc phụ kiện bàn giao.
     - `DELAY`: Giao ngựa trễ giờ nghiêm trọng gây ảnh hưởng đến lịch thi đấu giải đua.
     - `DOCUMENT_ISSUE`: Giấy tờ kiểm dịch/hộ chiếu bị sai lệch hoặc rách nát.
     - `SERVICE_ISSUE`: Thái độ phục vụ hoặc vi phạm quy chuẩn chăm sóc ngựa.
     - `OTHER`: Khiếu nại khác.
   - Tiêu đề khiếu nại (`title`): Tóm tắt ngắn gọn vấn đề (ví dụ: *Ngựa Pegasus King bị trầy xước chân trước và sốt cao khi nhận tại trạm Paris*).
   - Mô tả chi tiết vấn đề (`description`): Diễn giải cụ thể hiện trạng khi nhận ngựa so với lúc bàn giao ban đầu.
   - Số tiền yêu cầu bồi thường nếu có (`requested_compensation_amount`): Khách hàng nhập số tiền đề nghị đền bù (số nguyên VND). Nếu chỉ khiếu nại phản ánh chất lượng dịch vụ không đòi tiền, có thể để trống.
   - Đơn vị tiền tệ (`currency`): Mặc định là **`VND`** (theo BR-058).
   - Ghi chú bằng chứng (`evidence_note`): Mô tả các bằng chứng hiện trường, dẫn đường dẫn chia sẻ video/ảnh hoặc biên bản khám thú y độc lập để đối chiếu.
   - Ý kiến / Yêu cầu của khách hàng (`customer_note`): Mong muốn hướng xử lý (hoàn tiền, trả tiền thuốc thú y, trừ cước chuyến sau...).
4. Khách hàng kiểm tra lại thông tin và nhấn nút **"Gửi Hồ Sơ Khiếu Nại"** (Submit Official Claim).
5. Hệ thống kiểm tra hợp lệ dữ liệu:
   - `title` và `description` không được để trống, độ dài tối thiểu 10 ký tự.
   - `claim_type` phải được chọn từ danh mục chuẩn hóa.
   - Nếu có nhập `requested_compensation_amount`, số tiền phải là số nguyên dương hợp lệ > 0.
   - Thời điểm gửi vẫn thỏa mãn trong hạn 24 giờ (`now() <= completed_at + 24 hours`).
6. Hệ thống thực hiện ghi dữ liệu vào CSDL trong một Transaction nguyên tử:
   - Sinh mã khiếu nại tự động: `CLM-YYYYMMDD-XXXX` (sử dụng thuật toán sinh mã ngẫu nhiên bảo mật, retry 20 lần đảm bảo tính duy nhất).
   - Tạo bản ghi `Claim`:
     - `claim_code`: `CLM-YYYYMMDD-XXXX`
     - `customer_id`: ID tài khoản của khách hàng
     - `handover_record_id`: ID biên bản bàn giao liên kết
     - `claim_type`: Loại khiếu nại đã chọn
     - `status`: `claim_status.PENDING`
     - `title`: Tiêu đề khiếu nại
     - `description`: Mô tả chi tiết
     - `requested_compensation_amount`: Số tiền yêu cầu bồi thường (nếu có)
     - `currency`: `'VND'`
     - `evidence_note`: Ghi chú bằng chứng
     - `customer_note`: Ý kiến của khách hàng
     - `submitted_at`: `now()`
     - `created_at`, `updated_at`: `now()`
   - Tạo bản ghi `Notification` ưu tiên cao gửi tới `LOGISTICS_MANAGER`:
     - `notification_type`: `CLAIM`
     - `priority`: `HIGH`
     - `title`: `[KHIẾU NẠI MỚI TỪ KHÁCH HÀNG] Mã: CLM-YYYYMMDD-XXXX`
     - `message`: `Khách hàng đã gửi khiếu nại [claim_type] cho biên bản [handover_code]. Tiền yêu cầu: [amount] VND.`
     - `reference_type`: `'Claim'`, `reference_id`: `claim_id`
     - `action_url`: `/claims/{claimId}`
   - Gửi Email tự động xác nhận tiếp nhận khiếu nại cho Customer kèm số tham chiếu hồ sơ.
7. Giao diện Customer hiển thị thông báo thành công:
   - *"Hồ sơ khiếu nại CLM-YYYYMMDD-XXXX đã được tiếp nhận thành công. Quản lý Điều hành Logistics sẽ kiểm tra và liên hệ phản hồi với quý khách."*
   - Khách hàng có thể theo dõi tiến độ giải quyết khiếu nại trên portal.

---

### Alternative Flows

#### ALT-01: Khách hàng tạo nhiều khiếu nại độc lập cho cùng một lần bàn giao
1. Sau khi gửi khiếu nại về sức khỏe ngựa (`claim_type = HORSE_HEALTH`), khách hàng kiểm tra khoang hàng phát hiện thêm bộ yên cương thi đấu bị rách hỏng nặng.
2. Khách hàng quay lại biên bản bàn giao (vẫn trong hạn 24 giờ) và nhấn tạo tiếp khiếu nại thứ hai với `claim_type = DAMAGE`.
3. Hệ thống tiếp nhận thành công bản ghi `Claim` thứ hai (quan hệ N-1 với `HandoverRecord`), sinh mã `claim_code` mới và gửi thông báo độc lập tới Quản lý Logistics để thẩm định song song.

#### ALT-02: Khách hàng chủ động hủy phiếu khiếu nại (Cancel Claim)
1. Trước khi Quản lý Logistics tiến hành xử lý, khách hàng đạt được thỏa thuận riêng hoặc phát hiện hiểu nhầm về thể trạng ngựa (ngựa chỉ mệt tạm thời đã hồi phục).
2. Khách hàng mở phiếu khiếu nại đang ở trạng thái `PENDING` và chọn **"Hủy Khiếu Nại"** (Cancel Claim).
3. Khách hàng nhập lý do hủy (`cancellation_reason`).
4. Hệ thống cập nhật `Claim.status = CANCELLED`, lưu `cancelled_at = now()`, đồng thời gửi thông báo cập nhật cho Logistics Manager.

---

### Exception Flows

#### EXC-01: Quá thời hạn 24 giờ khiếu nại theo BR-037
1. Khách hàng cố tình truy cập hoặc gọi API gửi khiếu nại khi đã quá 24 giờ kể từ thời điểm ký biên bản bàn giao (`now() > HandoverRecord.completed_at + 24 hours`).
2. Hệ thống chặn lại và thông báo lỗi `422 CLAIM_WINDOW_EXPIRED`:
   - *"Thời hạn tiếp nhận khiếu nại bồi thường cho biên bản bàn giao này (tối đa 24 giờ sau khi ký nhận theo Điều khoản Vận chuyển BR-037) đã hết hiệu lực. Mọi thắc mắc vui lòng liên hệ trực tiếp hotline Chăm sóc Khách hàng để được hỗ trợ."*

#### EXC-02: Biên bản bàn giao chưa hoàn tất ký nhận
1. Khách hàng cố tình gửi khiếu nại khi biên bản bàn giao đang ở trạng thái `PLANNED` hoặc `IN_PROGRESS`.
2. Hệ thống từ chối với lỗi: *"Biên bản bàn giao chưa được ký nhận hoàn tất. Chỉ có thể khiếu nại sau khi đã hoàn thành thủ tục giao nhận hàng."* (Mã lỗi `422 HANDOVER_NOT_COMPLETED`).

---

## Acceptance Criteria

### AC-001: Khởi tạo khiếu nại thành công trong thời hạn 24 giờ
- **Given**: Biên bản bàn giao `HO-20261018-0001` đã hoàn tất ký nhận cách đây 5 giờ (`completed_at`).
- **When**: Khách hàng gửi khiếu nại `HORSE_INJURY`, nhập đầy đủ tiêu đề, mô tả, số tiền yêu cầu 20.000.000 VND và ghi chú bằng chứng.
- **Then**:
  - Bản ghi `Claim` được tạo thành công với mã định danh chuẩn `CLM-YYYYMMDD-XXXX`.
  - `status` ban đầu là `PENDING`.
  - Thông báo ưu tiên `HIGH` gửi tức thời tới Logistics Manager.

### AC-002: Hỗ trợ tạo nhiều khiếu nại độc lập cho cùng một lần bàn giao (N - 1)
- **Given**: Biên bản bàn giao `HO-20261018-0001` đã có 1 khiếu nại `HORSE_INJURY` đang ở trạng thái `PENDING`.
- **When**: Khách hàng gửi tiếp 1 khiếu nại loại `DAMAGE` cho thiết bị yên cương bị hỏng trong hạn 24 giờ.
- **Then**:
  - Hệ thống lưu thành công bản ghi `Claim` thứ hai với mã riêng biệt.
  - Cả hai khiếu nại cùng hiển thị trong danh sách để quản lý xử lý độc lập.

### AC-003: Chặn khiếu nại sau 24 giờ theo BR-037
- **Given**: Biên bản bàn giao đã hoàn tất ký nhận cách đây 25 giờ (`now() > completed_at + 24h`).
- **When**: Khách hàng gọi API tạo khiếu nại.
- **Then**: Hệ thống từ chối với mã lỗi `422 CLAIM_WINDOW_EXPIRED`.

---

## References

### Rules
- **BR-037**: Quy định về thời hạn khiếu nại tối đa 24 giờ kể từ mốc ký nhận e-POD (`HandoverRecord.completed_at`).
- **BR-058**: Quy định tiền tệ VND và xử lý số nguyên.

### Database Mapping
- `Claim`: `claim_id`, `claim_code`, `customer_id`, `handover_record_id`, `claim_type` (`claim_type: HORSE_INJURY, HORSE_HEALTH, LOSS, DAMAGE, DELAY, DOCUMENT_ISSUE, SERVICE_ISSUE, OTHER`), `status` (`claim_status: PENDING, APPROVED, REJECTED, RESOLVED, CANCELLED`), `title`, `description`, `requested_compensation_amount`, `currency = 'VND'`, `evidence_note`, `customer_note`, `submitted_at`, `reviewed_at`, `resolved_at`, `cancelled_at`, `cancellation_reason`, `created_at`, `updated_at`.
- `HandoverRecord`: `handover_record_id`, `handover_code`, `status` (`COMPLETED`), `completed_at`.
- `Notification`: `notification_type = CLAIM`, `priority = HIGH`.

### Dependencies
- **Services**: Claim Service, Notification Engine, Email Service.
- **UC-62**: Bàn giao chặng và ký e-POD (tạo `HandoverRecord` hoàn tất).
- **UC-64**: Xử lý và giải quyết khiếu nại (bước tiếp nhận thẩm định của Logistics Manager).
