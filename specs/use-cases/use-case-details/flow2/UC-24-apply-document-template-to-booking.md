---
id: UC-24
links:
  depends_on:
    - ref: BR-003
      why: "Vai trò được phép xem hoặc sửa dữ liệu"
    - ref: BR-048
      why: "Vòng đời MAIN và EXTRA của hồ sơ pháp lý"
    - ref: ENT-Booking
      why: "Chủ sở hữu và tuyến của yêu cầu vận chuyển"
    - ref: ENT-Transport
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: ENT-DossierTemplate
      why: "Trạng thái và tiêu chí bộ mẫu hồ sơ"
    - ref: ENT-DossierTemplateItem
      why: "Các mục giấy tờ gắn vào bộ mẫu"
    - ref: ENT-ComplianceDossier
      why: "Trạng thái và loại hồ sơ pháp lý"
    - ref: ENT-DossierRequirement
      why: "Trạng thái từng mục giấy tờ trong hồ sơ"
    - ref: ENT-BookingHorse
      why: "Danh sách ngựa của Booking để nhân bản"
    - ref: API-F2-KHOI-TAO-COMPLIANCEDOSSIER-TU-TEMPLATE
      why: "D1/D2 khởi tạo hồ sơ từ mẫu"
    - ref: API-F2-DOSSIERTEMPLATE
      why: "T1 gợi ý bộ mẫu theo tuyến Booking"
    - ref: UC-23
      why: "Áp dụng bộ mẫu đã tạo và kích hoạt"
---
# UC-24: Khởi tạo hồ sơ chuyến đi từ bộ mẫu (Apply Dossier Template to Transport)

## Metadata

- **Story**: Là Transport Specialist, tôi muốn lựa chọn một bộ hồ sơ mẫu (`DossierTemplate`) phù hợp để khởi tạo Hồ sơ Pháp lý chính thức (`ComplianceDossier`) cho một chuyến vận chuyển (`Transport`) đã được phân công, đồng thời hệ thống tự động sinh ra danh sách các mục giấy tờ (`DossierRequirement`) cần chuẩn bị.
- **Context**: Sau khi Booking được duyệt, hệ thống tự động sinh ra một `Transport`. LM lập Transport Plan và khi khách hàng thanh toán đặt cọc (`DEPOSIT PAID`), LM phân công Transport Specialist (TS) và Route Coordinator (RC). Từ danh sách công việc (UC-42), TS xem chi tiết Booking và Transport Plan (thông tin khách hàng, số lượng ngựa, điểm đi, điểm đến, yêu cầu đặc biệt, planned start/end at, planning note, estimated_duration_minutes, estimated_distance_km). Từ đó, TS tự tìm kiếm và chọn một `DossierTemplate` phù hợp để khởi tạo hồ sơ chính (`dossier_type = MAIN`, theo BR-048). Hệ thống tự động sinh danh sách giấy tờ bắt buộc/tùy chọn theo template (Hộ chiếu ngựa, Giấy chứng nhận sức khỏe, ATA Carnet, v.v.). Mỗi chuyến vận chuyển (`Transport`) có tối đa 1 hồ sơ `MAIN` và 1 hồ sơ `EXTRA` (ràng buộc CSDL V9 `(transport_id, dossier_type) [unique]`).
- **Sprint**: 2
- **Priority**: Must
- **Status**: Todo
- **Creator**: <MEMBER_1>
- **Assignee**:
  - Backend: <MEMBER_2>
  - QA: Đội ngũ QA SWP391

## Conditions

### Preconditions

- Khách hàng đã thanh toán cọc và LM đã phân công Transport Specialist.
- Transport Specialist đang xem trang Chi tiết chuyến vận chuyển (Transport / Transport Plan) được phân công.
- Có ít nhất một `DossierTemplate` đang ở trạng thái Đang hoạt động trên hệ thống.

### Trigger

- Transport Specialist chọn "Khởi tạo Hồ sơ Pháp lý từ Bộ mẫu" cho một chuyến vận chuyển (`Transport`) cụ thể.

## Flow

### Main Flow: Khởi tạo Hồ sơ Pháp lý và tự động sinh các mục giấy tờ

