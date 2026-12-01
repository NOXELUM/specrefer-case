# Phân công công việc giao diện người dùng — Flow 6

## Mục lục

> 👉 **Muốn biết việc mới phải làm: nhảy thẳng xuống [PHẦN 2 — Nửa sau của Flow 6: khiếu nại, thu chi, báo cáo, kiểm toán (UC-63, 64, 65, 66, 73, 74, 75, 77)](#phần-2--nửa-sau-của-flow-6-khiếu-nại-thu-chi-báo-cáo-kiểm-toán-uc-63-64-65-66-73-74-75-77). Phần 1 đã làm xong, không cần đọc lại.**

| Dấu | Nghĩa |
| --- | ----- |
| ✅ | **Đã làm** — FE đã code (`features/invoice`, chạy bằng mock). Bỏ qua, không đọc lại |
| 🆕 | **Mới, chưa làm** — đọc phần này để nhận việc |

**🆕 [PHẦN 2 — Nửa sau của Flow 6: khiếu nại, thu chi, báo cáo, kiểm toán (UC-63, 64, 65, 66, 73, 74, 75, 77)](#phần-2--nửa-sau-của-flow-6-khiếu-nại-thu-chi-báo-cáo-kiểm-toán-uc-63-64-65-66-73-74-75-77)** ← bắt đầu đọc từ đây

- 🆕 [P2.1. Cách chia tổng thể](#p21-cách-chia-tổng-thể)
- 🆕 [P2.2. Uyên — Feature `claim` (UC-63, UC-64)](#p22-uyên--feature-claim-uc-63-uc-64)
- 🆕 [P2.3. Dương — Features `financial-report` và `management-report` (UC-66, UC-73, UC-74, UC-75)](#p23-dương--features-financial-report-và-management-report-uc-66-uc-73-uc-74-uc-75)
- 🆕 [P2.4. Khuyên — Feature `transport-audit` (UC-65, UC-77)](#p24-khuyên--feature-transport-audit-uc-65-uc-77)
- 🆕 [P2.5. Quy tắc tránh xung đột khi gộp mã](#p25-quy-tắc-tránh-xung-đột-khi-gộp-mã)
- 🆕 [P2.6. Quyết định chung cho cả ba người (Phần 2)](#p26-quyết-định-chung-cho-cả-ba-người-phần-2)
- 🆕 [P2.7. Thứ tự triển khai](#p27-thứ-tự-triển-khai)
- 🆕 [P2.8. Đường dẫn trang đề xuất (để chốt)](#p28-đường-dẫn-trang-đề-xuất-để-chốt)
- 🆕 [P2.9. Thẻ kỹ thuật bổ sung nên có trên board](#p29-thẻ-kỹ-thuật-bổ-sung-nên-có-trên-board)

**✅ [Tự điền dòng phí theo bảng báo giá: BE và FE đã làm, còn vài điểm mở](#tự-điền-dòng-phí-theo-bảng-báo-giá-be-đã-làm-còn-vài-điểm-mở)**

**✅ PHẦN 1 — Hóa đơn và thanh toán, UC-67 → UC-72 (đã làm, không đọc lại):**

- ✅ [⚠️ Điểm lệch cần đọc trước](#-điểm-lệch-cần-đọc-trước)
- ✅ [1. Cách chia tổng thể](#1-cách-chia-tổng-thể)
- ✅ [2. Uyên — Feature `invoice-compose` + router](#2-uyên--feature-invoice-compose--router)
- ✅ [3. Dương — Feature `invoice-view` + điểm gắn Invoices vào Transport Plans](#3-dương--feature-invoice-view--điểm-gắn-invoices-vào-transport-plans)
- ✅ [4. Khuyên — Feature `invoice-payment` + thành phần dùng chung](#4-khuyên--feature-invoice-payment--thành-phần-dùng-chung)
- ✅ [5. Quy tắc tránh xung đột khi gộp mã](#5-quy-tắc-tránh-xung-đột-khi-gộp-mã)
- ✅ [6. Thành phần dùng chung](#6-thành-phần-dùng-chung)
- ✅ [7. Thứ tự triển khai](#7-thứ-tự-triển-khai)
- ✅ [8. Thẻ kỹ thuật bổ sung nên có trên board](#8-thẻ-kỹ-thuật-bổ-sung-nên-có-trên-board)
- ✅ [9. Đồng bộ DB V10 và điểm còn mở](#9-đồng-bộ-db-v10-và-điểm-còn-mở)
- ✅ [10. Luồng hoạt động của Flow 6](#10-luồng-hoạt-động-của-flow-6)


---

## Tự điền dòng phí theo bảng báo giá: BE đã làm, còn vài điểm mở

> **Nguồn:** `Backend.Everything/clear-flow/COST_ESTIMATION_PROPOSAL.md`. BE đã cập nhật contract này ngày 23–24/10/2026 (nhánh `fix/219-align-invoice-with-flow6-contract`: Mục 4–6, R16, R28, R29, bảng lỗi) và code đã có trên BE `dev`. Ngày 26/10/2026 đã đọc code BE `origin/dev` (`InvoiceService/Quotation.cs`, `Queries.cs`, `Commands.cs`, `FinancialReportService/Build.cs`) để trả lời các câu hỏi cũ; nội dung contract hiện **khớp code**. **FE đã làm xong phần này** trên `origin/dev` (commit `17cf417`, #154): bảng dòng chỉ đọc cho `QUOTATION`/`DEPOSIT`/`FINAL`, ô `transitDays` (có debounce), `pricing`, thuế `CREDIT_NOTE` 0%, thông báo `QUOTATION_REQUIRED`, `INVOICE_SOURCE_CHANGED` (nút mở nháp ở hộp thoại phát hành). **Không còn việc FE để chia.** Lưu ý nhỏ: form quyết định chỉ đọc hay nhập tay theo `type`, chưa đọc `isLocked`; không ảnh hưởng vì một Booking chỉ có 1–9 ngựa (BR-BOOKING-02), nên ca 10 ngựa không xảy ra.

| #  | Câu hỏi | Trả lời (đã đối chiếu code BE `dev`) | Trạng thái |
| -- | ------- | ------------------------------------- | ---------- |
| 1  | `QUOTATION` bắt buộc trước `DEPOSIT`, `FINAL`? | **Có.** Không có báo giá đã phát hành (status khác `DRAFT`, `CANCELLED`) thì `409 QUOTATION_REQUIRED` (IV1, IV2, IV3). Booking cũ đã cọc mà chưa có báo giá: code **không có xử lý riêng**, LM phải lập và phát hành báo giá trước | ❓ BA chốt cách xử lý booking cũ |
| 2  | IV1 của `FINAL` có gồm dòng trừ cọc? | **Có.** Mỗi `DEPOSIT` `PAID` một dòng, `isDepositDeduction = true`, giá âm, mô tả `Deposit deduction (INV-…)` | ✅ |
| 3  | IV1 có trả tổng tiền? | **Không.** IV1 chỉ có `items`, `pricing`, `isLocked`; FE tự cộng, VAT làm tròn **nửa lên**, `CREDIT_NOTE` thuế 0. IV2/IV3 mới trả `summary` (`subtotal`, `tax`, `depositDeduction`, `grandTotal`, `taxRatePercent`) | ✅ (nếu muốn IV1 có `summary` thì xin BE thêm) |
| 4  | IV2/IV3 trả dòng đã dựng và `updatedAt` mới? | **Có**, trả hóa đơn nháp đầy đủ (`items`, `summary`, `updatedAt`). IV3 dựng lại dòng mỗi lần lưu; không gửi `transitDays` thì lấy theo ngày của Booking hoặc mặc định 2. `FINAL` có thể đổi số tiền sau khi lưu (có phát sinh mới duyệt) | ✅ |
| 5  | FS1 `suggestedItems[]` và dòng `FINAL` của IV1 | Code ghi rõ FS1 chỉ là **gợi ý**: *"the invoice itself is built from the issued quotation"*. FS1 tính theo số ngày thực tế của chuyến (làm tròn lên theo giờ), còn báo giá theo `transitDays`, nên **hai nơi có thể lệch số**. `EMERGENCY_COST` ở FS1 là một dòng gộp (`suggestedPrice = null`, `referenceAmount` = tổng đã duyệt), ở `FINAL` là mỗi yêu cầu một dòng. **Nút "Sử dụng đề xuất FINAL" chỉ mang `type = FINAL`, không mang dòng phí** (IV2 từ chối `items` của `FINAL`) | ✅ |
| 6  | Từ 10 ngựa (và 0 ngựa) | IV1 `QUOTATION`: `items = []`, `isLocked = false`, `pricing.transitDays` và `vehicleTier` là `null`. `DEPOSIT`, `FINAL` của booking đó vẫn `isLocked = true`. POST `QUOTATION` không có `items` → `422 HORSE_COUNT_UNSUPPORTED`; gửi `items` cho 1–9 ngựa → `422 INVOICE_ITEMS_GENERATED` | ✅ |
| 7  | Mã lỗi, message | `QUOTATION_REQUIRED` **409**, `PENDING_EMERGENCY_COSTS` **422**, `INVOICE_ITEMS_GENERATED` **422**, `HORSE_COUNT_UNSUPPORTED` **422**, `INVOICE_SOURCE_CHANGED` **409**. Message tiếng Anh đã có trong bảng lỗi Mục 4 và 6. Lỗi trường: `transitDays` (1–60), `note` ("Note is required when quotation lines are entered manually.") | ✅ |
| 8  | Hủy báo giá sau khi cọc `PAID` | `FINAL` lấy báo giá **đã phát hành mới nhất chưa hủy**. Hủy hết báo giá thì `FINAL` bị `QUOTATION_REQUIRED`; phát hành báo giá mới thì `FINAL` dùng dòng của báo giá mới, vẫn trừ cọc đã `PAID`. Chưa kiểm xem BE có chặn hủy báo giá khi đã có cọc không | ❓ BA có cho hủy báo giá sau cọc không |
| 9  | Điều kiện lập `QUOTATION` | Booking phải `APPROVED` (`409 INVALID_BOOKING_STATUS`), Transport khác `CANCELLED`; `DEPOSIT` khi Transport `CREATED/PLANNING/READY`; `FINAL` khi `COMPLETED`. Khớp R3 | ✅ |
| 10 | Điểm D, F, H, I, J, N và **đơn vị giá** (cước xe 1,600 VND chỉ khoảng 0,06 USD) | Giá nằm trong cấu hình `Quotation` (mặc định 1600/2400/3400…), đổi giá không cần sửa code | ❓ BA, Hank |
| 11 | Ngày phát hành | Code đã merge vào BE `dev` (commit `eda3c7f`). Chưa rõ lên môi trường nào | ❓ BE |
| 12 | Khách bấm "Thanh toán ngay" lần hai, hoặc QR cũ hết hạn: BE dùng lại biên nhận `PENDING` và gửi lại form SePay với **cùng** `order_invoice_number` = `receiptCode`. SePay có chấp nhận không, QR cũ còn dùng được không? | Code BE không lưu hạn QR và không gửi trường hết hạn. Tài liệu SePay (Create payment order API) ghi `order_invoice_number` "must be unique and not duplicated" và **không nói** gửi trùng thì sao, cũng không nói QR hết hạn sau bao lâu. Spec cũ trong repo (`SEPAY_PAYMENT_IMPLEMENTATION_SPEC.md`) ghi "không tái sử dụng PaymentCode sau khi hết hạn hoặc bị hủy" | ❓ BE thử trên sandbox SePay hoặc hỏi SePay |

**Còn mở: câu 1, 8, 10, 11, 12** (việc của BA hoặc BE). Câu 12 là rủi ro thật: nếu SePay từ chối `order_invoice_number` trùng thì lần bấm "Thanh toán ngay" thứ hai sẽ lỗi.

**Cùng đợt BE cập nhật contract 23/10 còn có hai thay đổi đã đối chiếu code** (ghi trong ghi chú "Cập nhật 23/10/2026" ở đầu file):

- `dueDate` giờ là **ngày giờ** (ISO 8601 UTC), không được ở quá khứ (R29), thay cho chỉ ngày. Job quá hạn so với thời điểm hiện tại (`DueDate < now`), chạy định kỳ (R13), báo cả Customer và LM. Điều này **thay** câu trả lời cũ "chỉ xét ngày".
- Ba thay đổi hành vi IV8, IV11, thuế `CREDIT_NOTE` 0%: BE đã làm đúng như bảng "Thay đổi ở API cũ" bên dưới.

---

# PHẦN 1 — Hóa đơn và thanh toán (UC-67 → UC-72) — ✅ ĐÃ LÀM

> ✅ **Phần này FE đã làm xong. Không cần đọc lại.** Chỉ quay lại nếu mục "Tự điền dòng phí theo bảng báo giá" ở trên có điểm mở được chốt và sửa form hóa đơn. [⬇ Nhảy xuống PHẦN 2 để nhận việc mới](#phần-2--nửa-sau-của-flow-6-khiếu-nại-thu-chi-báo-cáo-kiểm-toán-uc-63-64-65-66-73-74-75-77)
>
> **Mục tiêu:** Chia Flow 6 (UC-67 → UC-72: hóa đơn, thanh toán, hủy, lịch sử) thành ba cụm độc lập: Uyên phụ trách **lập và phát hành hóa đơn** (form tạo/sửa nháp, hộp thoại phát hành, router và điều hướng của Flow 6, tab Invoices trên Booking Details của Flow 1), Dương phụ trách **xem hóa đơn** (danh sách, trang chi tiết, lịch sử trạng thái, tab Invoices của Customer, các điểm gắn vào Transport Plans), Khuyên phụ trách **thanh toán và hủy** (ghi nhận thủ công của LM, "Thanh toán ngay" của Customer, hủy hóa đơn) **và các thành phần/hằng/kiểu dữ liệu hóa đơn dùng chung**. Mỗi người sở hữu thư mục feature riêng; điểm giao giữa các feature là component công khai có owner rõ ràng để khi merge chỉ gộp ba cụm thư mục khác nhau.
>
> **Nguồn đối chiếu:** `screen/flow6-screen-inventory.md`, UC-67 → UC-72 (`use-case/use-case-details/flow6/`), ERD V10 (`dbdiagram/racehorse_transport_physical_erd_final_v10.dbml`), `api-contract/flow6.md`, và `screen/flow3-frontend-task-assignment.md` (làm mẫu cách chia). Khi tên field/endpoint/trạng thái trong UC hoặc screen khác API contract, **FE dùng API contract**; **DB V10 là nguồn chuẩn**.

## ⚠️ Điểm lệch cần đọc trước

Đã đối chiếu UC, screen, API contract và DB V10 của Flow 6. DB V10 khớp contract (trừ ba field/enum chờ BE). Các điểm lệch bên dưới **không chặn việc bắt đầu code**; mỗi dòng có cách FE xử lý tạm. Mã `O-F6-xx`, `P-xx` là mã trong `api-contract/flow6.md`.

### A. Cần team/BA chốt (ảnh hưởng thiết kế FE)

| ID   | Điểm lệch                                                                                                                                                                                                             | Nguồn lệch                          | FE xử lý tạm                                                                                                                                                 | Ai chốt  | Mã contract |
| ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------- | ----------- |
| L-01 | Điều kiện lập hóa đơn theo trạng thái `Transport` chưa có giá trị chính thức (UC ghi nhầm là Booking); contract R3 đang suy ra                                                                                         | UC-67 vs contract R3                | FE **không tự kiểm**; chỉ hiển thị `409 INVALID_BOOKING_STATUS`/`INVALID_TRANSPORT_STATUS` từ BE                                                             | BA/PO    | O-F6-05     |
| L-02 | Cổng thanh toán chưa chốt (BE dự kiến CPay, chưa xác nhận): định dạng webhook, có nhận cả `EUR`, `VND` không                                                                                                           | UC-70                               | FE chỉ gọi IV11 rồi chuyển hướng tới `paymentUrl` BE trả về; không phụ thuộc cổng. Webhook (IV12) là việc của BE                                              | BE + BA  | P-04        |
| L-03 | `Receipt` `PENDING` chưa có quy tắc: hủy hóa đơn, ghi nhận thủ công, bấm "Thanh toán ngay" lần hai, cổng báo trễ                                                                                                       | UC-70, UC-71                        | FE xử lý `409 PAYMENT_IN_PROGRESS` ở hộp thoại hủy (mã đề xuất); mọi trạng thái `Receipt` lấy từ `receipts[]` của IV6, không tự suy                          | BA + BE  | O-F6-01     |

### B. Screen v1 còn thiếu/lệch so với contract (FE làm theo contract; nên cập nhật screen)

| Màn hình (screen §)           | Thiếu hoặc lệch                                                                                                                                                              | FE làm                                                                                         |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| §2 Invoice Detail             | Thiếu `contactPerson`, `customer.address`, `payment`, `items[].itemDate`, `summary.depositDeduction`, `summary.taxRatePercent`                                                  | Hiển thị đủ theo mẫu hóa đơn của team; `payment`, `itemDate` chỉ hiện khi khác `null` (⏳)     |
| §3 Create/Edit Invoice        | Thiếu chọn ngựa cho dòng phí (`horseId`, UC-67 bước 5 có), `payment`, `itemDate`                                                                                             | Thêm ô chọn ngựa (tùy chọn); `payment`, `itemDate` ẩn cho tới khi BE cập nhật DB                |
| §1 Invoice List               | Có nút **[+ Create Invoice]** (không có Booking đi kèm, UC-67 không có lối này)                                                                                              | **Bỏ nút** (team chốt): LM chỉ tạo hóa đơn từ Transport Plans (H2, H3) hoặc "Create another" ở chi tiết hóa đơn |
| §5B Record Payment            | Thiếu `transactionReference`                                                                                                                                                  | Thêm ô tùy chọn, tối đa 150 ký tự                                                              |
| §2 `PAY_NOW`                  | Ghi "không phải QUOTATION" (gồm cả `CREDIT_NOTE`); UC-70 chỉ cho `DEPOSIT`, `FINAL`, `SUPPLEMENTARY`                                                                         | Chỉ hiện nút khi `availableActions` có `PAY_NOW` (BE đã lọc)                                   |
| Toàn bộ                       | Screen đặt tên cột theo DB (`invoice_code`, `unit_price`…); contract dùng camelCase                                                                                          | Dùng bảng ánh xạ ở "Quyết định chung"                                                           |

### C. UC cũ hoặc tự lệch nhau (FE làm theo contract)

| UC                         | Nội dung cũ                                                                                                         | Đúng theo                                                              |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| UC-69 (luồng chi tiết, AC-001) | Customer xem khi `status != DRAFT` / "từ `ISSUED` trở lên"                                                       | Chỉ hóa đơn **đã từng phát hành** (`DRAFT` bị hủy cũng không thấy)     |
| UC-72 (Precondition)       | Customer `status >= ISSUED`                                                                                         | Như trên                                                                |
| UC-67 (BR-008, Out of Scope) | `EMERGENCY_COST` luôn bằng 0, không tính vào hóa đơn                                                              | Team chốt: LM **nhập tay** dòng `EMERGENCY_COST` khi có                |
| UC-67 (Preconditions)      | `Booking PENDING/APPROVED/PLANNING/COMPLETED`                                                                       | Đó là trạng thái `Transport` (xem L-01)                                |
| UC-71 (EXC-02, BR-004)     | `DEPENDENT_CLAIM_EXISTS`                                                                                            | Không tới được; FE không xử lý mã này                                  |
| UC-69 (AC-006)            | Câu bị cụt                                                                                                          | Hiển thị `tax` 20% và `discount` luôn 0                                |

### D. Chờ BE cập nhật DB (⏳ chưa xài được)

| Mã   | Hạng mục                                                      | FE làm tới khi BE báo                                                                           |
| ---- | ------------------------------------------------------------- | ----------------------------------------------------------------------------------------------- |
| P-01 | `payment.method` của hóa đơn (mẫu `CASH \| BANKING`) — enum mới | **Không dùng** `PaymentMethod` của `Receipt` thay thế. Ẩn ô chọn; không gửi; response trả `payment: null` |
| P-02 | `payment.qrCodeUrl`                                            | Như trên                                                                                        |
| P-03 | `items[].itemDate`                                             | Ẩn cột/ô; không gửi; response trả `null`                                                        |
| P-04 | Cổng thanh toán online                                         | Xem L-02                                                                                        |

---

### Quyết định chung cho cả ba người

- **API contract là nguồn chuẩn cho field, enum, endpoint** (`api-contract/flow6.md`). UC và screen chỉ dùng để dựng giao diện và luồng thao tác.
- **Enum dùng đúng giá trị DB V10, không tự thêm:** `invoice_type`, `invoice_status`, `invoice_item_type`, `invoice_history_type`, `payment_method` (chỉ cho `Receipt`), `receipt_status`. Tất cả nằm trong **một file do Khuyên sở hữu** (`src/shared/constants/invoice.ts`). Không ai so sánh chuỗi `"ISSUED"`, `"PAID"`… rải rác trong component.
- **Nút hành động chỉ theo `availableActions` do BE trả** (`EDIT`, `ISSUE`, `RECORD_PAYMENT`, `PAY_NOW`, `CANCEL`, `CREATE_ANOTHER`). FE không tự suy từ `status` + role. Đây không phải enum DB mà là khái niệm của API.
- **Server tính tiền, FE chỉ hiển thị:** `subtotal`, `tax`, `depositDeduction`, `grandTotal`, dòng khấu trừ cọc, `isDepositDeduction`. Riêng form nháp được hiển thị **số ước tính** (công thức R8 của contract: `tax` 20%, trừ cọc sau thuế) gắn nhãn "ước tính"; ước tính không gửi lên, sau khi lưu luôn dùng số BE trả.
- **Thuế cố định 20%, không có giảm giá:** không có ô nhập thuế hay giảm giá; `summary.discount` luôn `0`, `summary.taxRatePercent` luôn `20`.
- **Tiền tệ chỉ `EUR` và `VND`, mặc định chọn sẵn `EUR`.** Định dạng tiền theo `currency` của hóa đơn, không hard-code `VND`.
- **Không tự kiểm tra quy tắc nghiệp vụ nặng:** điều kiện lập theo loại, chống trùng cùng loại, một `FINAL` mỗi Booking, cổng Claim, thanh toán toàn phần, khóa nội dung sau phát hành. FE chỉ validate dạng dữ liệu (bắt buộc, độ dài, `quantity > 0`, `price > 0`, ngày) rồi hiển thị `errorCode`/`message`/`errors[]` từ BE.
- **Xử lý lỗi theo `errorCode`, không rẽ nhánh theo HTTP status.**
- **Chống ghi đè:** giữ `updatedAt` của lần đọc gần nhất, gửi lại thành `lastUpdatedAt` ở IV3 và IV7. Gặp `409 INVOICE_MODIFIED` thì hiển thị hộp thoại "Please reload the page" và tải lại, không tự ghi đè.
- **Customer chỉ đi vào qua Booking Details của mình:** không có menu Invoices, không có trang `/admin/invoices`. Customer chỉ **xem** và **thanh toán online**.
- **Thanh toán online:** FE chỉ chuyển hướng tới `paymentUrl`. **FE không bao giờ tự đổi trạng thái hóa đơn thành `PAID`**; chỉ webhook của cổng (IV12, việc của BE) mới đổi. Quay về từ cổng thì tải lại IV6.
- **Notification:** Flow 6 không có inbox (thuộc Flow 8). BE ghi `ActionUrl` trỏ về tab Invoices của Booking Details (`?invoiceId=`) nên route Customer phải ổn định ngay từ Giai đoạn 1.
- **Không có xuất PDF hóa đơn** trong Flow 6 (UC-69 Out of Scope).

**Ánh xạ tên UC/screen → contract:**

| UC/screen                 | Contract                                     | UC/screen              | Contract                       |
| ------------------------- | -------------------------------------------- | ---------------------- | ------------------------------ |
| `invoice_code`            | `invoiceNumber`                              | `unit_price`           | `items[].price`                |
| `total_amount` (danh sách)| `totalAmount`                                | `line_amount`          | `items[].total`                |
| `total_amount` (chi tiết) | `summary.grandTotal`                         | `item_type`            | `items[].itemType`             |
| `subtotal`                | `summary.subtotal`                           | `billing_note`         | `note`                         |
| `tax_amount`              | `summary.tax`                                | `due_date`             | `dueDate`                      |
| `discount_amount`         | `summary.discount` (luôn `0`)                | `issued_at`/`paid_at`  | `issuedAt`/`paidAt`            |
| `booking_code`            | `bookingCode`                                | `receipt_code`         | `receipts[].receiptCode`       |
| `customer_name`           | `customerName` (danh sách), `customer.name`  | `payment_method`       | `receipts[].paymentMethod`     |
| `cancellation_reason`     | `cancellationReason`                         | `transaction_reference`| `transactionReference`         |

---

## 1. Cách chia tổng thể

| Thành viên | Feature                                                    | Phạm vi dễ hiểu                                                                                                                                                         |
| ---------- | ---------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Uyên**   | `invoice-compose`                                          | UC-67, 68: form tạo/sửa hóa đơn nháp, hộp thoại phát hành; **cộng router/điều hướng của Flow 6 và tab Invoices trên Booking Details của Flow 1 (trang Uyên đã làm)**                                                                      |
| **Dương**  | `invoice-view`                                             | UC-69, 72: danh sách, trang chi tiết (khung trang), lịch sử trạng thái, component `CustomerInvoicesTab`; **cộng điểm gắn Invoices vào Transport Plans**                                  |
| **Khuyên** | `invoice-payment` + `shared/components/invoice` + hằng/kiểu | UC-70, 71: ghi nhận thanh toán của LM, "Thanh toán ngay" của Customer, hủy hóa đơn; **cộng hằng, kiểu dữ liệu và component hóa đơn dùng chung**                          |

Luồng nối giữa ba feature:

```text
Khuyên (Giai đoạn 1)
Hằng + kiểu + badge dùng chung  ──►  Uyên, Dương import
        │
        ▼
Uyên
Form tạo/sửa nháp ─► lưu (DRAFT) ─► Phát hành (ISSUED)
        │
        ▼
Dương
Danh sách ─► Chi tiết (khung) ─► nút theo availableActions
        │          ├─ EDIT / CREATE_ANOTHER ─► trang của Uyên
        │          ├─ ISSUE ─► IssueInvoiceDialog (Uyên)
        │          └─ RECORD_PAYMENT / PAY_NOW / CANCEL ─► component của Khuyên
        ▼
Khuyên
Ghi nhận thanh toán / Thanh toán ngay / Hủy ─► PAID hoặc CANCELLED ─► Dương hiển thị lịch sử
```

### Phân công theo use case để đưa lên board

| Module   | Use case | Tên use case                                   | FE phụ trách | Feature           |
| -------- | -------- | ---------------------------------------------- | ------------ | ----------------- |
| Finance  | `UC-67`  | Create Invoice (tạo và sửa nháp)               | **Uyên**     | `invoice-compose` |
| Finance  | `UC-68`  | Issue Invoice                                  | **Uyên**     | `invoice-compose` |
| Finance  | `UC-69`  | View Invoice List and Detail                   | **Dương**    | `invoice-view`    |
| Finance  | `UC-70`  | Payment and Record Payment                     | **Khuyên**   | `invoice-payment` |
| Finance  | `UC-71`  | Adjust / Cancel Invoice                        | **Khuyên**   | `invoice-payment` |
| Finance  | `UC-72`  | View Invoice Status History                    | **Dương**    | `invoice-view`    |

6 use case, mỗi người **2 use case**. Uyên nhận form hóa đơn (phức tạp nhất, nhiều validate và nhiều lối vào). Dương nhận nhiều màn hình đọc nhưng đơn giản, cộng khung trang chi tiết và điểm gắn vào trang của Flow 3. Khuyên nhận hai luồng ghi tiền/hủy ngắn và toàn bộ phần dùng chung từ Giai đoạn 1 (nên công việc tập trung ở đầu).

### Bản đồ nút Invoices trên màn hình của flow khác

Chi tiết từng điểm (thêm gì, ở đâu, ai làm, điều kiện hoàn thành) nằm ở mục 3, phần "Điểm gắn nút Invoices vào màn hình của flow khác".

| Mã | Màn hình                                  | Flow   | Ai thêm nút                | Thêm gì                                              |
| -- | ----------------------------------------- | ------ | -------------------------- | ---------------------------------------------------- |
| H1 | Sidebar quản trị                          | chung  | **Uyên**                   | Menu "Invoices" (LM)                                 |
| H2 | Danh sách Transport Plan (`SCR-F3-037`)   | Flow 3 | **Dương**                  | "View Invoices", "Create Invoice" ở cột Actions (LM) |
| H3 | Chi tiết Transport Plan (`SCR-F3-005`)    | Flow 3 | **Dương**                  | Nút "Create Invoice" + tab "Invoices" (LM)           |
| H4 | Chi tiết Booking của Customer (UC-12)     | Flow 1 | **Uyên**                   | Tab "Invoices" (Customer)                            |

### Cấu trúc thư mục đề xuất

```text
src/features/
├── invoice-compose/          # Uyên; xuất IssueInvoiceDialog
│   ├── components/
│   ├── hooks/
│   ├── pages/
│   ├── schemas.ts
│   ├── services.ts
│   └── index.ts
├── invoice-view/             # Dương; sở hữu InvoiceDetailPage (khung trang), xuất CustomerInvoicesTab, InvoicesPanel
│   └── (cùng cấu trúc)
└── invoice-payment/          # Khuyên; xuất RecordPaymentDialog, PayNowButton, CancelInvoiceDialog
    └── (cùng cấu trúc)

src/shared/                   # Khuyên sở hữu ba khu vực dưới đây; Uyên/Dương chỉ import
├── components/invoice/       # InvoiceStatusBadge, InvoiceTypeBadge, ReceiptStatusBadge, MoneyText, InvoiceItemsTable, InvoiceSummaryCard, QuotationBanner
├── constants/invoice.ts      # enum DB, nhãn, màu, availableActions, EUR/VND
└── types/invoice.ts          # Invoice, InvoiceItem, Receipt, InvoiceListItem, InvoiceSummary
```

---

## 2. Uyên — Feature `invoice-compose` + router

### Phạm vi công việc

Uyên phụ trách việc lập và phát hành hóa đơn của Logistics Manager:

1. Form tạo hóa đơn nháp cho một Booking: loại, tiền tệ, hạn thanh toán, ghi chú, danh sách dòng phí (nhập tay).
2. Hiển thị dòng khấu trừ cọc tự động (chỉ đọc) và tổng tiền ước tính.
3. Sửa hóa đơn nháp (thay toàn bộ dòng phí, chống ghi đè).
4. Hộp thoại phát hành, nội dung theo loại hóa đơn.
5. Router và thanh điều hướng của Flow 6 (menu Invoices cho LM).
6. Gắn khối "Invoices" vào trang Booking Details của Flow 1 (trang Uyên đã làm), dùng `CustomerInvoicesTab` của Dương (điểm H4, chỉ Customer thấy).

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 67: Lập hóa đơn (tạo, sửa nháp).
- Trường hợp sử dụng 68: Phát hành hóa đơn.

### Màn hình phụ trách

| Mã màn hình   | Màn hình                              | Công việc chính                                                                                                                                                                                                                                                                  |
| ------------- | ------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `SCR-F6-003`  | Tạo / sửa hóa đơn nháp (screen §3)    | Chọn `type`; `currency` (`EUR`/`VND`, chọn sẵn `EUR`); `dueDate`; `note`; bảng dòng phí (`itemType`, `description`, `quantity`, `price`, ngựa tùy chọn, `note`); dòng khấu trừ cọc chỉ đọc; tổng ước tính; "Lưu nháp" (tạo bằng IV2, sửa bằng IV3 kèm `lastUpdatedAt`)                            |
| `SCR-F6-004`  | Hộp thoại phát hành (screen §4)       | Nội dung xác nhận theo `type` (`QUOTATION`, thu tiền, `CREDIT_NOTE`); hiển thị `invoiceNumber`, `type`, `grandTotal`, `dueDate`, tên khách; gửi `lastUpdatedAt`                                                                                                                  |

### Giao diện lập trình phụ trách

| Hành động                                      | Phương thức và đường dẫn                                       | Role |
| ---------------------------------------------- | -------------------------------------------------------------- | ---- |
| IV1 Kiểm tra điều kiện, xem trước khấu trừ cọc | `GET /api/v1/bookings/{bookingId}/invoices/suggestion?type=`   | LM   |
| IV2 Tạo hóa đơn nháp                           | `POST /api/v1/bookings/{bookingId}/invoices`                   | LM   |
| IV3 Sửa hóa đơn nháp                           | `PUT /api/v1/invoices/{invoiceId}`                             | LM   |
| IV7 Phát hành                                  | `POST /api/v1/invoices/{invoiceId}/issue`                      | LM   |

Uyên còn **đọc** (hàm GET nhỏ trong `services.ts` của `invoice-compose`, không import service của feature khác): `GET /invoices/{invoiceId}` (IV6) để nạp nháp khi sửa; `GET /bookings/{bookingId}` (Flow 1 B8) để lấy danh sách ngựa của Booking cho ô chọn ngựa.

**Lấy `bookingId` ở đâu:** từ Transport Plans (Dương truyền sang, Flow 3 TP2/TP3), từ Invoice Detail nút "Create another" (`booking.bookingId` của IV6). Không có lối vào tạo hóa đơn từ danh sách hóa đơn (team chốt).

### File thuộc quyền sở hữu của Uyên

```text
src/features/invoice-compose/**
src/features/booking/pages/BookingDetailsPage.tsx   # chỉ thêm khối Invoices (H4); gắn CustomerInvoicesTab của Dương
src/app/router.tsx
src/app/route-config.ts
src/shared/components/AdminSidebar.tsx
```

Uyên là người duy nhất nối đường dẫn và thanh điều hướng của Flow 6 (tương tự Flow 2, Flow 3). Dương và Khuyên không sửa ba file trên; chỉ gửi cho Uyên tên trang, đường dẫn, role được vào và nhãn menu.

Uyên xuất công khai (Dương gắn vào trang chi tiết và các nút):

```text
src/features/invoice-compose/components/IssueInvoiceDialog.tsx      # props: invoice (id, type, status, updatedAt, ...), onIssued
```

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình.
- Form: `type` không đổi được khi sửa; `currency` chỉ `EUR`/`VND`, chọn sẵn `EUR` (nếu IV1 trả `currency` của cọc `PAID` thì chọn đúng tiền tệ đó vì `FINAL` phải trùng, BE trả `CURRENCY_MISMATCH` nếu lệch); `dueDate` không trước hôm nay; `description` ≤ 500 ký tự; `quantity > 0` (tối đa 2 số thập phân), `price > 0` (chặn trước khi gửi, BE vẫn kiểm `400 VALIDATION_ERROR`); `itemType` đủ 6 giá trị DB, kể cả `EMERGENCY_COST` (LM nhập tay, không liên kết yêu cầu chi phí khẩn cấp).
- Chọn `type` thì gọi IV1: hiển thị lỗi điều kiện ngay (`INVALID_BOOKING_STATUS`, `INVALID_TRANSPORT_STATUS`, `INVOICE_ALREADY_EXISTS`, `FINAL_INVOICE_ALREADY_EXISTS`, `UNPAID_FINAL_INVOICE`); với `FINAL` hiển thị các dòng khấu trừ cọc chỉ đọc. FE **không** tự kiểm các điều kiện này.
- Dòng khấu trừ cọc (`isDepositDeduction = true`): chỉ đọc, không xóa, không sửa, **không gửi lại** trong request.
- Tổng tiền: số ước tính gắn nhãn "ước tính"; sau khi lưu hiển thị `summary` của BE, bao gồm `depositDeduction`.
- Sửa nháp: gửi `lastUpdatedAt`; dòng có `invoiceItemId` giữ, dòng mới không có; `409 INVOICE_MODIFIED` hiển thị hộp thoại tải lại; `409 INVOICE_LOCKED` hướng người dùng quay về trang chi tiết.
- ⏳ `payment` và `itemDate`: **ẩn** cho tới khi BE cập nhật DB (P-01 → P-03), không gửi.
- `SCR-F6-004`: nội dung xác nhận đúng theo UC-68 bước 4; gửi `lastUpdatedAt`; hiển thị `EMPTY_INVOICE_ITEMS`, `INVOICE_TOTAL_NOT_POSITIVE`, `DEPOSIT_DEDUCTION_CHANGED` (hướng người dùng mở nháp và lưu lại), `INVALID_INVOICE_STATUS`, `INVOICE_MODIFIED`.
- Lưu hoặc phát hành xong thì điều hướng về trang chi tiết (Dương), dùng `availableActions` BE trả để cập nhật.
- Customer, TS, RC, Driver, Escort không vào được trang này (BE trả `403`); không hiển thị menu cho các role đó.
- H4: tab/section "Invoices" trên Booking Details chỉ hiện cho Customer chủ Booking, mở bằng `?invoiceId=`; LM không thấy; không sửa các phần khác của trang.

---

## 3. Dương — Feature `invoice-view` + điểm gắn Invoices vào Transport Plans

### Phạm vi công việc

Dương phụ trách mọi màn hình đọc hóa đơn và khung trang chi tiết:

1. Danh sách hóa đơn toàn hệ thống của LM, với tìm kiếm, bộ lọc, sắp xếp, phân trang.
2. **Khung trang chi tiết hóa đơn** dùng chung cho LM và Customer, gắn các nút/dialog của Uyên và Khuyên theo `availableActions`.
3. Tab "Lịch sử trạng thái" (UC-72).
4. Component `CustomerInvoicesTab` cho tab "Invoices" của Customer. **Uyên gắn** component này vào trang Booking Details của Flow 1 vì Uyên là người làm trang đó (điểm H4); Dương không sửa trang Flow 1.
5. Điểm gắn vào **Transport Plans** (feature của Dương ở Flow 3): "View Invoices", "Create Invoice" ở cột Actions của danh sách; nút "Create Invoice" và tab "Invoices" ở trang Transport Plan Details (điểm H2, H3).

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 69: Xem danh sách và chi tiết hóa đơn.
- Trường hợp sử dụng 72: Xem lịch sử trạng thái hóa đơn.

### Màn hình phụ trách

| Mã màn hình   | Màn hình                                                   | Công việc chính                                                                                                                                                                                                                                                                            |
| ------------- | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `SCR-F6-001`  | Danh sách hóa đơn (LM, screen §1)                          | Bảng `invoiceNumber`, `bookingCode`, `customerName`, `type`, `totalAmount` + `currency`, `status`, `dueDate`, `issuedAt`; tìm kiếm `search`; lọc `type`, `status`, `transportPlanId`, `issuedFrom/To`, `dueFrom/To`; sắp xếp; phân trang `pageSize` 20; **không có** nút tạo hóa đơn ở trang này (team chốt: LM chỉ tạo từ Transport Plans hoặc nút "Create another" ở chi tiết hóa đơn)     |
| `SCR-F6-002`  | Chi tiết hóa đơn (LM, Customer, screen §2) — **khung trang** | Thông tin chung, khách, Booking/Transport/TransportPlan (link sang Plan Details **chỉ cho LM**), bảng dòng phí, `summary`, `receipts[]`, banner `QUOTATION`, nút theo `availableActions`, tab Status History; Customer xem chỉ đọc + nút `PAY_NOW`                                         |
| `SCR-F6-007`  | Tab Lịch sử trạng thái (screen §7)                         | Timeline theo `changedAt` tăng dần: `type`, `previousStatus` → `newStatus`, `changedBy` (`System` hiển thị là "Hệ thống"), `reason` (bắt buộc hiển thị với `CANCEL`), `changedAt`; rỗng thì "Không tìm thấy dữ liệu lịch sử trạng thái."                                                    |
| `SCR-F6-008`  | Tab "Invoices" trong Booking Details (Customer, screen §8) | Bảng `invoiceNumber`, `type`, `totalAmount` + `currency`, `status`, `dueDate`, `issuedAt`; mở chi tiết chỉ đọc; không có nút tạo/sửa/hủy; xuất `CustomerInvoicesTab`; **Uyên gắn** vào Booking Details (H4)                                                                                                                       |

### Điểm gắn nút Invoices vào màn hình của flow khác (đọc kỹ)

> **Vì sao có mục này:** UC-67 và UC-69 quy định các lối vào hóa đơn nằm **trên màn hình của Flow 1 và Flow 3**, không phải màn hình riêng của Flow 6. Flow 6 chỉ làm được các trang `/admin/invoices…`, còn việc "bấm vào đâu để tới đó" nằm ở trang người khác. Để không ai quên, mỗi điểm gắn có mã `H1`–`H4`, có chủ trang (theo task doc của flow đó), có người thêm nút, và có điều kiện hoàn thành.
>
> **Cách xác định chủ trang:** đọc `screen/flow3-frontend-task-assignment.md` (Dương sở hữu `transport-plan`, trong đó có danh sách và chi tiết Transport Plan), `screen/flow2-frontend-task-assignment.md` (không có trang nào cần gắn hóa đơn), và `AdminSidebar.tsx` (Uyên sở hữu, theo mục 5 của Flow 3). **Flow 1 không có tài liệu phân công FE trong repo**; chủ trang Booking Details là **Uyên** (xác nhận trực tiếp). Tên file và route trong các điểm H2–H4 lấy từ code FE (`NEW_PROJECT`, nhánh `feat/76-manage-personnel`, commit `ad4ea4a`).

| Mã | Màn hình chủ                                      | Flow   | Chủ trang (theo task doc) | Ai thêm nút          | Thêm gì                                                         | Role thấy |
| -- | ------------------------------------------------- | ------ | ------------------------- | -------------------- | --------------------------------------------------------------- | --------- |
| H1 | Sidebar quản trị (dùng chung)                     | chung  | Uyên (`AdminSidebar.tsx`) | **Uyên**             | Menu "Invoices" → `/admin/invoices`                             | LM        |
| H2 | Danh sách Transport Plan (`SCR-F3-037`)           | Flow 3 | Dương                     | **Dương**            | Hai mục ở cột Actions: "View Invoices", "Create Invoice"        | LM        |
| H3 | Chi tiết Transport Plan (`SCR-F3-005`)            | Flow 3 | Dương                     | **Dương**            | Nút "Create Invoice" ở toolbar + tab thứ ba "Invoices"          | LM        |
| H4 | Chi tiết Booking, góc nhìn Customer (UC-12)       | Flow 1 | Uyên                      | **Uyên**             | Tab "Invoices" (lối vào **duy nhất** của Customer vào hóa đơn)  | CUS       |

**Đã xét và không thêm gì:**

- `SCR-F3-001`, `SCR-F3-002` (danh sách và chi tiết booking đã duyệt của Flow 3): UC-67 và UC-69 không liệt kê đây là lối vào hóa đơn, nên không thêm nút. LM đi từ Transport Plans hoặc Sidebar.
- Mọi trang của Flow 2 (hồ sơ pháp lý): không liên quan tới hóa đơn.
- Trang Booking Details dành cho LM (Flow 1): UC-69 cho LM đúng 3 lối vào (Sidebar, Transport Plans Actions, Transport Plan Details), **không** có Booking Details. Không thêm tab cho LM ở đó.

#### H1 — Menu "Invoices" trên Sidebar (Uyên)

- **Trang chủ:** `src/shared/components/AdminSidebar.tsx`, Uyên là người duy nhất sửa file này (Flow 3 mục 5, Flow 6 mục 5).
- **Thêm:** một mục menu "Invoices", điều hướng tới `/admin/invoices` (danh sách hóa đơn của Dương, `SCR-F6-001`).
- **Hiện cho:** chỉ `LOGISTICS_MANAGER`. Customer không có menu này (UC-69); TS, RC, Driver, Escort không hiện.
- **Xong khi:** LM thấy menu, bấm vào mở đúng danh sách; các role khác không thấy; không phá các menu hiện có của Flow 2 và Flow 3.

#### H2 — Cột Actions của danh sách Transport Plan (Dương)

- **File thật (đã đọc code FE):** `src/features/transport-plan/components/TransportPlansTable.tsx`, dùng trong `TransportPlansPage.tsx`, route `/admin/transport-plans`. Dữ liệu từ Flow 3 API **TP2** `GET /transport-plans`.
- **Hiện trạng:** cột `actions` chỉ có **một** nút icon mắt (`Eye`) dẫn tới chi tiết plan. Mỗi dòng đã có `transportPlanId`, `planCode`, `bookingCode`, `customerName`; **`bookingId` có trong response TP2 nhưng cần kiểm kiểu dữ liệu của dòng** (`types.ts`) và bổ sung nếu chưa khai báo.
- **Việc làm:** đổi cột Actions thành menu hành động (hoặc thêm hai nút) có thêm hai mục:
  1. **"View Invoices"** → điều hướng `/admin/invoices?transportPlanId={transportPlanId}`. Trang danh sách hóa đơn đọc query này và gọi IV4 với `transportPlanId`. LM thấy mọi trạng thái, kể cả `DRAFT`.
  2. **"Create Invoice"** → điều hướng `/admin/invoices/new/{bookingId}` với `bookingId` lấy từ dòng TP2. Form của Uyên tự gọi IV1/IV2.
- **Hiện cho:** chỉ LM. RC và TS cũng vào được danh sách này (xem plan được phân công) nhưng **không** thấy hai mục trên; dùng cùng cách lấy role (`principal`) mà các trang `transport-plan` đang dùng.
- **Không làm:** không thêm cột mới, không hiển thị số lượng hóa đơn trên dòng (contract không có field đó), không gọi thêm API ở trang danh sách, không import service của `invoice-compose`/`invoice-view` (chỉ điều hướng).
- **Xong khi:** LM bấm "View Invoices" thấy danh sách đã lọc đúng plan; bấm "Create Invoice" vào đúng form với đúng Booking; RC/TS không thấy hai mục; nút xem chi tiết cũ vẫn hoạt động.

#### H3 — Chi tiết Transport Plan: nút và tab Invoices (Dương)

- **File thật:** `src/features/transport-plan/pages/TransportPlanDetailsPage.tsx` (route `/admin/transport-plans/:transportPlanId`). Trang dùng `Tabs` của radix với tham số `?tab=`; danh sách giá trị tab hợp lệ nằm ở `transportPlanTabSchema = z.enum(["general", "personnel"])` trong `src/features/transport-plan/schemas.ts`. Tab chỉ dành cho manager (`manager && selected.success`). Tab Personnel là `PersonnelAssignmentPanel` của Uyên. Dữ liệu từ Flow 3 API **TP3**, có `booking.bookingId`.
- **Việc làm, hai thứ:**
  1. **Nút "Create Invoice"** cạnh nút "Manage Personnel" trên header trang → `/admin/invoices/new/{bookingId}`.
  2. **Tab thứ ba "Invoices"**: thêm `"invoices"` vào `transportPlanTabSchema`, thêm một `Tabs.Trigger` và một `Tabs.Content` gắn `<InvoicesPanel bookingId={plan.booking.bookingId} />` (Dương làm trong `invoice-view`). Panel gọi IV5 `GET /bookings/{bookingId}/invoices`, bảng gồm `invoiceNumber`, `type`, `status`, `totalAmount` + `currency`, `dueDate`, `issuedAt`; bấm một dòng → `/admin/invoices/{invoiceId}`; rỗng thì hiển thị "Chưa có hóa đơn cho chuyến này" kèm nút "Create Invoice".
- **Hiện cho:** chỉ LM (nút và tab). RC/TS xem được trang này nhưng không thấy nút và tab Invoices.
- **Lưu ý:** chỉ gọi IV5 khi người dùng mở tab Invoices; không làm chậm việc tải trang chi tiết.
- **Không làm:** không sửa `PersonnelAssignmentPanel` của Uyên hay hai tab hiện có; không tự tính tổng tiền hóa đơn của chuyến.
- **Xong khi:** LM thấy đủ ba tab; đổi tab giữ được `?tab=invoices` khi tải lại; nút và tab Invoices đúng role; bấm dòng vào đúng hóa đơn.

#### H4 — Booking Details của Customer: mục Invoices (Uyên)

- **Vì sao cần:** Customer là người nhận hóa đơn nhưng **không có menu "Invoices" và không vào được Transport Plans** (UC-69). Booking Details là chỗ **duy nhất** Customer có thể (1) xem báo giá, hóa đơn đặt cọc, quyết toán, phụ thu, bồi thường của đơn mình; (2) từ đó vào chi tiết hóa đơn để "Thanh toán ngay"; (3) xem lịch sử trạng thái hóa đơn. Thông báo hóa đơn gửi cho Customer cũng dẫn về đúng trang này. Không có phần này thì Customer không thể xem hay trả tiền hóa đơn.
- **Role nào thấy:** **chỉ Customer** chủ Booking. LM **không** thấy: LM xem hóa đơn qua Sidebar "Invoices" (H1) hoặc Transport Plans (H2, H3).
- **File thật (đã đọc code FE):** `src/features/booking/pages/BookingDetailsPage.tsx`, Customer vào bằng route `/bookings/:bookingId`. Cùng một component được dùng cho LM ở route `/admin/transport-requests/:bookingId` với `audience="manager"`; mặc định `audience = "customer"`. Dữ liệu từ Flow 1 API **B8** `GET /bookings/{bookingId}`. **Trang hiện không có tab**, chỉ là một chuỗi các khối thông tin (header, khách, tuyến, bảng ngựa…).
- **Chủ trang:** Uyên (người làm trang này). Uyên tự thêm vào trang của mình, dùng `CustomerInvoicesTab` do Dương làm; Dương không sửa trang này.
- **Việc làm:** thêm một khối **"Invoices"** ở cuối `BookingDetailsPage`, chỉ render khi `audience === "customer"`, nội dung là `<CustomerInvoicesTab bookingId={bookingId} highlightInvoiceId={invoiceIdFromQuery} />`. (Nếu sau này trang có tab thì chuyển thành tab; props giữ nguyên.)
- **`CustomerInvoicesTab`** (Dương) gọi IV5; bảng gồm `invoiceNumber`, `type`, `totalAmount` + `currency`, `status`, `dueDate`, `issuedAt`; bấm dòng → trang chi tiết hóa đơn chỉ đọc `/bookings/:bookingId/invoices/:invoiceId` (route mới, cùng kiểu với `bookings/:bookingId/edit`, `bookings/:bookingId/history` đang có). **Không** có nút tạo, sửa, hủy. Nút "Thanh toán ngay" nằm bên trong trang chi tiết hóa đơn (Khuyên), không đặt ở bảng.
- **Deep link từ thông báo:** BE đã dùng `ActionUrl = /bookings/{bookingId}` cho thông báo Booking (`BookingService`); thông báo hóa đơn nên dùng `/bookings/{bookingId}?invoiceId={invoiceId}`. Trang đọc `invoiceId`, cuộn tới khối Invoices và làm nổi hóa đơn đó.
- **Hiện thế nào khi chưa có hóa đơn:** khối Invoices vẫn hiện, nội dung là empty state "Chưa có hóa đơn". BE đã loại hóa đơn `DRAFT` và `DRAFT` bị hủy; FE không tự lọc thêm.
- **Xong khi:** Customer thấy khối Invoices và đúng hóa đơn đã phát hành, bấm vào mở chi tiết chỉ đọc; deep link từ thông báo cuộn đúng chỗ; LM mở trang này ở `/admin/transport-requests/:bookingId` không thấy khối Invoices; không phá các phần hiện có (Edit/Cancel Booking, Status History…).

**Chiều ngược lại (từ trang hóa đơn về trang của flow khác):** trang chi tiết hóa đơn (`SCR-F6-002`, Dương) hiển thị khối Booking/Transport/TransportPlan. Với **LM**, mã kế hoạch là link sang `/admin/transport-plans/{transportPlanId}`. Với **Customer** thì không có link (Customer không có quyền vào Transport Plans), chỉ hiển thị chữ.

### Giao diện lập trình phụ trách

| Hành động                       | Phương thức và đường dẫn                             | Role                                    |
| ------------------------------- | ---------------------------------------------------- | --------------------------------------- |
| IV4 Danh sách toàn hệ thống     | `GET /api/v1/invoices`                               | LM                                      |
| IV5 Danh sách theo Booking      | `GET /api/v1/bookings/{bookingId}/invoices`          | LM (mọi Booking), CUS (Booking của mình) |
| IV6 Chi tiết hóa đơn            | `GET /api/v1/invoices/{invoiceId}`                   | LM, CUS (đã phát hành, Booking của mình) |
| IV10 Lịch sử trạng thái         | `GET /api/v1/invoices/{invoiceId}/status-history`    | LM, CUS                                 |

### File thuộc quyền sở hữu của Dương

```text
src/features/invoice-view/**
src/features/transport-plan/**          # từ Flow 3, chỉ thêm các điểm gắn hóa đơn (H2, H3)
```

Dương là người duy nhất sở hữu trang khung:

```text
src/features/invoice-view/pages/InvoiceDetailPage.tsx
```

Uyên và Khuyên không sửa trực tiếp file này. Hai người xuất component công khai, Dương gắn vào. Dương gắn:

- Uyên: `IssueInvoiceDialog` (nút `ISSUE`); nút `EDIT` và `CREATE_ANOTHER` là điều hướng sang trang của Uyên.
- Khuyên: `RecordPaymentDialog` (`RECORD_PAYMENT`), `PayNowButton` (`PAY_NOW`), `CancelInvoiceDialog` (`CANCEL`).

Dương dùng `InvoiceStatusBadge`, `InvoiceTypeBadge`, `ReceiptStatusBadge`, `MoneyText`, `InvoiceItemsTable`, `InvoiceSummaryCard`, `QuotationBanner` từ `shared/components/invoice` của Khuyên, không tự viết bản riêng.

Dương xuất công khai: `InvoicesPanel` do Dương tự gắn vào Transport Plan Details (H3); `CustomerInvoicesTab` do **Uyên** gắn vào `BookingDetailsPage` (H4):

```text
src/features/invoice-view/components/CustomerInvoicesTab.tsx   # props: bookingId, highlightInvoiceId? — Uyên gắn vào Booking Details (H4)
src/features/invoice-view/components/InvoicesPanel.tsx         # props: bookingId (LM) — gắn vào Transport Plan Details (H3)
```

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình; danh sách rỗng trả `200` `items: []` thì hiển thị empty state.
- Danh sách: `GET /invoices` chỉ cho LM; Customer gọi trả `403` (FE không hiển thị menu). Khi vào từ Transport Plans dùng `transportPlanId` có sẵn trên bộ lọc.
- Chi tiết: **nút chỉ hiển thị theo `availableActions`**; `QUOTATION` hiển thị banner "Hóa đơn báo giá tham khảo - Không yêu cầu thanh toán" (`isPaymentRequired = false`); dòng `isDepositDeduction` hiển thị số âm, đánh dấu rõ là khấu trừ cọc.
- `payment`, `items[].itemDate` ⏳: chỉ hiển thị khi khác `null`; không để ô trống gây hiểu nhầm.
- `receipts[]` hiển thị cả `PENDING`, `FAILED`, `CONFIRMED` với `ReceiptStatusBadge`; `recordedBy = null` hiển thị là thanh toán qua cổng.
- Customer: không thấy link sang Transport Plan Details (Customer không có quyền vào Transport Plans); truy cập hóa đơn của người khác hoặc không tồn tại hiển thị `404 INVOICE_NOT_FOUND`; hóa đơn của mình nhưng chưa phát hành là `403`.
- Lịch sử: Customer không thấy mốc `CREATE` (BE đã lọc, FE không tự lọc thêm); `reason` luôn hiển thị với `CANCEL`.
- `CustomerInvoicesTab` là component độc lập (nhận `bookingId`, `highlightInvoiceId?`), không phụ thuộc kiến trúc trang Booking Details; Uyên là người gắn.
- Sau khi dialog/nút của Uyên, Khuyên thành công thì tải lại IV6 (hoặc dùng `invoice`/`availableActions` BE trả) để cập nhật trang.

---

## 4. Khuyên — Feature `invoice-payment` + thành phần dùng chung

### Phạm vi công việc

Khuyên phụ trách các luồng ghi nhận tiền và hủy, cùng bộ thành phần dùng chung:

1. Form ghi nhận thanh toán thủ công của LM (tiền mặt, chuyển khoản đối soát, chi trả `CREDIT_NOTE`).
2. Nút "Thanh toán ngay" của Customer: tạo phiên thanh toán, chuyển hướng sang cổng, và hiển thị đúng trạng thái khi quay về (đang chờ, thất bại, đã thanh toán).
3. Hộp thoại hủy hóa đơn.
4. **Hằng, kiểu dữ liệu và component hóa đơn dùng chung** (mục 4.1) — làm trước nhất để hai người còn lại dùng.

### Trường hợp sử dụng phụ trách

- Trường hợp sử dụng 70: Thanh toán và ghi nhận thanh toán.
- Trường hợp sử dụng 71: Hủy hóa đơn / điều chỉnh (điều chỉnh = hủy rồi lập mới).

### Màn hình phụ trách

| Mã màn hình    | Màn hình                                           | Công việc chính                                                                                                                                                                                                                                                                                                          |
| -------------- | -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `SCR-F6-005B`  | Ghi nhận thanh toán thủ công (LM, screen §5B)      | `amount` khóa bằng `grandTotal` (chỉ đọc), `currency` chỉ đọc, `paymentMethod` (`CASH`, `BANK_TRANSFER`, `OTHER`), `transactionReference` tùy chọn, `paidAt` (mặc định bây giờ, không ở tương lai), `note`; gửi IV8; `CREDIT_NOTE` dùng nhãn "Xác nhận chi trả bồi thường"                                                    |
| `SCR-F6-005A`  | Thanh toán ngay (Customer, screen §5A)             | Nút "Thanh toán ngay" khi `availableActions` có `PAY_NOW`; hộp thoại xác nhận số tiền; gọi IV11; chuyển hướng tới `paymentUrl`; khi quay về hiển thị `PENDING` ("Đang chờ xác nhận"), `FAILED` ("Thanh toán không thành công, thử lại"), `PAID`                                                                                |
| `SCR-F6-006`   | Hộp thoại hủy hóa đơn (LM, screen §6)              | `cancellationReason` bắt buộc, ≥ 10 ký tự sau trim; hiển thị cảnh báo theo trạng thái: `DRAFT` (khách không thấy, không có thông báo), `ISSUED`/`OVERDUE` (khách nhận thông báo hủy); gửi IV9                                                                                                                                  |

### Giao diện lập trình phụ trách

| Hành động                              | Phương thức và đường dẫn                                 | Role                  |
| -------------------------------------- | -------------------------------------------------------- | --------------------- |
| IV8 Ghi nhận thanh toán thủ công       | `POST /api/v1/invoices/{invoiceId}/receipts`             | LM                    |
| IV11 Thanh toán ngay (khởi tạo online) | `POST /api/v1/invoices/{invoiceId}/online-payments`      | CUS (chủ Booking)     |
| IV9 Hủy hóa đơn                        | `POST /api/v1/invoices/{invoiceId}/cancel`               | LM                    |

IV12 `POST /payments/webhook` là **webhook của cổng thanh toán gọi vào BE**, FE không gọi và không làm gì ở endpoint này.

### File thuộc quyền sở hữu của Khuyên

```text
src/features/invoice-payment/**
src/shared/components/invoice/**
src/shared/constants/invoice.ts
src/shared/types/invoice.ts
```

Khuyên xuất công khai (Dương gắn vào `InvoiceDetailPage`, không sửa nội dung bên trong):

```text
src/features/invoice-payment/components/RecordPaymentDialog.tsx     # props: invoice, onRecorded
src/features/invoice-payment/components/PayNowButton.tsx            # props: invoice
src/features/invoice-payment/components/CancelInvoiceDialog.tsx     # props: invoice, onCancelled
```

Khuyên không sửa trực tiếp `InvoiceDetailPage.tsx`, `router.tsx`, `route-config.ts`.

### 4.1. Hằng, kiểu dữ liệu và component hóa đơn dùng chung

> **Lý do:** Cả ba người cùng dùng nhãn trạng thái, badge, định dạng tiền và kiểu `Invoice`. Để không có ba bộ nhãn khác nhau, **Khuyên làm một lần ở Giai đoạn 1**, Uyên và Dương chỉ import. Đổi bộ trạng thái (khi DB đổi) chỉ sửa ở đây.

**File thuộc quyền sở hữu của Khuyên:**

```text
src/shared/constants/invoice.ts        # enum DB, nhãn, màu, availableActions, EUR/VND, hằng thuế ước tính
src/shared/types/invoice.ts            # Invoice, InvoiceItem, Receipt, InvoiceListItem, InvoiceSummary
src/shared/components/invoice/**
```

**Public API đề xuất (chốt ở Giai đoạn 1, không đổi tên sau khi hai người kia đã dùng):**

| Export                                          | Việc làm                                                                                                                                     |
| ----------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `INVOICE_TYPE`, `INVOICE_STATUS`, `INVOICE_ITEM_TYPE`, `RECEIPT_STATUS`, `PAYMENT_METHOD` | Enum đúng giá trị DB V10 và nhãn hiển thị; **không thêm giá trị** (payment method của hóa đơn ⏳ chờ BE) |
| `INVOICE_ACTION`                                | Hằng các khóa `availableActions`: `EDIT`, `ISSUE`, `RECORD_PAYMENT`, `PAY_NOW`, `CANCEL`, `CREATE_ANOTHER`                                    |
| `INVOICE_CURRENCIES = ["EUR", "VND"]`           | Danh sách tiền tệ cho dropdown                                                                                                               |
| `<InvoiceStatusBadge status />`                 | Badge màu theo trạng thái (`CANCELLED` đỏ theo UC-71)                                                                                        |
| `<InvoiceTypeBadge type />`                     | Badge loại hóa đơn                                                                                                                           |
| `<ReceiptStatusBadge status />`                 | Badge `PENDING`, `CONFIRMED`, `FAILED`                                                                                                       |
| `<MoneyText amount currency />`                 | Định dạng tiền theo `currency`; số âm hiển thị rõ                                                                                            |
| `<InvoiceItemsTable items editable? />`         | Bảng dòng phí chỉ đọc; đánh dấu dòng khấu trừ cọc                                                                                            |
| `<InvoiceSummaryCard summary currency estimate? />` | Khối `subtotal`, `discount`, `tax`, `depositDeduction`, `grandTotal`; `estimate` đổi nhãn thành "ước tính"                              |
| `<QuotationBanner />`                           | Banner "Hóa đơn báo giá tham khảo - Không yêu cầu thanh toán"                                                                                |

**Điều kiện hoàn thành:**

- Một nơi duy nhất định nghĩa enum, nhãn và màu hóa đơn; Uyên, Dương không tự viết lại.
- Kiểu `Invoice` khớp contract mục 3 (kể cả `summary.depositDeduction`, `contactPerson`, `receipts[]`, `availableActions`), ID là `string` (uuid), tiền là `number`.
- Có dữ liệu mock cho `Invoice` (đủ `FINAL` có khấu trừ cọc, `QUOTATION`, `CANCELLED`) để Uyên, Dương dựng ngay từ Giai đoạn 1 khi API chưa sẵn sàng.
- Dùng được trên điện thoại (Responsive Web).

### Điều kiện hoàn thành

- Có trạng thái đang tải, không có dữ liệu, lỗi và thành công ở mọi màn hình.
- `SCR-F6-005B`: `amount` luôn bằng `grandTotal`, chỉ đọc; `paidAt` không ở tương lai; hiển thị `PARTIAL_PAYMENT_NOT_SUPPORTED`, `CURRENCY_MISMATCH`, `UNPAYABLE_INVOICE_TYPE`, `INVALID_INVOICE_STATUS`; thành công thì cập nhật `status = PAID` theo response, không tự suy. Không hiển thị nút cho `QUOTATION`.
- `SCR-F6-005A`: chỉ Customer chủ Booking thấy; gọi IV11 **không có body**; `window.location.assign(paymentUrl)`; `502 PAYMENT_GATEWAY_ERROR` hiển thị "thử lại sau" và không đổi trạng thái; **không** coi việc chuyển hướng về là đã thanh toán, luôn tải lại IV6 và đọc `status`/`receipts[]`. `PENDING` hiển thị "đang chờ cổng xác nhận" kèm nút làm mới (tự làm mới nhẹ trong thời gian ngắn là tùy chọn); `FAILED` cho phép bấm "Thanh toán ngay" lại.
- `SCR-F6-006`: nút chỉ hiện khi `availableActions` có `CANCEL`; `cancellationReason` ≥ 10 ký tự sau trim chặn trước khi gửi; hiển thị `INVOICE_HAS_PAYMENT` ("liên hệ kế toán để hoàn tiền"), `PAYMENT_IN_PROGRESS` (đề xuất), `INVALID_INVOICE_STATUS`; sau khi hủy hiển thị nhãn `CANCELLED` màu đỏ và chỉ còn `CREATE_ANOTHER`.
- Luồng điều chỉnh (UC-71 ALT-01): sau khi hủy, gợi ý nút "Create another invoice" (của Uyên); với `FINAL` chỉ lập được mới sau khi bản cũ `CANCELLED` (BE kiểm).
- Không xử lý `DEPENDENT_CLAIM_EXISTS` (không tới được, đã bỏ khỏi contract).

---

## 5. Quy tắc tránh xung đột khi gộp mã

| File hoặc khu vực                                   | Người sở hữu duy nhất | Quy tắc                                                                                           |
| --------------------------------------------------- | --------------------- | ------------------------------------------------------------------------------------------------- |
| `src/app/router.tsx`                                | Uyên                  | Dương và Khuyên không sửa trực tiếp                                                               |
| `src/app/route-config.ts`                           | Uyên                  | Tất cả đường dẫn Flow 6 được tích hợp tập trung                                                   |
| `src/shared/components/AdminSidebar.tsx`            | Uyên                  | Chỉ tích hợp sau khi đường dẫn của ba người đã thống nhất                                         |
| `src/features/invoice-compose/**`                   | Uyên                  | Hai người còn lại không chỉnh sửa                                                                 |
| `src/features/invoice-view/**`                      | Dương                 | Hai người còn lại không chỉnh sửa                                                                 |
| `src/features/transport-plan/**`                    | Dương                 | Chỉ thêm điểm gắn hóa đơn; không đụng phần kế hoạch vận chuyển của Flow 3                         |
| `src/features/invoice-payment/**`                   | Khuyên                | Hai người còn lại không chỉnh sửa                                                                 |
| `InvoiceDetailPage.tsx`                             | Dương                 | Uyên, Khuyên chỉ xuất component công khai, Dương gắn vào                                          |
| `IssueInvoiceDialog.tsx` | Uyên                  | Dương chỉ sử dụng, không sửa nội dung bên trong                                                   |
| `RecordPaymentDialog.tsx`, `PayNowButton.tsx`, `CancelInvoiceDialog.tsx` | Khuyên   | Dương chỉ sử dụng, không sửa nội dung bên trong                                                   |
| `CustomerInvoicesTab.tsx`, `InvoicesPanel.tsx`      | Dương                 | Dương tự gắn `InvoicesPanel` (H3); Uyên gắn `CustomerInvoicesTab` vào Booking Details (H4); chỉ sử dụng, không sửa bên trong               |
| `src/shared/components/invoice/**`                  | Khuyên                | Uyên, Dương chỉ import public export, không sửa                                                   |
| `src/shared/constants/invoice.ts`, `src/shared/types/invoice.ts` | Khuyên   | Mọi enum/nhãn/kiểu hóa đơn chỉ sửa ở đây                                                          |

### Quy tắc import giữa các feature

- `invoice-view` được phép dùng `IssueInvoiceDialog` từ `invoice-compose` và `RecordPaymentDialog`, `PayNowButton`, `CancelInvoiceDialog` từ `invoice-payment`.
- `invoice-compose` và `invoice-payment` không import trang, hook hay service nội bộ của feature khác.
- Việc gọi chéo dữ liệu (đọc hóa đơn, danh sách Booking, chi tiết Booking) được phép bằng **hàm GET nhỏ nằm trong `services.ts` của chính feature đang dùng**, không import `services.ts` của feature khác; mọi API ghi chỉ do owner của endpoint gọi.
- Không tạo một file `types.ts` hoặc `services.ts` chung cho toàn bộ Flow 6 (ngoại lệ duy nhất: `shared/types/invoice.ts` do Khuyên sở hữu).
- Mọi lời gọi máy chủ đi qua `services.ts` của feature, không gọi trực tiếp thư viện HTTP trong component. Enum và DTO dùng đúng tên trong `api-contract/flow6.md`.
- Nhánh và tiêu đề PR theo `RULESET.md` (dùng tiền tố `feat/`, không dùng `feature/`).

---

## 6. Thành phần dùng chung

Ba màn hình dùng chung sau không tạo thành feature riêng:

| Thành phần                | Cách xử lý                                                                                  |
| ------------------------- | ------------------------------------------------------------------------------------------- |
| Hộp thoại xác nhận chung  | Dùng lại thành phần xác nhận hiện có trong `src/shared/components/common`/`ui`              |
| Thông báo lỗi nghiệp vụ   | Dùng lại thành phần lỗi hoặc thông báo nổi hiện có; hiển thị `message` và `errors[]`        |
| Thông báo thành công      | Dùng lại hệ thống thông báo thành công hiện có (sonner)                                     |

Nếu cần thay đổi thành phần dùng chung của repo, cả nhóm phải chọn một người thực hiện thay vì ba người cùng sửa.

---

## 7. Thứ tự triển khai

### Giai đoạn 1 — Thống nhất điểm nối

1. Chốt tên ba feature và đường dẫn trang (bảng 7.1) để Uyên có thể nối router sớm.
2. Chốt các mã định danh truyền giữa trang: `bookingId`, `invoiceId`, `transportPlanId`, `receiptId`.
3. **Khuyên làm sớm nhất** `constants/invoice.ts`, `types/invoice.ts`, các badge/`MoneyText`/`InvoiceItemsTable`/`InvoiceSummaryCard` dùng được (mock cũng được); đóng băng tên export trước khi Uyên, Dương dùng.
4. Dương tạo trước khung `InvoiceDetailPage` với vị trí gắn dialog/nút của Uyên và Khuyên, và bản khung `CustomerInvoicesTab` (mock cũng được) để Uyên gắn vào Booking Details.
5. Uyên tạo trước tệp xuất rỗng cho `IssueInvoiceDialog`; Khuyên tạo trước tệp xuất rỗng cho `RecordPaymentDialog`, `PayNowButton`, `CancelInvoiceDialog`.
6. Cả nhóm chốt các điểm lệch ở nhóm A phía đầu file (L-01 → L-03) nếu có ảnh hưởng thiết kế.

#### 7.1. Đề xuất đường dẫn trang (để chốt, Uyên là người nối vào `router.tsx`)

| Trang                                            | Đường dẫn đề xuất                                                 | Role | Feature           |
| ------------------------------------------------ | ----------------------------------------------------------------- | ---- | ----------------- |
| Danh sách hóa đơn                                | `/admin/invoices`                                                 | LM   | `invoice-view`    |
| Chi tiết hóa đơn (LM)                            | `/admin/invoices/:invoiceId`                                      | LM   | `invoice-view`    |
| Tạo hóa đơn nháp                                 | `/admin/invoices/new/:bookingId`                                  | LM   | `invoice-compose` |
| Sửa hóa đơn nháp                                 | `/admin/invoices/:invoiceId/edit`                                 | LM   | `invoice-compose` |
| Tab Invoices trong Transport Plan Details        | `/admin/transport-plans/:transportPlanId?tab=invoices`            | LM   | `transport-plan`  |
| Booking Details của Customer, khối Invoices    | `/bookings/:bookingId` (đã có, `BookingDetailsPage`), thêm `?invoiceId=` | CUS  | Uyên gắn `CustomerInvoicesTab` (H4) |
| Chi tiết hóa đơn (Customer, chỉ đọc)             | Đề xuất mới `/bookings/:bookingId/invoices/:invoiceId` (cùng kiểu với `bookings/:bookingId/edit`, đặt trong `ProtectedRoute` role `CUSTOMER`) | CUS  | `invoice-view`    |

Đường dẫn `/admin/invoices/:invoiceId` trùng `ActionUrl` mà contract đề xuất cho thông báo của LM (job quá hạn), nên cần chốt trước Giai đoạn 2.

### Giai đoạn 2 — Phát triển song song

- Uyên làm trong `invoice-compose` (đồng thời nối router sau khi đường dẫn thống nhất).
- Dương làm trong `invoice-view` và điểm gắn Transport Plans; dùng component dùng chung của Khuyên.
- Khuyên làm trong `invoice-payment` và hoàn thiện `shared/components/invoice`.
- Chỉ Uyên sửa bộ định tuyến và thanh điều hướng trung tâm.

### Giai đoạn 3 — Tích hợp

1. Dương gắn `IssueInvoiceDialog`, `RecordPaymentDialog`, `PayNowButton`, `CancelInvoiceDialog` vào `InvoiceDetailPage`.
2. Uyên gắn `CustomerInvoicesTab` của Dương vào Booking Details của Flow 1 (H4); kiểm tra deep link từ thông báo mở đúng tab.
3. Uyên thêm đường dẫn và mục điều hướng cho LM.
4. Kiểm tra luồng LM: Transport Plans → Create Invoice → lưu nháp → Detail → Issue → Record Payment → `PAID` → Status History.
5. Kiểm tra luồng Customer: Booking Details → tab Invoices → Detail → Thanh toán ngay → quay về (`PENDING` rồi `PAID`).
6. Kiểm tra luồng hủy và lập lại: Detail → Cancel → Create another invoice → Issue (với `FINAL`).
7. Kiểm tra điều hướng từ thông báo (Flow 8) tới đúng tab Invoices (`ActionUrl`).
8. Kiểm tra phân quyền: Customer không thấy `DRAFT`, không vào `/admin/invoices`; TS, RC, Driver, Escort không vào được (BE trả `403`).

---

## 8. Thẻ kỹ thuật bổ sung nên có trên board

| Thẻ kỹ thuật                                                                                       | Owner                            | Lý do không gắn riêng vào một UC                                          |
| -------------------------------------------------------------------------------------------------- | -------------------------------- | -------------------------------------------------------------------------- |
| Tích hợp router và sidebar Flow 6 (menu Invoices cho LM)                                           | **Uyên**                         | Dùng chung UC-67 → UC-72                                                   |
| Khung `InvoiceDetailPage` và điểm gắn nút/dialog                                                   | **Dương**                        | Điểm tích hợp giữa UC-67, 68, 70, 71 và UC-69, 72                          |
| Điểm gắn "View Invoices", "Create Invoice", tab Invoices vào Transport Plans                       | **Dương**                        | Giao giữa Flow 3 và Flow 6                                                 |
| `CustomerInvoicesTab` và gắn vào Booking Details (Flow 1)                                          | **Dương** (làm component), **Uyên** (gắn vào trang Flow 1) | Giao giữa Flow 1 và Flow 6                                                 |
| Shared constants + types + components hóa đơn                                                      | **Khuyên**                       | Dùng cho UC-67 → UC-72                                                     |
| Mock dữ liệu `Invoice` cho Giai đoạn 1                                                             | **Khuyên**                       | Hai người còn lại cần để dựng giao diện khi API chưa sẵn sàng              |
| Cập nhật `flow6-screen-inventory.md`: thêm mã `SCR-F6-xxx`, các trường thiếu (nhóm B), bỏ nút "+ Create Invoice" ở §1 | Cả nhóm chọn một người | Inventory chưa có mã màn hình và còn lệch contract                         |
| Confirmation/Error/Success components                                                              | **Owner của UC gọi component**   | Tái sử dụng shared UI, không phải nghiệp vụ độc lập                        |
| Notification Inbox                                                                                 | **Flow 8**                       | Flow 6 chỉ cần `ActionUrl` mở đúng trang                                   |

---

## 9. Đồng bộ DB V10 và điểm còn mở

**Nguyên tắc:** DB V10 là nguồn chuẩn → `api-contract/flow6.md` bám DB → FE bám contract. Điểm UC/screen lệch DB nhưng đã chốt thì FE làm theo contract (9.1). Điểm chưa chốt nằm ở nhóm A phía đầu file và 9.2.

### 9.1. Đã chốt — FE làm theo DB/contract

| Chủ đề                 | FE làm                                                                                                                                                                                                                                       |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Thuế, giảm giá         | Thuế cố định 20%, không có giảm giá; không có ô nhập. `summary.discount` luôn `0`.                                                                                                                                                          |
| Khấu trừ cọc           | Hệ thống tự thêm dòng âm vào `FINAL`, tính **sau thuế**, nên `grandTotal = subtotal + tax + depositDeduction`. FE hiển thị `depositDeduction` riêng, không tự cộng lại.                                                                     |
| Nhập dòng phí          | LM nhập tay toàn bộ (UC-66 chưa triển khai); không có đơn giá gợi ý. `EMERGENCY_COST` nhập tay khi có, không liên kết yêu cầu chi phí khẩn cấp.                                                                                              |
| Một `FINAL` mỗi Booking | Lập `FINAL` thứ hai chỉ sau khi bản trước `CANCELLED`; BE trả `FINAL_INVOICE_ALREADY_EXISTS`.                                                                                                                                              |
| Hủy hóa đơn            | `DRAFT`/`ISSUED`/`OVERDUE`, chưa có `Receipt` `CONFIRMED`. `PAID` không hủy được (`INVOICE_HAS_PAYMENT`). Hủy từ `DRAFT`: Customer không thấy và không có thông báo.                                                                         |
| Customer thấy gì       | Chỉ hóa đơn đã từng phát hành (`ISSUED`, `PAID`, `OVERDUE`, `CANCELLED` nếu đã phát hành).                                                                                                                                                  |
| Thanh toán             | Toàn phần 100% (`PARTIALLY_PAID` không tồn tại). Online chỉ `DEPOSIT`/`FINAL`/`SUPPLEMENTARY`; ghi nhận thủ công do LM. `PAID` chỉ có sau webhook (online) hoặc IV8 (thủ công).                                                              |
| Cọc `PAID`             | BE tự chuyển `TransportPlan` sang `APPROVED` (qua webhook hoặc LM xác nhận); FE không làm gì ở bước này, chỉ đọc `effects.transportPlanStatus` nếu cần.                                                                                       |
| Tiền tệ                | Chỉ `EUR`, `VND`, FE chọn sẵn `EUR`; client luôn gửi `currency` ở IV2.                                                                                                                                                                                         |
| ID                     | Tất cả ID là `uuid` (kiểu `string` trong TypeScript), không dùng `number`.                                                                                                                                                                  |
| Ngoài phạm vi          | Xuất PDF hóa đơn; hoàn tiền; thanh toán một phần; Notification Inbox (Flow 8); UC-66 tổng hợp thu chi.                                                                                                                                      |

### 9.2. Còn mở (đang chờ BE/team)

| ID                | Nội dung                                                                                         | FE xử lý tạm                                                              |
| ----------------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------- |
| O-F6-02           | Chống trùng cùng loại áp cho cả 5 loại hóa đơn                                                   | Chỉ hiển thị `INVOICE_ALREADY_EXISTS` từ BE                              |
| O-F6-03           | `CREDIT_NOTE` chưa có cột liên kết tới Claim                                                      | LM ghi mã claim vào `note`                                                |
| O-F6-04           | Cọc `PAID` trước khi có `TransportPlan` thì không có plan để `APPROVED`                           | Không có thao tác FE                                                      |
| O-F6-01 → 05, P-01 → P-04 | Xem nhóm A và D ở phía đầu file; chi tiết ở `api-contract/flow6.md`                      | Như bảng ở nhóm A, D                                                      |

Tất cả trang phải gọi máy chủ qua `services.ts` của feature, không gọi trực tiếp thư viện HTTP. Enum và DTO dùng đúng tên trong `api-contract/flow6.md`; không dùng `BANKING`, `PARTIALLY_PAID`, `QUOTED_PENDING_DEPOSIT`, `DEPENDENT_CLAIM_EXISTS`, `discountAmount`, `taxRatePercent`, `emergencyCostRequestId` (request) trong code mới.

---

## 10. Luồng hoạt động của Flow 6

### 10.1. Tổng quan theo thời gian

```text
[LM]  Booking APPROVED ─► lập QUOTATION (tuỳ chọn) ─► phát hành          (Uyên: SCR-F6-003, 004)
        │
        ▼
[LM]  lập DEPOSIT ─► phát hành
        ├─► [CUS] Thanh toán ngay ─► cổng ─► webhook ─► DEPOSIT PAID     (Khuyên: SCR-F6-005A)
        └─► [LM]  Ghi nhận thủ công ─► DEPOSIT PAID                       (Khuyên: SCR-F6-005B)
                      │
                      ▼   BE tự chuyển TransportPlan APPROVED
        ... chuyến đi chạy (Flow 3, 4, 5), Transport COMPLETED ...
        │
        ▼
[LM]  lập FINAL (tự trừ cọc) ─► phát hành ─► thanh toán ─► FINAL PAID
        ├─ có phụ thu ─► SUPPLEMENTARY ─► phát hành ─► thanh toán
        └─ có Claim ─► CREDIT_NOTE (chỉ khi FINAL PAID) ─► phát hành ─► LM ghi nhận chi trả

Sai sót ở bất kỳ bước nào ─► LM hủy (SCR-F6-006) ─► lập hóa đơn mới thay thế
Mọi thay đổi trạng thái ─► tab Lịch sử (Dương: SCR-F6-007)
Job nền hằng ngày: ISSUED quá hạn (không phải QUOTATION) ─► OVERDUE
```

### 10.2. Driver, Escort, TS, RC

Flow 6 **không có màn hình FE** cho các role này. Họ gọi API hóa đơn sẽ bị `403 FORBIDDEN`; FE không hiển thị menu hay lối vào.

### 10.3. Customer

Customer chỉ đi vào qua **Booking Details → tab Invoices** (Uyên gắn `CustomerInvoicesTab` của Dương). Customer xem hóa đơn đã phát hành, xem lịch sử trạng thái, và thanh toán online với `DEPOSIT`/`FINAL`/`SUPPLEMENTARY`. Customer nhận thông báo (Flow 8) khi hóa đơn được phát hành, thanh toán xác nhận, hoặc bị hủy; thông báo mở đúng tab Invoices qua `ActionUrl`.

---

# PHẦN 2 — Nửa sau của Flow 6: khiếu nại, thu chi, báo cáo, kiểm toán (UC-63, 64, 65, 66, 73, 74, 75, 77)

> 🆕 **MỚI — đọc từ đây.** Phần 1 phía trên đã làm xong, không cần đọc lại. Việc chờ BE nằm ở mục "Tự điền dòng phí theo bảng báo giá" đầu file, chưa chia task.

> **Mục tiêu:** Chia các API và màn hình **mới** của nửa sau Flow 6 (`api-contract/flow6.md` Mục 10 → 14: CL1–CL7, EP1, FS1–FS3, RA1–RA4, AU1–AU4 = **19 endpoint**; `screen/flow6-screen-inventory.md` §9 → §16) cho ba người. Cách chia giống `flow4/5-frontend-task-assignment.md` và khớp cấu trúc `src/features/` hiện có của FE: **mỗi người một (hoặc hai) feature, mỗi feature một thư mục riêng, không có người nào giữ phần dùng chung**. Phần 1 ở trên (UC-67 → UC-72, hóa đơn) giữ nguyên.
>
> **Nguồn đối chiếu:** `api-contract/flow6.md` (Mục 10 → 14, quy tắc R18 → R27), `screen/flow6-screen-inventory.md` §9 → §16, ERD V10. Khi UC hoặc screen khác contract thì **FE dùng contract**. UC-62 (biên bản bàn giao) là HO1–HO7 của `flow4.md`, không thuộc phần này.

## P2.1. Cách chia tổng thể

### P2.1.1. Ai làm feature nào

| Thành viên | Feature (thư mục `src/features/`) | API | Màn hình |
| ---------- | --------------------------------- | --- | -------- |
| **Uyên**   | `claim`                           | CL1, CL2, CL3, CL4, CL5, CL6, CL7 (**7**) | §9 Form gửi khiếu nại (Customer); tab "Handover & Claims" và chi tiết khiếu nại của Customer; §10A Danh sách khiếu nại (LM); §10B Chi tiết và giải quyết khiếu nại (LM) |
| **Dương**  | `financial-report` + `management-report` | FS1, FS2, FS3 + RA1, RA2, RA3, RA4 (**7**) | §12 Báo cáo thu chi của chuyến; §13 Báo cáo đúng giờ; §14 Báo cáo sự cố và khiếu nại; §15 Báo cáo thời gian vận chuyển; nút xuất file |
| **Khuyên** | `transport-audit`                 | AU1, AU2, AU3, AU4, EP1 (**5**) | §16 Kho lưu trữ, hồ sơ kiểm toán sáu khối, modal xuất gói (màn lớn nhất); bản rút gọn cho Customer; §11 thông báo hoàn tất chuyến và tải e-POD |

Khuyên có ít API hơn vì §16 là một màn rất nặng (sáu khối dữ liệu, tìm kiếm, modal xuất, thăm dò trạng thái, thêm bản rút gọn cho Customer). Dương có hai feature nhưng cả bốn màn đều chỉ-LM, đều là màn đọc số liệu (bộ lọc, KPI, biểu đồ, bảng) nên dùng lại khung bộ lọc và nút xuất của chính mình. Uyên có bảy API và bốn màn cho hai role (Customer và LM), nhiều trạng thái.

### P2.1.2. Nguyên tắc "không dùng phần của nhau"

1. **Mỗi người sở hữu trọn nhóm API của mình** và mọi màn gọi nhóm đó. Không ai gọi API của người khác.
2. **Không import trang, hook hay `services.ts` của feature khác.** Ba (bốn) feature của Phần 2 hoàn toàn độc lập, không feature nào import feature nào.
3. **Muốn dẫn người dùng sang trang của người khác thì chỉ dùng đường dẫn**, không import: mỗi người khai báo hàm tạo đường dẫn của trang mình trong `src/app/route-config.ts` (như `invoiceDetail`, `invoiceCreate` đang có), người khác import hàm đó từ `route-config.ts`. Trang đích chưa xong thì đường dẫn vẫn bấm được, mở ra trang chưa có nội dung cho đến khi chủ trang làm xong.
4. **Ai làm màn hình dẫn sang thì tự thêm nút ở đó**, người làm trang kia không phải chờ hay làm hộ (mục P2.1.3).
5. **Mỗi người tự thêm dòng của mình** vào `router.tsx` (một dòng `...xxxRoutes`), `route-config.ts` (đường dẫn, tiêu đề header) và `AdminSidebar.tsx` (menu); thông báo thêm một dòng `import "@/features/<feature>/notification-routes"` vào `app/notification-routes.ts`. Ai merge sau giữ cả các dòng của mọi người. (Không ai là chủ riêng của ba file này ở Phần 2.)
6. Chỉ có **một chỗ** hai feature chạm nhau về dữ liệu: dữ liệu điền sẵn vào form hóa đơn (P2.1.4).

### P2.1.3. Lối vào từ màn hình có sẵn của flow khác

Mã **H** là "điểm gắn": chỗ phải **thêm một nút hoặc một tab vào màn hình đã có** của flow khác để người dùng đi vào chức năng mới (Phần 1 có H1–H4 cho hóa đơn). Nút chỉ cần biết đường dẫn của trang đích (qua `route-config.ts`).

| Mã | Màn hình có sẵn | Flow | Ai thêm | Thêm gì | Role |
| -- | --------------- | ---- | ------- | ------- | ---- |
| H5 | Chi tiết Transport Plan (`transport-plan/TransportPlanDetailsPage`) | 3 | **Dương** (chủ trang đó) | Hai nút: **Financial Summary** (trang của Dương) và **Kiểm Toán & Xuất Hồ Sơ** (trang của Khuyên, dùng đường dẫn Khuyên khai báo ở `route-config.ts`). Chỉ là `<Link>`, đặt cạnh các nút hiện có ở đầu trang; không thêm tab (trang này đã có tab General, Personnel, Invoices) | LM |
| H6 | Chi tiết chuyến đang chạy / Transport Details (`ongoing-transport/TransportDetailLayout`, audience `admin`) | 4 | **Dương** (chủ trang đó) | **Cùng hai nút như H5**, đặt ở phần đầu trang (`TransportPageHeader`), không thêm vào thanh tab. Không hiện ở audience `crew` và `customer` | LM |
| H7 | Sidebar quản trị | chung | **Mỗi người thêm mục của mình** | Uyên: **Claims**. Dương: nhóm **Reports & Analytics** (3 mục). Khuyên: **Transport Archive & Audit** | LM |
| H8a | Booking Details của Customer | 1 | **Uyên** | Khối **Handover & Claims** (nút Gửi khiếu nại, danh sách claim của Booking) | CUS |
| H8b | Booking Details của Customer | 1 | **Khuyên** | Mục **Xem lịch sử chuyến** và nút **Tải e-POD** (chuyến đã hoàn tất) | CUS |
| H9 | Thông báo | 8 | **Mỗi người đăng ký của mình** | Uyên: `referenceType` `Claim`. Khuyên: thông báo hoàn tất chuyến, xuất gói xong. Khi BE gửi sẵn `actionUrl` thì dùng luôn | tất cả |

H8a và H8b cùng nằm trên `BookingDetailsPage` nhưng ở hai chỗ khác nhau; mỗi người chỉ thêm đoạn của mình, không sửa phần của nhau. `BookingDetailsPage` hiện là một trang cuộn nhiều khối (không có thanh tab), nên "tab Handover & Claims" trong screen được làm thành một khối riêng (đã chốt 24/10).

**Điều kiện hiện nút ở H5, H6:** cả hai trang đã có `transport.transportId` (TP3 và OT3). Nút Financial Summary ẩn khi chuyến `CANCELLED` (FS1 trả `409 INVALID_TRANSPORT_STATUS`); chuyến chưa `COMPLETED` vẫn vào được, trang đích tự hỏi xem số tạm tính (EXC-01). Nút Kiểm Toán hiện với mọi chuyến đã tạo (AU2 xem được cả chuyến chưa hoàn tất, chỉ việc xuất gói AU3 mới bị từ chối).

### P2.1.3b. Chỗ còn thiếu của các flow trước (đối chiếu code FE ngày 24/10/2026)

Khi đọc `NEW_PROJECT/src` (nhánh đang làm và `origin/dev`) thấy lối vào của Customer đã ghi trong task Flow 4 (mục 1.1 điểm 5, link "Tracking") **chưa có trong code**. Hậu quả: Tab Handovers của Customer đã code xong nhưng Customer không có đường vào, vì không trang nào ngoài danh sách Ongoing Transports của Back Office dẫn tới `ongoing-transport`. Việc này làm cùng lúc với Phần 2 vì cùng chạm trang mà H8a, H8b đang sửa.

Back Office thì **không thêm** nút Live Progress, Handover Records vào Transport Plan Details (H2 của task Flow 4): trang đó đã nhiều nút, và Back Office vào chuyến bằng sidebar "Ongoing Transports" (đã chốt 24/10).

| Mã | Màn hình có sẵn | Flow gốc | Ai thêm | Thêm gì | Role |
| -- | --------------- | -------- | ------- | ------- | ---- |
| H10 | Booking Details của Customer (`BookingDetailsPage`) | 4 | **Uyên** | Nút **Tracking** → `/bookings/{bookingId}/transports/{transportId}` (đường dẫn Flow 4 đã có). Lấy `transportId` từ `booking.transport` (đã có trong `booking/types.ts`); hiện khi `booking.transport != null`. Từ trang đó Customer vào được các tab Overview, Route Tracking, Horse Health, GPS Map, Handovers | CUS |

Vì sao H10 giao cho Uyên: Uyên đã sửa `BookingDetailsPage` ở H4 (khối Invoices) và H8a (khối Handover & Claims), nên thêm nút Tracking là cùng một file, một người sửa. Chỉ là `<Link>`, không import gì từ `ongoing-transport`: dùng hàm đường dẫn khai báo ở `route-config.ts` (hoặc ghép chuỗi đường dẫn như trên).

### P2.1.4. Dữ liệu điền sẵn vào form hóa đơn (chỗ duy nhất hai feature chạm nhau)

Có hai nút mở form tạo hóa đơn; chỉ nút `CREDIT_NOTE` mang theo dòng phí:

| Nút | Ở trang của | Mở form với |
| --- | ----------- | ----------- |
| **Sử dụng đề xuất để lập hóa đơn FINAL** (từ báo cáo thu chi) | Dương | `type = FINAL`, **không mang dòng phí**: BE tự dựng và khóa dòng của `FINAL` (IV2 từ chối `items`), form tự gọi IV1 |
| **Lập hóa đơn bồi thường (Credit Note)** (từ chi tiết khiếu nại) | Uyên | `type = CREDIT_NOTE`, một dòng từ `billing.creditNote.suggestedItem` của CL4 |

Cách làm, không ai gọi API của ai: người làm nút **đã có sẵn dữ liệu** (FS1 hay CL4 đã được trang của họ tải) và đẩy sang form hóa đơn qua `navigate(invoiceCreate(bookingId), { state: { prefill } })`, với hình dạng thống nhất:

```ts
// location.state.prefill; mỗi bên khai báo lại cùng hình dạng, không import nhau
{ type: "FINAL" | "CREDIT_NOTE",
  items?: { itemType: string; description: string; quantity: number; price: number | null; note?: string }[] }  // FINAL: bỏ items
```

Form hóa đơn (`features/invoice`, Phần 1, chủ là Uyên) đọc `location.state?.prefill`: chọn sẵn `type` và điền sẵn dòng phí, người dùng vẫn sửa được. **Không có `state` (tải lại trang) thì form mở trống như bình thường**, LM tự chọn loại và nhập. Với `FINAL`, `state.prefill` chỉ có `type`; dòng phí (gồm phát sinh đã duyệt và dòng trừ cọc) do IV1 trả và chỉ đọc (xác nhận từ code BE, câu 5 ở mục "Tự điền dòng phí theo bảng báo giá" đầu file). `suggestedItems[]` của FS1 chỉ để hiển thị bảng đề xuất.

### P2.1.5. Bảng UC → người làm

| Module | Use case | Tên | FE phụ trách | Feature | API |
| ------ | -------- | --- | ------------ | ------- | --- |
| Claim   | `UC-63` | Submit Handover Claim                     | **Uyên**   | `claim`            | CL1, CL2, CL3, CL4, CL6 |
| Claim   | `UC-64` | Review & Resolve Claim                    | **Uyên**   | `claim`            | CL3, CL4, CL5, CL7 |
| Handover | `UC-65` | Complete Transport (hiệu ứng tự động)    | **Khuyên** | `transport-audit`  | EP1 + route cho thông báo (không có endpoint riêng) |
| Finance | `UC-66` | Transport Financial Summary               | **Dương**  | `financial-report` | FS1, FS2, FS3 |
| Report  | `UC-73` | On-Time Delivery Report                   | **Dương**  | `management-report`| RA1, RA4 |
| Report  | `UC-74` | Incident Frequency & Claim Rate Report    | **Dương**  | `management-report`| RA2, RA4 |
| Report  | `UC-75` | Transit Time & Delay Benchmark Report     | **Dương**  | `management-report`| RA3, RA4 |
| Audit   | `UC-77` | Transport Audit History & Archival Export | **Khuyên** | `transport-audit`  | AU1, AU2, AU3, AU4, EP1 |

### P2.1.6. Cây thư mục

```text
src/features/claim/                # Uyên
  components/  hooks/  pages/  schemas.ts  services.ts  types.ts  routes.tsx  notification-routes.ts  index.ts
src/features/financial-report/     # Dương
  components/  hooks/  pages/  schemas.ts  services.ts  types.ts  routes.tsx  index.ts
src/features/management-report/    # Dương
  components/  hooks/  pages/  schemas.ts  services.ts  types.ts  routes.tsx  index.ts
src/features/transport-audit/      # Khuyên
  components/  hooks/  pages/  schemas.ts  services.ts  types.ts  routes.tsx  notification-routes.ts  index.ts
```

Cấu trúc theo mẫu các feature hiện có (`invoice`, `handover`, `incident-management`). Hiển thị tiền dùng lại `MoneyText` có sẵn trong `features/invoice/components` hoặc `shared` (chỉ import, không sửa); phần còn lại mỗi feature tự viết, kể cả huy hiệu trạng thái và định dạng ngày.

---

## P2.2. Uyên — Feature `claim` (UC-63, UC-64)

### Phạm vi công việc

1. **Customer:** form gửi khiếu nại có đồng hồ đếm ngược 24 giờ; tab "Handover & Claims" trên Booking Details liệt kê khiếu nại của Booking; xem chi tiết và tiến độ; hủy khiếu nại đang `PENDING`.
2. **LM:** danh sách khiếu nại (tìm kiếm, lọc, phân trang); trang chi tiết với dữ liệu đối soát (biên bản bàn giao, sự cố, hóa đơn `FINAL`); chốt kết quả giải quyết hoặc từ chối; xác nhận đã bồi thường xong; hủy.
3. Nút **Lập hóa đơn bồi thường (Credit Note)** mở form hóa đơn (P2.1.4); thêm đọc `location.state.prefill` vào form hóa đơn.

### Màn hình phụ trách

| Mã màn hình | Màn hình | Role | Công việc chính |
| ----------- | -------- | ---- | --------------- |
| screen §9   | Form gửi khiếu nại | CUS | Dữ liệu chỉ đọc từ CL1 (`handover`, `claimDeadline`, `remainingSeconds`) và đồng hồ đếm ngược; nhập `claimType` (8 giá trị DB), `title` (10–200 ký tự), `description`, `requestedCompensationAmount` (số nguyên VND, tùy chọn), `customerNote`, `evidenceNote`; `currency` cố định `VND`; gửi bằng CL2 |
| screen §9   | Khối "Handover & Claims" trên Booking Details (H8a) | CUS | Nút **Gửi Khiếu Nại** chỉ bật khi CL1 `canSubmit = true`; danh sách claim của Booking (CL3 `bookingId=`); mở chi tiết (CL4) |
| screen §10  | Chi tiết khiếu nại của Customer | CUS | CL4 bản Customer: tiến độ, kết quả (`resolution` khi có), nút **Hủy** khi `availableActions` có `CANCEL` |
| screen §10A | Danh sách khiếu nại | LM | CL3: tìm `search`, lọc `claimType` và `status` (nhiều giá trị), `submittedFrom/To`, sắp xếp, phân trang; bấm dòng mở chi tiết |
| screen §10B | Chi tiết khiếu nại + modal giải quyết | LM | CL4: thông tin claim, đối soát biên bản (`horseConditionNote`, `discrepancyNote`), sự cố liên quan, khối `billing` (cảnh báo `FINAL` chưa `PAID`); nút theo `availableActions`: **Xác nhận giải quyết / Từ chối** (CL5), **Đã bồi thường xong** (CL7), **Hủy** (CL6); **Lập hóa đơn bồi thường** khi `billing.creditNote.eligible` |

### Giao diện lập trình phụ trách

| API | Phương thức và đường dẫn | Role | Dùng ở |
| --- | ------------------------ | ---- | ------ |
| CL1 | `GET /api/v1/bookings/{bookingId}/claim-eligibility` | CUS (Booking của mình), LM | Tab Handover & Claims, form gửi |
| CL2 | `POST /api/v1/bookings/{bookingId}/claims`           | CUS | Form gửi khiếu nại |
| CL3 | `GET /api/v1/claims`                                 | LM (tất cả), CUS (của mình) | Danh sách LM; tab của Customer (`bookingId=`) |
| CL4 | `GET /api/v1/claims/{claimId}`                       | LM, CUS (của mình) | Chi tiết (bản LM khác bản Customer) |
| CL5 | `POST /api/v1/claims/{claimId}/resolution`           | LM | Chốt kết quả; từ chối = `resolutionType: NO_COMPENSATION` |
| CL6 | `POST /api/v1/claims/{claimId}/cancel`               | CUS, LM | Hủy khi `PENDING` |
| CL7 | `POST /api/v1/claims/{claimId}/complete`             | LM | `APPROVED → RESOLVED` |

### File thuộc quyền sở hữu của Uyên

```text
src/features/claim/**
src/features/booking/pages/BookingDetailsPage.tsx   # chỉ thêm khối Handover & Claims (H8a) và nút Tracking còn thiếu của Flow 4 (H10)
src/features/invoice/pages/InvoiceFormPage.tsx      # chỉ thêm đọc location.state.prefill (P2.1.4)
```

Thêm vào `route-config.ts`: `claimsList`, `claimDetail(claimId)`, `customerClaimNew(bookingId)`, `customerClaimDetail(bookingId, claimId)`.

### Điều kiện hoàn thành

- Có trạng thái đang tải, rỗng, lỗi và thành công ở mọi màn hình.
- **Vòng đời claim:** `PENDING → APPROVED → RESOLVED`, hoặc `PENDING → REJECTED`, hoặc `PENDING → CANCELLED`. Nút chỉ theo `availableActions` BE trả (`RESOLVE`, `CANCEL`, `COMPLETE`); FE không tự suy từ `status`.
- **Đồng hồ 24 giờ:** tính từ `remainingSeconds`/`claimDeadline` của CL1, về `0` thì khóa nút. `CLAIM_WINDOW_EXPIRED` và `HANDOVER_NOT_COMPLETED` từ CL2 vẫn phải hiển thị đúng (đồng hồ phía FE chỉ là gợi ý, BE là nơi quyết định).
- Form gửi: `title` 10–200 ký tự, `requestedCompensationAmount` > 0 và **không có phần thập phân** ("Amount must be a whole number of VND"); `currency` không cho đổi (`VND`). **Không có upload file** (DB chỉ có `evidenceNote` văn bản).
- CL5: `approvedCompensationAmount` theo `resolutionType`: bắt buộc > 0 với `COMPENSATION`, `PARTIAL_COMPENSATION`, `REFUND`; ẩn/`0` với `NO_COMPENSATION`, `SERVICE_RECOVERY`; tùy chọn với `OTHER`. `resolutionSummary` 10–2000 ký tự. `correctiveAction`, `internalNote` chỉ LM thấy. Từ chối là một nút riêng gửi `NO_COMPENSATION` và yêu cầu nhập căn cứ ở `resolutionSummary`.
- CL5, CL6, CL7 gửi `lastUpdatedAt`; `409 CLAIM_MODIFIED` hiển thị hộp thoại tải lại; xử lý `CLAIM_ALREADY_RESOLVED`, `INVALID_CLAIM_STATUS`.
- Khối `billing` (chỉ LM): hiện cảnh báo `FINAL` chưa `PAID` theo `billing.warning`; nút Credit Note chỉ bật khi `billing.creditNote.eligible = true`, ngược lại hiển thị `blockedReason` (`CLAIM_NOT_APPROVED`, `NO_COMPENSATION_APPROVED`, `FINAL_NOT_PAID`). FE không tự tính điều kiện.
- Customer chỉ thấy field của bản Customer (không có `correctiveAction`, `internalNote`, khối `billing`). Role TS/RC/Driver/Escort không có menu Claims (BE trả `403`).
- Khiếu nại không tự `RESOLVED` khi hóa đơn `CREDIT_NOTE` được thanh toán: LM phải bấm CL7.
- Khối Handover & Claims (H8a) chỉ hiện cho Customer, nằm ở chỗ riêng trong `BookingDetailsPage`, không đụng khối Invoices (H4) hay đoạn của Khuyên (H8b).
- Nút Tracking (H10) trên Booking Details của Customer hiện khi `booking.transport != null`, mở đúng `/bookings/{bookingId}/transports/{transportId}`; từ đó Customer vào được Tab Handovers của Flow 4.
- Thông báo: đăng ký `Claim` trong `notification-routes.ts` (LM → `claimDetail`, Customer → `customerClaimDetail` khi có `bookingId`).

---

## P2.3. Dương — Features `financial-report` và `management-report` (UC-66, UC-73, UC-74, UC-75)

### Phạm vi công việc

1. **Thu chi của chuyến (UC-66):** trang Financial Summary của một Transport: 4 ô KPI, bảng đối soát, bảng dòng phí gợi ý, ghi chú đánh giá, nút Refresh, nút sang form `FINAL`; hai nút (Financial Summary, Kiểm Toán) ở cả Transport Plan Details (H5) và Transport Details (H6).
2. **Ba báo cáo quản trị (UC-73/74/75):** OTD, Sự cố và khiếu nại, Thời gian vận chuyển; mỗi báo cáo có bộ lọc, KPI so kỳ trước, biểu đồ, bảng chi tiết phân trang; nút xuất Excel/PDF (RA4).

### Màn hình phụ trách

| Mã màn hình | Màn hình | Role | Công việc chính |
| ----------- | -------- | ---- | --------------- |
| screen §12  | Financial Summary | LM | FS1: 4 KPI (`totalInvoicedAmount`, `totalPaidAmount`, `totalEmergencyCost`, `outstandingAmount`), `suggestedItems[]`, `reconciliation` (cờ vàng khi `hasMismatch`), `isProvisional`/`warnings`; **Refresh** (FS2); **Lưu ghi chú** (FS3, gửi `lastUpdatedAt`); **Sử dụng đề xuất để lập hóa đơn FINAL** (P2.1.4) |
| screen §13  | Báo cáo tỷ lệ đúng giờ (OTD) | LM | RA1: bộ lọc, KPI có `previous`/`change`, biểu đồ xu hướng, biểu đồ tròn mức trễ, biểu đồ cột nguyên nhân, bảng chuyến trễ (`bucket=ON_TIME` để xem chuyến đúng giờ) |
| screen §14  | Báo cáo sự cố và khiếu nại | LM | RA2: bộ lọc (kể cả `category` sự cố), KPI, phân bổ loại sự cố, phân bổ loại khiếu nại, bảng sự cố trong kỳ (kèm `claimCode` nếu có) |
| screen §15  | Báo cáo thời gian vận chuyển và độ trễ | LM | RA3: hai chỉ số cốt lõi (tỷ lệ thực tế/ước tính, số ngày đến muộn trung bình, giá trị âm là đến sớm), bảng đối chiếu theo tuyến |

### Giao diện lập trình phụ trách

| API | Phương thức và đường dẫn | Role | Dùng ở |
| --- | ------------------------ | ---- | ------ |
| FS1 | `GET /api/v1/transports/{transportId}/financial-report`          | LM | Financial Summary |
| FS2 | `POST /api/v1/transports/{transportId}/financial-report/refresh` | LM | Nút Refresh |
| FS3 | `PATCH /api/v1/transports/{transportId}/financial-report`        | LM | Lưu ghi chú đánh giá |
| RA1 | `GET /api/v1/reports/on-time-delivery`                           | LM | §13 |
| RA2 | `GET /api/v1/reports/incident-claim-frequency`                   | LM | §14 |
| RA3 | `GET /api/v1/reports/transit-time`                               | LM | §15 |
| RA4 | `GET /api/v1/reports/{reportType}/export?format=xlsx\|pdf`       | LM | Nút xuất của cả ba báo cáo (trả **file nhị phân**, không có envelope JSON) |

Dương còn **đọc** để nạp ô lọc (hàm GET nhỏ trong `services.ts` của `management-report`): danh sách tuyến (Flow 3 ROT1) và đối tác vận chuyển (Flow 3 PV1).

### File thuộc quyền sở hữu của Dương

```text
src/features/financial-report/**
src/features/management-report/**
src/features/transport-plan/**                 # chỉ thêm hai nút Financial Summary, Kiểm Toán (H5) vào Transport Plan Details
src/features/ongoing-transport/**              # chỉ thêm hai nút Financial Summary, Kiểm Toán ở Transport Details (H6)
```

Thêm vào `route-config.ts`: `transportFinancialSummary(transportId)`, `reportOnTimeDelivery`, `reportIncidentClaim`, `reportTransitTime`.

### Điều kiện hoàn thành

- Có trạng thái đang tải, rỗng, lỗi và thành công ở mọi màn hình. Báo cáo không có dữ liệu trong khoảng vẫn trả `200` với KPI `0`/`null` và `items: []` → hiển thị trạng thái rỗng của screen, không coi là lỗi.
- **Bộ lọc báo cáo (RA1–RA4):** `dateFrom`, `dateTo` bắt buộc (`YYYY-MM-DD`, UTC, khoảng ≤ 366 ngày, mặc định tháng hiện tại); `originCountry`, `destinationCountry`, `routeId`, `transportProviderId` tùy chọn. **Các tham số lọc của RA4 phải đúng bằng bộ lọc đang xem** để file xuất khớp màn hình. Sai khoảng ngày → hiển thị `400 VALIDATION_ERROR`.
- KPI hiển thị `value`, so với `previous` và `change`; `change = null` khi kỳ trước không có dữ liệu thì hiện "—", không hiện `0`.
- **RA4 trả file:** tải bằng blob theo `Content-Disposition`; khi lỗi, BE trả JSON envelope lỗi nên FE đọc `errorCode` (đặc biệt `EXPORT_TOO_LARGE` khi vượt 10.000 dòng: hướng người dùng thu hẹp bộ lọc; `NO_DATA_TO_EXPORT` khi khoảng lọc không có dữ liệu).
- **Financial Summary:** `isProvisional = true` (chuyến chưa `COMPLETED`, mở bằng `allowProvisional=true` sau khi người dùng xác nhận `TRANSPORT_NOT_COMPLETED`) thì hiện nhãn "Tạm tính"; `reconciliation.hasMismatch` hiện cờ vàng và danh sách giao dịch lệch, **không chặn** thao tác; FS3 gửi `lastUpdatedAt`, `409 FINANCIAL_REPORT_MODIFIED` hiển thị hộp thoại tải lại.
- **Số tiền chỉ `VND`, số nguyên**, định dạng theo `currency` BE trả.
- Công thức đã chốt, FE chỉ hiển thị: **thu = `FINAL` + `SUPPLEMENTARY`** (không gồm `DEPOSIT`, `QUOTATION`, `CREDIT_NOTE`; `FINAL` đã trừ cọc nên không cộng tiền cọc lần nữa), **chi = chi phí khẩn cấp đã duyệt**.
- Chỉ LM vào được; role khác BE trả `403`, không hiển thị menu.
- Hai nút Financial Summary và Kiểm Toán (H5, H6) có ở **cả** Transport Plan Details và Transport Details, cùng điều kiện hiện (xem P2.1.3).
- Biểu đồ dùng thư viện biểu đồ **đã có trong repo**; nếu chưa có thì Dương chọn một thư viện và báo cả nhóm trước khi cài.

---

## P2.4. Khuyên — Feature `transport-audit` (UC-65, UC-77)

### Phạm vi công việc

1. **Kiểm toán (UC-77):** kho lưu trữ chuyến có tìm kiếm; hồ sơ kiểm toán sáu khối với dòng thời gian; modal xuất gói (ZIP/PDF, chế độ thường hoặc bảo hiểm) và thăm dò trạng thái; bản rút gọn cho Customer.
2. **Hoàn tất chuyến (UC-65):** không có endpoint riêng. Làm tải e-POD (EP1) và đăng ký đường dẫn cho các thông báo hoàn tất chuyến, xuất gói xong.

### Màn hình phụ trách

| Mã màn hình | Màn hình | Role | Công việc chính |
| ----------- | -------- | ---- | --------------- |
| screen §16  | Kho lưu trữ chuyến (Transport Archive) | LM | AU1: ô tìm kiếm đa năng (số vi mạch, số hộ chiếu, tên ngựa, mã Booking, mã chuyến), lọc ngày hoàn tất và quốc gia, danh sách chuyến, phân trang; bấm dòng mở hồ sơ |
| screen §16  | Hồ sơ kiểm toán của chuyến | LM | AU2 `viewMode = FULL`: sáu khối (đơn hàng và khách hàng, lý lịch ngựa, kế hoạch và điều phối, hồ sơ pháp lý, vận hành và y tế, tài chính và khiếu nại) cùng `timeline` gộp theo thời gian |
| screen §16  | Modal xuất gói hồ sơ | LM | AU3 (`format`: ZIP hoặc PDF; `mode`: thường hoặc `INSURANCE`) trả `202`; thăm dò AU4 mỗi 3–5 giây khi `QUEUED`/`PROCESSING`; `READY` thì hiện `downloadUrl`, `sizeBytes`, `sha256`; `FAILED`/`EXPIRED` có thông báo và nút thử lại |
| screen §16  | Lịch sử chuyến rút gọn (H8b) | CUS | AU2 `viewMode = CUSTOMER`: từ Booking Details → chuyến đã hoàn tất → "Xem lịch sử chuyến"; không hiển thị chi phí nội bộ, ghi chú nội bộ; nút **Tải e-POD** (EP1) |
| screen §11  | Thông báo hoàn tất chuyến | mọi role nhận | Đường dẫn và nút nhanh theo role (Customer: **Tải biên bản e-POD**, **Xem chi tiết đơn hàng**; LM: **Mở báo cáo thu chi**, **Lập hóa đơn Final**). Hộp thông báo thuộc Flow 8; Flow 6 chỉ cần đường dẫn đúng |

### Giao diện lập trình phụ trách

| API | Phương thức và đường dẫn | Role | Dùng ở |
| --- | ------------------------ | ---- | ------ |
| AU1 | `GET /api/v1/transport-archive`                         | LM | Kho lưu trữ |
| AU2 | `GET /api/v1/transports/{transportId}/audit`            | LM (đủ), CUS (rút gọn) | Hồ sơ kiểm toán |
| AU3 | `POST /api/v1/transports/{transportId}/audit-exports`   | LM | Nút Xuất hồ sơ |
| AU4 | `GET /api/v1/audit-exports/{exportId}`                  | LM | Thăm dò và tải gói |
| EP1 | `GET /api/v1/handover-records/{handoverRecordId}/epod`  | LM, RC, TS, DRV/ESC (được phân công), CUS (`PICKUP`, `DELIVERY` của Booking mình) | Nút Tải e-POD (**file PDF, không có envelope**) |

### File thuộc quyền sở hữu của Khuyên

```text
src/features/transport-audit/**
src/features/booking/pages/BookingDetailsPage.tsx   # chỉ thêm mục "Xem lịch sử chuyến" và nút Tải e-POD (H8b)
```

Thêm vào `route-config.ts`: `transportArchive`, `transportAudit(transportId)`, `customerTransportHistory(bookingId, transportId)`.

### Điều kiện hoàn thành

- Có trạng thái đang tải, rỗng, lỗi và thành công ở mọi màn hình.
- **AU1/AU2:** Customer xem chuyến của Booking khác → `404 TRANSPORT_NOT_FOUND`; chuyến chưa `COMPLETED` vẫn xem được hồ sơ (phục vụ tra cứu) nhưng AU3 trả `409 INVALID_TRANSPORT_STATUS` → ẩn/khóa nút xuất. `timeline` đã áp ẩn/hiện theo role, FE hiển thị theo `viewMode`, **không tự lọc**.
- **AU3/AU4:** xuất chạy nền. Thăm dò AU4 mỗi 3–5 giây khi `QUEUED`/`PROCESSING`, dừng khi `READY`/`FAILED`/`EXPIRED`; `downloadUrl` là URL ký sẵn hạn 24 giờ, hết hạn thì gọi lại AU4 lấy URL mới; hiển thị `sha256`. Gói rất lớn (> 500 MB) BE gửi link qua email, FE chỉ hiển thị thông báo của BE, không giả định thời gian.
- **EP1:** tải bằng blob; lỗi trả JSON envelope nên đọc `errorCode`.
- Thông báo hoàn tất chuyến: `ActionUrl` của LM mở `/admin/transports/:transportId/financial-summary` (trang của Dương, dùng `transportFinancialSummary` từ `route-config.ts`); của RC mở `/admin/ongoing-transports/:transportId`; của TS mở `/admin/transports/:transportId`.
- Chỉ LM vào kho lưu trữ và xuất; Customer chỉ vào bản rút gọn của Booking mình; role còn lại không có menu.

---

## P2.5. Quy tắc tránh xung đột khi gộp mã

| File hoặc khu vực | Người sở hữu duy nhất | Quy tắc |
| ----------------- | --------------------- | ------- |
| `src/features/claim/**` | Uyên | Hai người còn lại không sửa |
| `src/features/financial-report/**`, `src/features/management-report/**` | Dương | Hai người còn lại không sửa |
| `src/features/transport-audit/**` | Khuyên | Hai người còn lại không sửa |
| `src/app/router.tsx`, `src/app/route-config.ts`, `AdminSidebar.tsx`, `src/app/notification-routes.ts` | Mỗi người thêm phần của feature mình | Một dòng route, hàm đường dẫn, tiêu đề header, menu, import thông báo; ai merge sau giữ cả các dòng của mọi người |
| `BookingDetailsPage.tsx` | Uyên (khối Claims, nút Tracking), Khuyên (lịch sử chuyến, e-POD) | Mỗi người chỉ thêm đoạn của mình, ở các chỗ khác nhau |
| `InvoiceFormPage.tsx` | Uyên | Chỉ thêm đọc `location.state.prefill` (P2.1.4) |
| `ongoing-transport/**` (Transport Details) | Dương | Dương thêm cả hai nút Financial Summary và Kiểm Toán (H6); Khuyên chỉ khai báo đường dẫn |
| `transport-plan/**` | Dương | Chỉ thêm hai nút Financial Summary, Kiểm Toán (H5) |

### Quy tắc import giữa các feature

- Bốn feature của Phần 2 **không import nhau**; chỉ import từ `shared/`, `app/route-config.ts` và các thành phần dùng chung có sẵn.
- Mọi lời gọi máy chủ đi qua `services.ts` của feature; mỗi endpoint chỉ **owner** gọi. Cần đọc dữ liệu của flow khác (ví dụ danh sách tuyến) thì dùng hàm GET nhỏ trong `services.ts` của chính feature.
- Không tạo `types.ts`/`services.ts` chung cho cả Phần 2. Enum và DTO dùng đúng tên trong `api-contract/flow6.md` (`claim_status`, `claim_type`, `claim_resolution_type`, `incident_category`…).
- Nhánh và PR theo `RULESET.md` (tiền tố `feat/`).

---

## P2.6. Quyết định chung cho cả ba người (Phần 2)

- **Contract là nguồn chuẩn.** Tên field dùng camelCase của contract, không dùng tên cột trong screen (`claim_code` → `claimCode`, `requested_compensation_amount` → `requestedCompensationAmount`).
- **Tiền tệ cố định `VND`, số nguyên** ở khiếu nại, thu chi, báo cáo. Không có chọn `EUR`.
- **Nút hành động theo `availableActions`** (claim) và theo quyền role; FE không tự suy từ `status`.
- **Chống ghi đè:** gửi `lastUpdatedAt` ở CL5, CL6, CL7, FS3; gặp `409 *_MODIFIED` thì hộp thoại tải lại.
- **Xử lý lỗi theo `errorCode`**, hiển thị `message`/`errors[]` của BE.
- **File nhị phân (EP1, RA4)** không có envelope JSON; khi lỗi mới có JSON. AU4 trả URL ký sẵn trong envelope bình thường.
- **Ngày lọc báo cáo tính theo UTC.** Hiển thị cho người dùng theo múi giờ trình duyệt, nhưng gửi `YYYY-MM-DD` đúng quy ước contract.
- **Không có upload bằng chứng khiếu nại** (chỉ `evidenceNote` văn bản); **không xuất PDF hóa đơn**; **không có hoàn tiền**.

---

## P2.7. Thứ tự triển khai

### Giai đoạn 1 — Thống nhất điểm nối (ngắn)

1. Cả nhóm chốt bảng đường dẫn ở P2.8. Mỗi người thêm hàm đường dẫn của trang mình vào `route-config.ts` ngay, kèm trang tạm, để người khác có chỗ dẫn sang.
2. Dương và Uyên chốt hình dạng `prefill` ở P2.1.4 (đã ghi sẵn, chỉ cần đồng ý).

### Giai đoạn 2 — Phát triển song song bằng mock, không chờ nhau

- Uyên: `claim` (CL1–CL7), tab Claims, đọc `prefill` ở form hóa đơn.
- Dương: `financial-report` (FS1–FS3) rồi `management-report` (RA1–RA4; làm xong OTD thì hai báo cáo còn lại dùng lại khung bộ lọc và xuất).
- Khuyên: `transport-audit` (AU1–AU4, EP1), lịch sử chuyến cho Customer, đăng ký thông báo.

### Giai đoạn 3 — Kiểm tra liên kết chéo (chỉ kiểm thử, không sửa code của nhau)

1. Luồng khiếu nại: Booking Details → Handover & Claims → gửi (CL1, CL2) → LM mở Claims (CL3, CL4) → chốt (CL5) → Lập Credit Note (form hóa đơn điền sẵn) → phát hành → đã trả → "Đã bồi thường xong" (CL7).
2. Luồng thu chi: hoàn tất chuyến → thông báo LM → Financial Summary (FS1) → Refresh (FS2) → "Sử dụng đề xuất" → form `FINAL` (dòng do server dựng, chỉ đọc) → phát hành.
3. Luồng báo cáo: đổi bộ lọc → số liệu và biểu đồ khớp → Xuất (RA4) khớp bộ lọc.
4. Luồng kiểm toán: Kho lưu trữ → hồ sơ → Xuất → thăm dò → tải gói; Customer xem bản rút gọn và tải e-POD.
5. Phân quyền: Customer không vào `/admin/*`; TS, RC, Driver, Escort không có menu Claims, Reports, Archive (BE trả `403`).
6. Tải lại trang ở form hóa đơn sau khi bấm nút điền sẵn: form mở trống, không lỗi.

---

## P2.8. Đường dẫn trang đề xuất (để chốt)

| Trang | Đường dẫn đề xuất | Role | Feature |
| ----- | ----------------- | ---- | ------- |
| Danh sách khiếu nại | `/admin/claims` | LM | `claim` |
| Chi tiết khiếu nại (LM) | `/admin/claims/:claimId` | LM | `claim` |
| Form gửi khiếu nại | `/bookings/:bookingId/claims/new` | CUS | `claim` |
| Chi tiết khiếu nại (Customer) | `/bookings/:bookingId/claims/:claimId` | CUS | `claim` |
| Tab "Handover & Claims" của Customer | `/bookings/:bookingId?tab=claims` (trang đã có) | CUS | `claim` |
| Financial Summary | `/admin/transports/:transportId/financial-summary` | LM | `financial-report` |
| Báo cáo OTD | `/admin/reports/on-time-delivery` | LM | `management-report` |
| Báo cáo sự cố và khiếu nại | `/admin/reports/incident-claim-frequency` | LM | `management-report` |
| Báo cáo thời gian vận chuyển | `/admin/reports/transit-time` | LM | `management-report` |
| Kho lưu trữ chuyến | `/admin/transport-archive` | LM | `transport-audit` |
| Hồ sơ kiểm toán của chuyến (LM) | `/admin/transports/:transportId/audit` | LM | `transport-audit` |
| Lịch sử chuyến rút gọn (Customer) | `/bookings/:bookingId/transports/:transportId/history` | CUS | `transport-audit` |

Hai đường dẫn `/admin/claims/:claimId` và `/admin/transports/:transportId/financial-summary` trùng `ActionUrl` mà contract đề xuất cho thông báo (BE ghi cứng), nên cần chốt sớm.

---

## P2.9. Thẻ kỹ thuật bổ sung nên có trên board

| Thẻ kỹ thuật | Owner | Lý do không gắn riêng vào một UC |
| ------------ | ----- | -------------------------------- |
| Route, menu và hàm đường dẫn của feature mình (`router.tsx`, `route-config.ts`, `AdminSidebar.tsx`) | **Mỗi người** | Một dòng mỗi file, như Flow 4/5 |
| Đọc `location.state.prefill` ở form hóa đơn | **Uyên** | Giao giữa Phần 1 và Phần 2 |
| Hai nút Financial Summary, Kiểm Toán ở Transport Plan Details (H5) và Transport Details (H6) | **Dương** | Giao giữa Flow 3/4 và Flow 6 |
| Khối Handover & Claims (H8a) và nút Tracking còn thiếu của Flow 4 (H10) trong Booking Details | **Uyên** | Giao giữa Flow 1/4 và Flow 6 |
| Mục lịch sử chuyến và nút Tải e-POD trong Booking Details (H8b) | **Khuyên** | Giao giữa Flow 1 và Flow 6 |
| Đăng ký thông báo (`notification-routes.ts`) | **Uyên** (Claim), **Khuyên** (hoàn tất chuyến, xuất gói) | Flow 8 chỉ giữ hộp thư |
| Khung bộ lọc ngày và nút xuất dùng cho ba báo cáo | **Dương** | Dùng chung RA1–RA4 |
| Cập nhật `flow6-screen-inventory.md`: thêm mã `SCR-F6-xxx` cho §9 → §16 | Cả nhóm chọn một người | Inventory chưa có mã và còn lệch contract (§9 → §16) |
