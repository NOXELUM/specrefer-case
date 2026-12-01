# Kết quả kiểm thử E2E (chạy local, giao diện + API)

> Ngày chạy: 2026-10-16, hai lượt. Lượt 1: quét giao diện và luồng thanh toán. **Lượt 2 (test lại từ đầu, DB mới)**: thêm merchant SePay sandbox thật, đặt booking qua form, email qua outbox, nộp bằng chứng, đổi lộ trình khẩn cấp. Mọi mục dưới đây đã **chạy thật**, không phải suy luận từ code.
> Danh sách edge case suy luận từ code nằm ở file `E2E_EdgeCaseSystem.md`.
> **Ghi chú phạm vi:** luồng Driver và Escort (màn hình, quyền đọc hồ sơ, nộp bằng chứng) **chưa được code**, nên được tách riêng ở mục 3, không tính là lỗi.

## 1. Môi trường và phạm vi

| Mục | Giá trị |
|---|---|
| BE | Bản build từ thư mục `pegaxus-be` (nhánh đang checkout), chạy `http://localhost:5100` |
| FE | Nhánh `dev` (commit `5346b02`), chạy `http://localhost:5173`, tắt toàn bộ mock |
| DB, Redis | Postgres 16 và Redis 7 riêng trong Docker, dữ liệu seed mặc định |
| SePay | Lượt 1: `sandbox` với khóa giả. **Lượt 2: merchant sandbox thật của SePay** (không có tiền thật; IPN không về được BE local vì chưa dựng đường hầm công khai) |
| Email, Cloudinary | Cấu hình giả: email không gửi đi, tải file không dùng được |
| Công cụ | Trình duyệt Chromium thật (Playwright, hiện cửa sổ) cho giao diện; gọi API để dựng dữ liệu |

**Đã kiểm thử:** đăng nhập và phân quyền 6 role, booking có sẵn, kế hoạch vận chuyển, hóa đơn cọc và phụ phí, thanh toán online đến bước POST tới SePay, webhook (giả lập bằng khóa local), tuyến và route plan, thẩm định pháp lý, phân công nhân sự, quét 36 màn hình theo role.

**Luồng đã dựng:** booking `REQ-20261010-DEMO-0005` (đã duyệt, có sẵn trong seed) → tạo kế hoạch vận chuyển → hóa đơn cọc → ghi nhận thanh toán → gán TS và FC → tạo xe và 3 tuyến → route plan → TS xác nhận → LM gán Driver và Escort.

## 2. Lỗi tìm thấy

| # | Lỗi | Thuộc | Mức |
|---|---|---|---|
| L1 | RC không mở được trang tạo Route Plan | FE (chính) + BE | Nặng |
| L2 | Không có cách bắt đầu hoặc kết thúc chuyến đi | BE (thiếu tính năng), FE | Nặng |
| L3 | Hóa đơn VND có số lẻ: khách thấy "Pay now" nhưng bấm ra lỗi | BE + FE | Trung bình |
| L4 | LM không hủy được hóa đơn sau khi khách mở cổng thanh toán | BE | Trung bình |
| L5 | Biên lai thừa vẫn `PENDING` sau khi hóa đơn đã `PAID` | BE | Nhẹ |
| L6 | Route Builder không hướng dẫn khi chưa có tuyến mẫu | FE (+ dữ liệu seed) | Nhẹ |
| L7 | Danh sách booking của khách chỉ hiện mã quốc gia | FE | Nhẹ |
| L8 | Nhãn "MANAGER" trên thanh tiêu đề hiện cho cả FC | FE | Nhẹ |

---

### L1. RC không mở được trang tạo Route Plan

| | |
|---|---|
| **Lỗi gì** | Trang `/admin/route-plans/new/{transportPlanId}` chỉ hiện một dòng chữ đỏ: *"The Transport Plan origin/destination could not be matched to valid map locations."*, không có nút hay hướng dẫn tiếp |
| **Tái hiện** | 1. LM tạo kế hoạch vận chuyển (`POST /api/v1/bookings/{bookingId}/transport-plans`) như FE hiện tại gửi. 2. FC mở trang tạo Route Plan |
| **Vì sao đáng lo** | Chặn hoàn toàn bước lập lộ trình: RC không thể tạo Route Plan cho bất kỳ kế hoạch nào mới |
| **Nguyên nhân** | Trang này cần biết điểm đi và điểm đến trên bản đồ. Nó lấy theo `originLocationId` và `destinationLocationId` của kế hoạch, nếu trống thì thử khớp địa chỉ text của booking với `Location.address` (không bao giờ khớp: booking ghi "Haras de Chantilly, Paris"). BE vừa thêm hai cột này (migration `AddTransportPlanLocations`) ở dạng **tùy chọn**, còn FE tạo kế hoạch **không gửi** hai trường này |
| **Thuộc** | **FE** là chính: form tạo kế hoạch thiếu ô chọn địa điểm. **BE** góp phần: cho phép tạo kế hoạch không có địa điểm, nên kế hoạch thiếu dữ liệu vẫn qua được |
| **Solution** | **FE:** thêm hai ô chọn địa điểm (điểm đi, điểm đến) ở form tạo và sửa kế hoạch, gửi `originLocationId` và `destinationLocationId`. **BE:** bắt buộc hai trường khi tạo kế hoạch (hoặc ít nhất trả lỗi rõ ràng như `TRANSPORT_PLAN_LOCATIONS_REQUIRED` khi RC mở trang). **Tạm thời cho dữ liệu cũ:** `PUT /api/v1/transport-plans/{id}` gán hai ID địa điểm (đã thử, trang mở được) |