1. Transport Specialist truy cập màn hình Hồ sơ Pháp lý của đơn vận chuyển đã duyệt.
2. Transport Specialist chọn "Áp dụng Bộ mẫu hồ sơ".
3. Hệ thống tự động phân tích tuyến đường của Booking (`originCountry` và `destinationCountry`), gọi API gợi ý `GET /api/v1/dossier-templates?bookingId={id}&sortBy=recommendation:desc` và hiển thị danh sách template được xếp hạng theo 4 nhóm phù hợp:
   - **Nhóm 1**: Mọi yêu cầu có nước đều nằm trên tuyến và khớp **cả hai** đầu tuyến (ví dụ: tuyến Pháp sang Anh khớp `EU` và `GB`).
   - **Nhóm 2**: Mọi yêu cầu có nước đều nằm trên tuyến và khớp **một** đầu tuyến.
   - **Nhóm 3**: Chỉ gồm các yêu cầu dùng chung (`country = null`).
   - **Nhóm 4**: Có yêu cầu của quốc gia nằm **ngoài tuyến** hoặc không khớp quốc gia nào (không bao giờ được gợi ý nhưng vẫn hiển thị ở cuối danh sách kèm lý do cảnh báo).
   - Template đứng đầu nhóm 1 hoặc 2 được gắn nhãn nổi bật **"Recommended"** (`isRecommended = true`) kèm lý do rõ ràng (`recommendationReason`) và nhãn nước khớp (`matchedCountries[]`, ví dụ: `["EU", "GB"]`).
4. Transport Specialist chọn một `DossierTemplate` gợi ý (hoặc chọn template khác từ danh sách).
5. Hệ thống hiển thị danh sách các mục giấy tờ trong bộ mẫu lên màn hình xem trước (preview). Transport Specialist có thể:
   - Giữ lại các mục giấy tờ bằng danh sách `selectedTemplateItemIds`.
   - Hoặc chỉnh sửa, bổ sung các yêu cầu ngoài template bằng danh sách `items[]` (`[{ complianceRequirementId, isMandatory, appliesPerHorse, instruction }]`). Nếu gửi cả hai, hệ thống ưu tiên áp dụng `items[]`.
6. Transport Specialist chọn "Xác nhận & Khởi tạo Hồ sơ".
7. Hệ thống tiến hành xử lý trong cùng một giao dịch (API D2: `POST /api/v1/transports/{transportId}/compliance-dossier`):
   - Tạo mới `ComplianceDossier` cho chuyến đi với mã tự động sinh duy nhất (ví dụ: `CD-20260925-7731`) và đặt loại hồ sơ `dossier_type = MAIN` (BR-048).
   - Với mỗi mục yêu cầu được xác định:
     - **Nếu quy định áp dụng riêng từng con ngựa (`appliesPerHorse = true`)**: Hệ thống tự động nhân bản thành các `DossierRequirement` riêng biệt cho từng con ngựa trong `BookingHorse` (ví dụ: Chuyến đi 3 con ngựa × 2 mục giấy tờ riêng = 6 mục yêu cầu riêng).
     - **Nếu quy định áp dụng chung cả chuyến đi (`appliesPerHorse = false`)**: Hệ thống tạo 1 `DossierRequirement` duy nhất cho toàn bộ chuyến xe (`horseId = null`).
   - Nếu loại giấy tờ có yêu cầu về thời hạn hiệu lực, hệ thống tự động tính toán hạn chót hiệu lực cho từng mục giấy tờ dựa trên quy định số ngày hiệu lực tiêu chuẩn.
8. Hệ thống khởi tạo `ComplianceDossier` ở trạng thái bản nháp (`DRAFT` — ẩn với Customer để TS rà soát/bổ sung thêm mục nếu cần). Hồ sơ chỉ chuyển sang đang chuẩn bị (`IN_PREPARATION`) và `RoutePlan.status` chuyển từ `DRAFT` sang `CONFIRMED` sau khi Transport Specialist thẩm định tính khả thi pháp lý của `RoutePlan` qua Flow 3 (`RP7`, theo BR-041).
9. Hệ thống hiển thị thông báo thành công: "Bộ hồ sơ pháp lý chính (MAIN) đã được khởi tạo ở trạng thái Nháp (DRAFT). Vui lòng thẩm định pháp lý Route Plan để mở quyền nộp giấy tờ cho Khách hàng." (Thông báo nhắc Customer nộp giấy tờ sẽ được gửi qua Email + Web Notification ngay khi RP7 hoàn tất chuyển `IN_PREPARATION`).

### Alternative Flow

#### ALT-01: Khởi tạo Hồ sơ Pháp lý thủ công / tùy biến không qua bộ mẫu

1. Tại bước 3, Transport Specialist chọn "Khởi tạo tùy biến không dùng bộ mẫu" (Custom mode).
2. Transport Specialist tự chọn các loại giấy tờ từ Danh mục Yêu cầu Pháp lý (`ComplianceRequirement`), thiết lập `isMandatory`, `appliesPerHorse` (áp dụng theo ngựa hoặc chung chuyến đi) và `instruction`.
3. Hệ thống gửi mảng `items[]` lên API D2 mà không kèm `dossierTemplateId`. Hệ thống tạo `ComplianceDossier` loại `MAIN` và tự động nhân bản các `DossierRequirement` theo danh sách ngựa của booking.