### L2. Không có cách bắt đầu hoặc kết thúc chuyến đi

| | |
|---|---|
| **Lỗi gì** | `Transport` chỉ đi tới `READY`, không có cách nào chuyển sang `IN_TRANSIT` hay `COMPLETED` |
| **Tái hiện** | Đọc `swagger.json` của BE: 116 đường dẫn, không có đường dẫn nào để bắt đầu chuyến, hoàn thành chuyến hoặc nhận vị trí GPS. Dựng đủ chuỗi (kế hoạch `APPROVED`, route plan `CONFIRMED`, Driver và Escort đã gán) thì `Transport` dừng ở `READY`. Gọi `POST /api/v1/route-plans/{id}/change-request` trả `409 TRANSPORT_NOT_IN_TRANSIT` |
| **Vì sao đáng lo** | Mọi thứ sau khi xuất phát không có đường vào: đổi lộ trình khẩn cấp, hóa đơn cuối (`FINAL`, cần chuyến `COMPLETED`), bồi thường, hoàn tất chuyến, khóa nhân sự sau xuất phát |
| **Nguyên nhân** | Chức năng theo dõi hành trình (Flow 4: cập nhật trạng thái, GPS) chưa được lập trình. Không có đoạn mã nào gán `IN_TRANSIT` hoặc `COMPLETED` |
| **Thuộc** | **BE** (thiếu chức năng) và **FE** (thiếu màn hình) |
| **Solution** | Chốt một cách chuyển trạng thái: (a) GPS: tín hiệu đầu tiên rời điểm xuất phát đặt `IN_TRANSIT`, đến chặng cuối đặt `COMPLETED`; hoặc (b) tạm thời hai nút "Bắt đầu chuyến", "Hoàn thành chuyến" cho LM/FC kèm API tương ứng. Làm xong thì các luồng ở cột "Vì sao đáng lo" mới dùng được |

### L3. Hóa đơn VND có số lẻ, khách thấy "Pay now" nhưng bấm ra lỗi

| | |
|---|---|
| **Lỗi gì** | Bấm "Pay now" trả `422 UNSUPPORTED_PAYMENT_AMOUNT` ("SePay requires a positive whole VND amount") |
| **Tái hiện** | LM tạo hóa đơn cọc VND một dòng 100.001. Thuế 20% ra 20.000,2, tổng 120.001,2. Phát hành xong, khách mở hóa đơn: có nút "Pay now", bấm thì `422` |
| **Vì sao đáng lo** | Khách không trả online được hóa đơn đã phát hành, và hóa đơn đã phát hành thì không sửa được (phải hủy rồi tạo lại) |
| **Nguyên nhân** | Hai chỗ: (1) BE tính thuế `round(subtotal × 0.20, 2)` nên tổng có thể có phần thập phân, trong khi SePay chỉ nhận VND nguyên. (2) BE trả hành động `PAY_NOW` mà không kiểm tra hóa đơn có thanh toán được không (số lẻ, hoặc tiền tệ không phải VND) |
| **Thuộc** | **BE** (tính tiền, danh sách hành động) và **FE** (hiển thị nút theo `availableActions`) |
| **Solution** | **BE:** làm tròn về số nguyên cho hóa đơn VND (thành tiền từng dòng, thuế, tổng); chỉ trả `PAY_NOW` khi hóa đơn thanh toán online được. **FE:** không cần sửa nếu BE trả đúng `availableActions` |

### L4. LM không hủy được hóa đơn sau khi khách mở cổng thanh toán

| | |
|---|---|
| **Lỗi gì** | `POST /api/v1/invoices/{id}/cancel` trả `409 PAYMENT_IN_PROGRESS` |
| **Tái hiện** | Khách bấm "Pay now" (một hoặc hai lần) rồi đóng tab. LM bấm hủy hóa đơn |
| **Vì sao đáng lo** | Hóa đơn nhập sai không hủy được, cho tới khi khách trả hoặc LM ghi nhận thanh toán tay |
| **Nguyên nhân** | Biên lai `PENDING` không có thời hạn hết hạn, và việc hủy bị chặn khi còn biên lai `PENDING`. Hệ thống không có tác vụ nền nào làm hết hạn biên lai |
| **Thuộc** | **BE** |
| **Solution** | Cho biên lai `PENDING` hết hạn sau một khoảng thời gian (ví dụ 30 phút, chuyển `FAILED`), hoặc cho LM hủy kèm đánh dấu biên lai chờ là `FAILED`. Nếu khách trả muộn thì luồng "đối soát" đã có sẽ báo LM |

### L5. Biên lai thừa vẫn `PENDING` sau khi hóa đơn đã `PAID`

| | |
|---|---|
| **Lỗi gì** | Hóa đơn `PAID`, biên lai đã trả `CONFIRMED`, nhưng biên lai còn lại vẫn `PENDING` |
| **Tái hiện** | Bấm "Pay now" hai lần, trả bằng biên lai cũ (webhook), rồi xem danh sách biên lai của hóa đơn |
| **Vì sao đáng lo** | Danh sách biên lai hiện một mục "đang chờ" cho hóa đơn đã đóng, gây nhầm khi đối soát. Nếu khách trả tiếp theo biên lai này, hệ thống ghi nhận và báo LM đối soát (đã kiểm chứng chạy đúng) |
| **Nguyên nhân** | Khi hóa đơn chuyển `PAID`, hệ thống không đóng các biên lai `PENDING` khác của cùng hóa đơn |
| **Thuộc** | **BE** |
| **Solution** | Khi xác nhận một biên lai, đặt các biên lai `PENDING` còn lại của hóa đơn sang `FAILED` trong cùng transaction |

### L6. Route Builder không hướng dẫn khi chưa có tuyến mẫu

| | |
|---|---|
| **Lỗi gì** | Bấm "+ Add Segment" chỉ hiện "No saved Route found." |
| **Tái hiện** | Với DB seed mặc định, mở Route Builder rồi bấm "+ Add Segment" |
| **Vì sao đáng lo** | FC không biết phải làm gì tiếp, vì cần tạo tuyến ở "Map Assets" trước |
| **Nguyên nhân** | Dữ liệu seed không có tuyến, xe hay nhà cung cấp nào, và màn hình không nói thiếu gì cả |
| **Thuộc** | **FE** (thiếu hướng dẫn) và dữ liệu seed |
| **Solution** | **FE:** thêm gợi ý kèm liên kết sang "Map Assets" khi danh sách tuyến trống. **Seed:** bổ sung vài tuyến, xe mẫu để môi trường mới chạy được ngay |

### L7. Danh sách booking của khách chỉ hiện mã quốc gia

| | |
|---|---|
| **Lỗi gì** | Cột "Pickup → Destination" hiện `FR → GB` |
| **Tái hiện** | Đăng nhập khách, mở `/bookings` |
| **Vì sao đáng lo** | Khách có nhiều booking cùng tuyến quốc gia khó phân biệt; booking có địa chỉ "Haras de Chantilly, Paris" → "Newmarket Stables, London" nhưng không hiện |
| **Nguyên nhân** | FE chỉ hiển thị mã quốc gia trong cột này |
| **Thuộc** | **FE** |
| **Solution** | Hiện thành phố hoặc địa chỉ rút gọn kèm mã quốc gia |

### L8. Nhãn "MANAGER" cho FC

| | |
|---|---|
| **Lỗi gì** | Thanh tiêu đề hiện chữ "MANAGER" khi đăng nhập bằng FC |
| **Tái hiện** | Đăng nhập FC, mở trang Route Builder |
| **Vì sao đáng lo** | Nhãn sai vai trò, gây hiểu nhầm về quyền |
| **Nguyên nhân** | Nhãn đang cố định theo layout quản trị, không lấy theo vai trò |
| **Thuộc** | **FE** |
| **Solution** | Hiện đúng tên vai trò của người dùng |

---

## 2B. Lỗi tìm thấy ở lượt 2 (test lại từ đầu)