### Exception Flow

#### EXC-01: Chưa đủ điều kiện khởi tạo hồ sơ

1. Transport Specialist cố gắng khởi tạo hồ sơ cho đơn vận chuyển chưa hoàn tất thanh toán cọc hoặc chưa được LM phân công chính thức.
2. Hệ thống chặn thao tác và thông báo: "Chỉ có thể khởi tạo Hồ sơ Pháp lý sau khi Khách hàng đã thanh toán cọc và bạn được phân công phụ trách."

#### EXC-02: Hồ sơ Pháp lý chính (MAIN) đã tồn tại cho đơn vận chuyển này

1. Transport Specialist cố gắng bấm khởi tạo lại hồ sơ chính cho đơn vận chuyển đã có sẵn `ComplianceDossier` loại `MAIN`.
2. Hệ thống chặn thao tác và thông báo: "Đơn vận chuyển này đã có Bộ hồ sơ pháp lý chính (MAIN). Vui lòng quản lý từng mục giấy tờ trực tiếp trên hồ sơ hiện có." (Ràng buộc duy nhất phức hợp `(transport_id, dossier_type)`).

#### EXC-03: Đơn vận chuyển bị hủy qua quy trình đàm phán / hotline CS (B12)

1. Trong quá trình khởi tạo hoặc sau khi vừa khởi tạo hồ sơ, đơn vận chuyển đã duyệt (`APPROVED`) được Logistics Manager hủy theo đàm phán/hotline (`CANCELLED`, UC-12 ALT-02).
2. Hệ thống tự động đồng bộ trạng thái (D2I):
   - `ComplianceDossier` (`MAIN` và `EXTRA` nếu có) tự động chuyển sang trạng thái đã đóng (`CLOSED`), lưu lý do hủy (`closedAt`, `reason`), hủy các `DocumentRequest` đang `OPEN` sang `CANCELLED`, và khóa vĩnh viễn mọi thao tác ghi của Customer và Transport Specialist qua cơ chế write guard (không xóa mềm `DossierRequirement`). *(Ghi chú: Hệ thống không sử dụng trạng thái `DRAFT` trên Booking).*
3. Hệ thống gửi thông báo (Email + Web Notification) và cảnh báo real-time cho Transport Specialist: "Trạng thái Đơn vận chuyển liên quan đã thay đổi. Hồ sơ pháp lý đã được tự động đồng bộ."

## Acceptance Criteria

#### AC-001: Khởi tạo Hồ sơ Pháp lý và tự động nhân bản theo ngựa thành công

- **Given**: Đơn vận chuyển đã duyệt có 2 con ngựa đua.
- **When**: Transport Specialist áp dụng bộ mẫu chứa 2 mục áp dụng theo ngựa và 1 mục áp dụng chung cả chuyến.
- **Then**: Hệ thống tạo thành công 1 `ComplianceDossier` bao gồm 5 `DossierRequirement` thực tế (4 mục riêng cho 2 con ngựa + 1 mục chung cho chuyến đi).

#### AC-002: Đơn vận chuyển chưa duyệt không được tạo hồ sơ

- **Given**: Đơn vận chuyển chưa được duyệt thành công.
- **When**: Transport Specialist gọi chức năng khởi tạo hồ sơ.
- **Then**: Hệ thống từ chối và báo lỗi đơn vận chuyển chưa đạt điều kiện phê duyệt.

#### AC-003: Đồng bộ khi đơn vận chuyển bị hủy

- **Given**: `ComplianceDossier` đã được khởi tạo thành công.
- **When**: Đơn vận chuyển bị hủy trên hệ thống do yêu cầu hotline.
- **Then**: Hệ thống tự động đóng `ComplianceDossier`, khóa các chức năng nộp giấy tờ và ghi nhận lịch sử hệ thống.

## References

### TDDs

- TDD-002: Kiến trúc Quản lý Hồ sơ Pháp lý & Kiểm dịch (Legal & Document Management Architecture)

### Rules

- BR-016: Quy định mã định danh tự động
- BR-020: Quy định xử lý đơn vận chuyển sau phê duyệt
- BR-032: Xử lý giấy tờ pháp lý

## Non-Functional

- Performance: Thời gian sinh `ComplianceDossier` và danh sách giấy tờ cho 10 con ngựa dưới 2.5 giây.
- Accuracy: Đảm bảo tính toán chính xác số lượng mục giấy tờ tương ứng với số ngựa trong đơn vận chuyển.

## Out of Scope

- Tự động lấy các tệp tin cũ của khách hàng từ các chuyến đi trước để gắn vào hồ sơ mới.