| # | Lỗi | Thuộc | Mức |
|---|---|---|---|
| L9 | Form đặt booking không có Vương quốc Anh, và BE từ chối mọi tuyến EU ↔ UK | FE + BE (cần xác nhận nghiệp vụ) | Nặng |
| L10 | Không thể ghi kết quả kiểm dịch "Failed": luôn lỗi 500, hoặc bị chặn bởi quy tắc chip | BE | Nặng |
| L11 | BACKUP route plan rơi vào ngõ cụt: tạo trùng xe bị chặn, tạo không xe thì không kích hoạt được và không sửa, không hủy được | BE | Nặng |
| L12 | Bằng chứng kiểm dịch đã bị từ chối vẫn chốt được `PASSED` | BE | Trung bình |
| L13 | Tạo RETURN yêu cầu kế hoạch `APPROVED`, mâu thuẫn với trạng thái `IN_PROGRESS` khi đã xuất phát | BE (tiềm ẩn) | Trung bình |
| L14 | Sau khi quay về từ cổng thanh toán, hóa đơn vẫn `ISSUED` và nút "Pay now" vẫn còn | FE (+ BE) | Trung bình |
| L15 | Nộp bằng chứng khi kho lưu file lỗi trả `500 SYSTEM_ERROR` chung | BE | Nhẹ |
| L16 | Lộ trình hiệu lực sau khi đổi có số thứ tự chặng trùng (1, 2, 1, 2) | BE (response) + FE | Nhẹ |
| L17 | Gửi trùng yêu cầu kích hoạt BACKUP vẫn được chấp nhận | BE | Nhẹ |

### L9. Form đặt booking không có Vương quốc Anh, và BE từ chối mọi tuyến EU ↔ UK

| | |
|---|---|
| **Lỗi gì** | Danh sách quốc gia của form chỉ có 27 nước EU, không có United Kingdom. Gọi API `POST /api/v1/bookings` với `France → United Kingdom` trả `400 VALIDATION_ERROR` ("The request data is invalid"), `France → Germany` trả `201`, `United Kingdom → United Kingdom` trả `201` |
| **Tái hiện** | Mở `/bookings/new`, mở ô chọn quốc gia: không có UK. Hoặc gọi API như trên |
| **Vì sao đáng lo** | Tuyến EU ↔ UK là lõi nghiệp vụ (cửa khẩu Eurotunnel, giấy tờ EU/UK, toàn bộ dữ liệu seed `FR → GB`), nhưng khách không thể đặt. Booking seed `FR → GB` cũng không thể tạo lại bằng API |
| **Nguyên nhân** | BE: `CountryUtils.ValidateRoute` chỉ chấp nhận EU ↔ EU, hoặc hai đầu cùng là UK. FE: `EU_COUNTRIES` chỉ liệt kê nước EU nên UK nội địa cũng không chọn được. Thông báo lỗi trả về chung chung |
| **Thuộc** | **BE** (quy tắc) và **FE** (danh sách). **Cần xác nhận nghiệp vụ** trước khi sửa |
| **Solution** | Nếu EU ↔ UK được phép: BE chấp nhận EU hoặc UK ở cả hai đầu, FE thêm UK vào danh sách, và hiện thông báo lỗi cụ thể. Nếu không được phép: sửa dữ liệu seed và tài liệu cho khớp |

### L10. Không thể ghi kết quả kiểm dịch "Failed"

| | |
|---|---|
| **Lỗi gì** | TS chốt kết quả kiểm dịch là `FAILED` thì: (a) có chip không khớp: `400 MICROCHIP_CHECK_INCOMPLETE`; (b) chip khớp hết: `500 SYSTEM_ERROR`, log ghi `NullReferenceException` trong `FinalizeQuarantineProofAsync` |
| **Tái hiện** | Chèn một bản ghi `QuarantineProof` đang chờ xác minh, rồi gọi `PATCH /api/v1/quarantine-proofs/{id}/finalize` (multipart) với `action=FINALIZE`, `status=FAILED` và danh sách chip như (a) hoặc (b) |
| **Vì sao đáng lo** | Kết quả "không đạt" của cửa khẩu là bản ghi quan trọng nhất của hồ sơ kiểm dịch, và hệ thống không thể lưu nó. Trạng thái `PASSED` và `PASSED_WITH_CONDITIONS` thì lưu được |
| **Nguyên nhân** | (a) Quy tắc yêu cầu **toàn bộ** chip khớp, áp dụng cho mọi kết quả kể cả `FAILED`. (b) Truy vấn tải bằng chứng không `Include` khách hàng, nhưng nhánh `FAILED` gọi `Booking.Customer.AccountId` để thông báo cho khách, nên `Customer` là `null`. (Thông quan không bị vì truy vấn có `Include` khách hàng) |
| **Thuộc** | **BE** |
| **Solution** | Thêm `ThenInclude(Customer)` vào truy vấn finalize kiểm dịch; chỉ đòi chip khớp khi kết quả là `PASSED` hoặc `PASSED_WITH_CONDITIONS`, với `FAILED` cho ghi nhận chip không khớp kèm ghi chú; thêm test cho nhánh `FAILED` |

### L11. BACKUP route plan rơi vào ngõ cụt

| | |
|---|---|
| **Lỗi gì** | Ba bước đều bị chặn: (1) tạo BACKUP dùng **cùng xe** với PRIMARY: `409 VEHICLE_SCHEDULE_CONFLICT`; (2) tạo BACKUP **không xe**: được, TS xác nhận được `CONFIRMED`, nhưng khi LM duyệt kích hoạt (EC2) trả `422 VEHICLE_CAPACITY_EXCEEDED`; (3) sau khi `CONFIRMED` không sửa được (`409 ROUTE_LOCKED`) và không hủy được (`409 INVALID_ROUTE_PLAN_STATUS`) |
| **Tái hiện** | Chạy lần lượt: tạo BACKUP cùng xe; tạo BACKUP không xe, TS xác nhận; đưa chuyến sang `IN_TRANSIT` (SQL), FC gọi EC1, LM gọi EC2; thử sửa hoặc hủy |
| **Vì sao đáng lo** | Đến lúc có sự cố thì phương án dự phòng không dùng được và không còn cách sửa, trong khi chuyến đang chạy. Cách duy nhất là chuẩn bị BACKUP với một xe thứ hai ngay từ đầu, điều này không được nói ở đâu |
| **Nguyên nhân** | Kiểm tra trùng lịch xe coi BACKUP và PRIMARY là hai kế hoạch chạy song song; kiểm tra kích hoạt lại đòi có xe đủ sức chứa; và mọi plan khác `DRAFT` đều bị khóa, kèm thông báo `ROUTE_LOCKED` sai ("Transport is currently in transit") cả khi chuyến chưa xuất phát |
| **Thuộc** | **BE** |
| **Solution** | Cho BACKUP dùng chung xe với PRIMARY (đây là phương án thay thế, không chạy song song), hoặc cho gán xe lúc kích hoạt như RETURN (EC3). Cho phép sửa hoặc hủy BACKUP `CONFIRMED` trước khi xuất phát. Sửa nội dung thông báo `ROUTE_LOCKED` |

### L12. Bằng chứng kiểm dịch đã bị từ chối vẫn chốt được `PASSED`

| | |
|---|---|
| **Lỗi gì** | `REJECT_PROOF` xong, gọi `FINALIZE` cùng bằng chứng với `status=PASSED`: `200`, bằng chứng thành `PASSED` và `isFinalized=true` |
| **Tái hiện** | PATCH `finalize` với `action=REJECT_PROOF`, rồi PATCH `finalize` với `action=FINALIZE`, `status=PASSED` |
| **Vì sao đáng lo** | Người nộp đã được báo "nộp lại bằng chứng mới", nhưng TS vẫn chốt đạt được trên bằng chứng cũ, lịch sử và thực tế mâu thuẫn |
| **Nguyên nhân** | `REJECT_PROOF` chỉ đổi `Status = Rejected`, không đặt `IsFinalized`; `FINALIZE` chỉ kiểm tra `IsFinalized` |
| **Thuộc** | **BE** |
| **Solution** | Từ chối `FINALIZE` (409) khi bằng chứng đang `Rejected`; để người nộp tạo bản mới |

### L13. Tạo RETURN yêu cầu kế hoạch `APPROVED`, mâu thuẫn với `IN_PROGRESS`

| | |
|---|---|
| **Lỗi gì** | Khi giả lập chuyến đã xuất phát và đặt kế hoạch sang `IN_PROGRESS`, FC tạo RETURN trả `409 INVALID_TRANSPORT_PLAN_STATUS` ("Route Plan requires an approved Transport Plan"). Phải đặt lại `APPROVED` mới tạo được |
| **Vì sao đáng lo** | Hiện chưa lộ ra vì chưa có code nào đặt `IN_PROGRESS` (L2). Khi L2 được làm đúng theo mô hình trạng thái, tính năng RETURN sẽ hỏng |
| **Nguyên nhân** | Điều kiện tạo route plan (kể cả RETURN) chỉ chấp nhận kế hoạch `APPROVED`; trong khi trạng thái `IN_PROGRESS` dành cho lúc chuyến đang chạy |
| **Thuộc** | **BE** (tiềm ẩn) |
| **Solution** | Cho phép tạo RETURN khi kế hoạch là `APPROVED` hoặc `IN_PROGRESS` |

### L14. Quay về từ cổng thanh toán, hóa đơn vẫn `ISSUED` và còn nút "Pay now"

| | |
|---|---|
| **Lỗi gì** | Sau khi bấm "Giả lập thanh toán" trên sandbox SePay, trình duyệt quay về đúng `/bookings/{bookingId}/invoices/{invoiceId}`, nhưng trang hóa đơn hiện trạng thái `Issued` và nút "Pay now" vẫn còn |
| **Tái hiện** | Pay now → trang sandbox → "Giả lập thanh toán" → trang hóa đơn |
| **Vì sao đáng lo** | Webhook (IPN) đến sau vài giây, và nếu khách bấm "Pay now" lần nữa sẽ sinh thêm biên lai, biên lai cũ thành `FAILED` (liên quan L4 và L5). Trong lượt này IPN không về BE local nên hóa đơn không chuyển `PAID` |
| **Nguyên nhân** | Trang hóa đơn không tự làm mới sau khi quay về, và không có trạng thái "đang xử lý thanh toán" |
| **Thuộc** | **FE** (chính), BE có thể trả thêm cờ "có biên lai đang chờ" |
| **Solution** | FE: sau khi quay về, tự làm mới trạng thái vài lần trong khoảng 30 đến 60 giây, hoặc hiện "Đang xác nhận thanh toán" và ẩn "Pay now" khi vừa có biên lai chờ gần đây |

### L15. Kho lưu file lỗi trả `500 SYSTEM_ERROR`

| | |
|---|---|
| **Lỗi gì** | Nộp bằng chứng hợp lệ khi Cloudinary không dùng được trả `500 SYSTEM_ERROR` ("A system error occurred") |
| **Nguyên nhân** | Đường tải file cũ (`UploadFileAsync`) ném `Exception` thường, không đổi sang lỗi có mã. Đường tải mới đã trả `502 FILE_STORAGE_UNAVAILABLE` |
| **Thuộc** | **BE** |
| **Solution** | Bắt lỗi của kho lưu file và trả `502 FILE_STORAGE_UNAVAILABLE` (và `504` khi quá hạn) để FE hiện thông báo phù hợp |

### L16. Lộ trình hiệu lực có số thứ tự chặng trùng

| | |
|---|---|
| **Lỗi gì** | Sau khi kích hoạt BACKUP hoặc RETURN, `GET /route-plans/{primary}` trả các chặng với `sequenceNo` là `1, 2, 1, 2` (chặng thay thế giữ số của kế hoạch riêng) |
| **Vì sao đáng lo** | Màn hình hiển thị theo số thứ tự dễ lẫn lộn hoặc ghi đè các chặng cùng số |
| **Thuộc** | **BE** (response) và **FE** (hiển thị) |
| **Solution** | Trả thêm số thứ tự hiệu lực liên tục (1 đến N) cho lộ trình đã ghép |

### L17. Gửi trùng yêu cầu kích hoạt BACKUP vẫn được chấp nhận

| | |
|---|---|
| **Lỗi gì** | FC gọi `POST /route-plans/{backupId}/change-request` hai lần liên tiếp: cả hai đều `200` |
| **Vì sao đáng lo** | LM nhận hai thông báo `URGENT` giống nhau; yêu cầu không có bản ghi nên không có chỗ phân biệt |
| **Thuộc** | **BE** |
| **Solution** | Bỏ qua hoặc báo `409` khi đã có yêu cầu đang chờ cho cùng phương án |
## 3. Phần chưa code (theo kế hoạch), không tính là lỗi

Luồng Driver và Escort **chưa được lập trình**. Những gì đã quan sát được, ghi lại để làm khi triển khai:

| Quan sát | Khi làm cần chú ý |
|---|---|
| Driver và Escort đăng nhập xong rơi vào trang mẫu của Vite ("Get started... Edit HomePage.tsx") | Thay bằng trang "Chuyến của tôi" (danh sách chuyến được gán, liên kết tới trang nộp bằng chứng) |
| Trang nộp bằng chứng của họ gọi `GET /api/v1/compliance-dossiers/{id}` và bị `403` (`ComplianceDossierViewerPolicy` chỉ có Customer, TS, LM), nên mã chuyến hiện "—" | **BE:** cấp quyền đọc (giới hạn trường) cho Driver và Escort được gán chuyến, hoặc tạo endpoint riêng cho trang này |
| Trang nộp bằng chứng hiện thanh bên của TS và nút "← Compliance Dossiers" | **FE:** layout riêng cho Driver và Escort |
| BE cho Driver hoặc Escort nộp bằng chứng kiểm dịch, FE chỉ khai báo route cho Escort | Thống nhất theo nghiệp vụ (DBML ghi Driver hoặc Escort) |

## 4. Đã kiểm chứng là chạy đúng

| Hành vi | Kết quả |
|---|---|
| Đăng nhập và guard route cho 6 role | Route bị cấm đều chuyển sang `/unauthorized` đúng |
| Tạo thanh toán online (hóa đơn tròn) | `201`, trả `paymentUrl` và `checkoutFields` đúng thứ tự, `success_url` có `{bookingId}` và `{invoiceId}` đúng route trang khách |
| FE bấm "Pay now" | Trình duyệt POST form tới `pay-sandbox.sepay.vn/v1/checkout/init` với đủ trường (merchant, operation, payment_method, order_invoice_number, order_amount, ...). SePay báo "Lỗi không xác định" vì merchant giả, đúng kỳ vọng |
| Webhook sai khóa | `400 INVALID_SIGNATURE` |
| Webhook số tiền lệch | `422 AMOUNT_MISMATCH` |
| Khách trả bằng biên lai cũ (đã `FAILED` do bấm Pay now lần hai) | Được ghi nhận: biên lai `CONFIRMED`, hóa đơn `PAID` |
| Webhook gửi lại cùng giao dịch | `200`, không đổi gì |
| Trả tiếp biên lai thừa khi hóa đơn đã `PAID` | `200`, LM nhận thông báo "Payment needs reconciliation" **một lần** |
| Cổng hủy (void) một khoản đã xác nhận | `200`, hóa đơn giữ `PAID`, LM nhận thêm thông báo đối soát |
| Hóa đơn cọc đã trả | Kế hoạch vận chuyển `DRAFT` chuyển `APPROVED` |
| Gán TS và FC khi kế hoạch chưa `APPROVED` | `422 DEPOSIT_REQUIRED` (đúng thiết kế) |
| Route plan 3 chặng qua cửa khẩu Eurotunnel, TS thẩm định, LM gán Driver và Escort | Thành công, `Transport` lên `READY` |
| FC gọi API gán nhân sự | `403` (đúng thiết kế, chỉ LM được gán) |

**Bổ sung ở lượt 2:**

| Hành vi | Kết quả |
|---|---|
| **Đặt booking qua form** (2 bước, chọn quốc gia, tỉnh, thành phố, địa chỉ, ngày khởi hành bằng lịch, chọn ngựa) | `POST /bookings` `201`, trang chi tiết hiện đúng, trạng thái `Pending` (với tuyến EU ↔ EU, xem L9 cho tuyến có UK) |
| LM duyệt booking trên giao diện | `POST /bookings/{id}/approve` `200`, xuất hiện nút "Create Transport Plan" |
| **Email qua outbox**: duyệt booking | Một dòng `OutboxMessage` gửi tới đúng khách, tiêu đề "Booking approved". Gửi thất bại vì Brevo giả, ghi `attempts=1`, trạng thái `FAILED` kèm lỗi, đúng cơ chế thử lại |
| **OTP qua outbox**: đăng ký, xác thực, quên mật khẩu, đặt lại | Mã OTP đọc được trong nội dung email; OTP sai trả `400 OTP_INVALID`; chưa xác thực thì đăng nhập `403`; gửi lại trong 60 giây trả `429 OTP_RESEND_TOO_SOON`; đặt lại mật khẩu xong đăng nhập mật khẩu mới được |
| **SePay sandbox thật**: bấm "Pay now" từ giao diện | SePay **chấp nhận form và chữ ký** (trang sandbox hiện đúng mã đơn `RCP-...`, số tiền, mã QR, ngân hàng giả lập). Chữ ký và thứ tự trường đã được SePay xác nhận |
| SePay sandbox: "Giả lập thanh toán" | Trình duyệt quay về đúng trang hóa đơn của khách (`/bookings/{bookingId}/invoices/{invoiceId}`) |
| Nộp bằng chứng kiểm dịch (kiểm tra đầu vào) | Hồ sơ chưa duyệt: `409 DOSSIER_NOT_APPROVED`; Customer: `403`; thiếu file: `400 EVIDENCE_UNCLEAR`; thiếu tên BCP: `400 VALIDATION_ERROR`; nộp thông quan trước khi kiểm dịch đạt: `409 QUARANTINE_NOT_PASSED`; Escort nộp thông quan: `403` |
| TS chốt bằng chứng kiểm dịch `PASSED`; chốt lần hai; bác sau khi chốt | `200`, rồi `409 RECORD_LOCKED`, `409 RECORD_LOCKED` |
| TS chốt bằng chứng thông quan `CLEARED`, `HELD`, `REJECTED` | Đều `200` (cần `mrnNumber` và `customsLane` dạng `GREEN_LANE`, `ORANGE_LANE`, `RED_LANE`) |
| **BACKUP** có xe riêng: EC1 (FC), EC2 (LM duyệt) | `200`, `200`; backup `ACTIVE`; Driver nhận thông báo `URGENT` "Backup route activated"; lộ trình hiệu lực gồm chặng đã đi và chặng backup |
| **RETURN** khi xe đang đứng ở trạm: tạo, LM duyệt (EC2), TS xác nhận (RP7), LM kích hoạt (EC3), FC báo tài xế (EC4) | Tất cả thành công; hồ sơ `APPROVED → DRAFT` rồi tự về `APPROVED`; Driver nhận "Begin return journey" |
| **RETURN** khi xe đã rời trạm giữa chặng | `409 SEGMENT_LOCKED` ("Only untravelled segments can be replaced"), đúng như đã nêu ở Phần A (Case 1) |
| Escort báo "bị giữ lại" (holdback) khi hồ sơ đang được mở lại cho RETURN | `409 DOSSIER_NOT_APPROVED`, đúng như đã nêu ở Phần A (Case 2) |
| Tạo kế hoạch vận chuyển **có** `originLocationId` và `destinationLocationId` | `201`, và trang tạo Route Plan mở được (xác nhận L1 chỉ do FE không gửi hai trường này) |

## 5. Trạng thái các phần kiểm thử

| # | Nội dung | Trạng thái | Ghi chú |
|---|---|---|---|
| T1 | Tạo booking qua form | **Đã làm** (lượt 2) | Chạy được với tuyến EU ↔ EU; tuyến có UK xem L9 |
| T2 | Tải tài liệu hồ sơ | **Chưa** | Cần tài khoản Cloudinary riêng cho kiểm thử: `CloudinaryOptions__CloudName`, `ApiKey`, `ApiSecret` |
| T3 | Gửi email | **Đã làm một phần** | Đã kiểm tra nội dung, người nhận, mã OTP, cơ chế thử lại qua bảng `OutboxMessage`. **Chưa** kiểm tra thư đến hộp thư thật (cần khóa Brevo, người gửi đã xác minh, hộp thư thử) |
| T4 | Đăng nhập Google | **Chưa** | Cần `Google:ClientId`, `Google:ClientSecret` và redirect `http://localhost:5100/api/v1/auth/google/callback`. Bước đăng nhập Google phải làm tay |
| T5 | SePay: form, chữ ký, trang thanh toán | **Đã làm** (lượt 2) | Sandbox chấp nhận form và chữ ký. **Chưa** kiểm tra IPN về BE: cần đường hầm công khai (ngrok hoặc cloudflared) trỏ vào BE local và cấu hình IPN URL trong dashboard sandbox. Production thật vẫn cần một giao dịch nhỏ thật |
| T6 | Nộp bằng chứng kiểm dịch và thông quan | **Đã làm ở mức API** | FE Driver và Escort chưa code. Bước tải file bằng chứng lên **chưa** kiểm tra được (cần Cloudinary, T2). Bản ghi bằng chứng để kiểm tra bước chốt được chèn bằng SQL |
| T7 | Đổi lộ trình khẩn cấp | **Đã làm ở mức API** | BACKUP và RETURN đều chạy; trạng thái đầu vào đặt bằng SQL vì chưa có chức năng xuất phát (L2) |

**Các trạng thái đã đặt bằng SQL trong DB test** (vì chưa có chức năng tương ứng):

- `Transport` sang `IN_TRANSIT`, `TransportPlan` sang `IN_PROGRESS` rồi `APPROVED` (xem L13), route plan chính sang `ACTIVE`.
- `ComplianceDossier` sang `APPROVED` (bỏ qua tải tài liệu, duyệt, nộp cơ quan).
- `RoutePlanRoute.actual_departure_at`/`actual_arrival_at` (thay GPS).
- Bản ghi `QuarantineProof` và `CustomsClearanceProof` (thay nộp bằng chứng của Driver và Escort).
- Một route plan BACKUP bị kẹt được đặt lại `DRAFT` để sửa (xem L11).

**Lưu ý giới hạn:**

- Kết quả T6 và T7 chứng minh logic của BE chạy đúng khi đã có trạng thái đầu vào, **không** chứng minh được chuỗi "xe xuất phát thật" vì chức năng đó chưa có (L2).
- Với production thật, kiểm thử sandbox đã xác nhận thứ tự trường và thuật toán ký. Vẫn cần merchant production và một giao dịch nhỏ thật để xác nhận chuyển khoản ngân hàng và IPN.