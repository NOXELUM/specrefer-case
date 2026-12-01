# API Contract — Flow 6: Tài chính, Khiếu nại & Báo cáo (Invoice, Payment, Claim, Report, Audit)

## Mục lục

- [Tự điền dòng phí theo bảng báo giá: BE đã làm, còn vài điểm mở](#tự-điền-dòng-phí-theo-bảng-báo-giá-be-đã-làm-còn-vài-điểm-mở) — *đã áp dụng, còn vài điểm mở*
- [Thay đổi ở API cũ so với bản trước 21/10/2026](#thay-đổi-ở-api-cũ-so-với-bản-trước-21102026--be-và-fe-đọc-trước)
- [Chờ BE cập nhật DB (chưa xài được)](#chờ-be-cập-nhật-db-chưa-xài-được)
- [Field BE tính khi trả response](#field-be-tính-khi-trả-response-không-lưu-db--be-đọc-trước)
- [Thông báo mà BE tự ghi](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint--be-đọc-trước)
- [0. Quy ước chung](#0-quy-ước-chung)
- [1. Tài liệu khác cần cập nhật](#1-tài-liệu-khác-cần-cập-nhật)
- [2. Quy tắc nghiệp vụ & state machine](#2-quy-tắc-nghiệp-vụ--state-machine)
- [3. Object dùng chung](#3-object-dùng-chung)
- [4. Lập & sửa hóa đơn nháp (UC-67)](#4-lập--sửa-hóa-đơn-nháp-uc-67) — *nửa đầu, đã làm*
- [5. Xem hóa đơn (UC-69)](#5-xem-hóa-đơn-uc-69) — *nửa đầu, đã làm*
- [6. Phát hành hóa đơn (UC-68)](#6-phát-hành-hóa-đơn-uc-68) — *nửa đầu, đã làm*
- [7. Thanh toán & ghi nhận thanh toán (UC-70)](#7-thanh-toán--ghi-nhận-thanh-toán-uc-70) — *nửa đầu, đã làm*
- [8. Hủy / điều chỉnh hóa đơn (UC-71)](#8-hủy--điều-chỉnh-hóa-đơn-uc-71) — *nửa đầu, đã làm*
- [9. Lịch sử trạng thái hóa đơn (UC-72)](#9-lịch-sử-trạng-thái-hóa-đơn-uc-72) — *nửa đầu, đã làm*
- [10. Khiếu nại (UC-63, UC-64)](#10-khiếu-nại-uc-63-uc-64) — *nửa sau, MỚI*
- [11. Hoàn tất chuyến: hiệu ứng bổ sung (UC-65)](#11-hoàn-tất-chuyến-hiệu-ứng-bổ-sung-uc-65) — *nửa sau, MỚI*
- [12. Tổng hợp thu chi của chuyến (UC-66)](#12-tổng-hợp-thu-chi-của-chuyến-uc-66) — *nửa sau, MỚI*
- [13. Báo cáo quản trị (UC-73, UC-74, UC-75)](#13-báo-cáo-quản-trị-uc-73-uc-74-uc-75) — *nửa sau, MỚI*
- [14. Lịch sử và hồ sơ kiểm toán (UC-77)](#14-lịch-sử-và-hồ-sơ-kiểm-toán-uc-77) — *nửa sau, MỚI*
- [15. Mapping UC → API](#15-mapping-uc--api)

---

## Phần nào đã làm, phần nào mới

Contract chia **hai nửa**. Nửa đầu BE và FE đã làm từ trước. Nửa sau mới thêm ngày 21/10/2026 và chốt ngày 23/10/2026.

| Nửa | Mục | Use case | API | Trạng thái |
| --- | --- | -------- | --- | ---------- |
| **Nửa đầu — hóa đơn và thanh toán** | [Mục 4–9](#4-lập--sửa-hóa-đơn-nháp-uc-67) | UC-67 → UC-72 | **IV1–IV12** (12 API) | **Đã làm từ trước.** Chỉ có 3 thay đổi hành vi, xem [Thay đổi ở API cũ](#thay-đổi-ở-api-cũ-so-với-bản-trước-21102026--be-và-fe-đọc-trước) |
| **Nửa sau — mới** | [Mục 10](#10-khiếu-nại-uc-63-uc-64) | UC-63, UC-64 | **CL1–CL7** (7 API) | Mới |
| | [Mục 11](#11-hoàn-tất-chuyến-hiệu-ứng-bổ-sung-uc-65) | UC-65 | **EP1** (1 API) + bổ sung vào HO5 `DELIVERY` của `flow4.md` | Mới |
| | [Mục 12](#12-tổng-hợp-thu-chi-của-chuyến-uc-66) | UC-66 | **FS1–FS3** (3 API) | Mới |
| | [Mục 13](#13-báo-cáo-quản-trị-uc-73-uc-74-uc-75) | UC-73, UC-74, UC-75 | **RA1–RA4** (4 API) | Mới |
| | [Mục 14](#14-lịch-sử-và-hồ-sơ-kiểm-toán-uc-77) | UC-77 | **AU1–AU4** (4 API) | Mới |

Tổng cộng **31 API** = 12 cũ + 19 mới. Phần chung dùng cho cả hai nửa: Mục 0 (quy ước), Mục 2 (quy tắc nghiệp vụ, **R1–R17 của nửa đầu, R18–R27 mới**), Mục 3 (object dùng chung, **3.1–3.2 hóa đơn cũ, 3.5–3.7 mới**), Mục 15 (mapping). UC-62 (biên bản bàn giao) không thuộc file này mà nằm ở `flow4.md` HO1–HO7.

---

> **Căn cứ:** Physical ERD **V10** (bản mới nhất, `dbdiagram/racehorse_transport_physical_erd_final_v10.dbml`). Các bảng của Flow 6 (`Invoice`, `InvoiceItem`, `Receipt`, `InvoiceStatusHistory`, `FinancialReport`, `Claim`, `ClaimResolution`) **không đổi từ V8 đến V10**; V10 chỉ thêm field cho Flow 5 (sự cố, chi phí khẩn cấp, `IncidentPhoto`). Đã đọc: các bảng trên, thêm `Booking`, `Customer`, `Employee`, `Account`, `Transport`, `TransportPlan`, `Notification`, `AccountNotification`, `OutboxMessage`) + UC-63 → UC-77 (`use-case/use-case-details/flow6/`; UC-67 → UC-72 là bản refine 2026-10-12) + `screen/flow6-screen-inventory.md` (§1–16) + quy ước của `api-contract/flow1.md`, `flow2.md`, `flow3.md` + các quyết định team đã chốt 2026-10-12.
>
> **Nguyên tắc:** DB V10 là nguồn chuẩn. **Mọi enum trong contract dùng đúng giá trị DB, không tự thêm giá trị.** Field/enum mà BE chưa thêm vào DB được gom ở bảng [Chờ BE cập nhật DB](#chờ-be-cập-nhật-db-chưa-xài-được) ngay bên dưới và đánh dấu **⏳** ở mọi chỗ dùng.
>
> **Phạm vi:** UC-63 → UC-77 của thư mục `flow6/`, chia hai nửa. **Nửa đầu (Mục 4–9):** hóa đơn và thanh toán, UC-67 → UC-72. **Nửa sau (Mục 10–14):** khiếu nại UC-63 và UC-64, hiệu ứng hoàn tất chuyến UC-65, tổng hợp thu chi UC-66, báo cáo quản trị UC-73 → UC-75, kiểm toán UC-77. **UC-62 (biên bản bàn giao) không nằm ở đây:** đó là `flow4.md` HO1–HO7; Mục 11 chỉ ghi phần UC-65 còn thiếu so với HO5. DB đặt nhóm bảng hóa đơn dưới nhãn "FLOW 5 - FINANCE"; contract này theo tên thư mục use case là **Flow 6**.
>
> **Cập nhật 16/10/2026 (`flow4.md` mục X15):** hệ thống chỉ dùng **VND, số nguyên**. Request IV2/IV3/IV8 **không còn `currency`** (BE luôn lưu `VND`; nếu client vẫn gửi thì bị bỏ qua); mọi số tiền trong response là số nguyên (`long`), `quantity` là số nguyên ≥ 1; không còn `CURRENCY_MISMATCH`; cổng thanh toán là **SePay**. Các chỗ còn ghi `EUR`, làm tròn 2 chữ số hay CPay bên dưới đã được sửa theo quy tắc này.
>
> **Cập nhật 21/10/2026 (nửa sau của Flow 6):** thêm 19 endpoint (CL1–CL7, EP1, FS1–FS3, RA1–RA4, AU1–AU4), quy tắc R18 → R27 và 3 hạng mục DB tùy chọn P-05 → P-07. **Mục 4–9 (IV1–IV12) có 3 thay đổi về hành vi so với bản trước 21/10/2026** (IV8, IV11, và cách tính thuế `CREDIT_NOTE` ở IV2/IV3/IV6): xem [Thay đổi ở API cũ](#thay-đổi-ở-api-cũ-so-với-bản-trước-21102026--be-và-fe-đọc-trước). Ngoài 3 chỗ đó không có endpoint, field hay mã lỗi nào của IV1–IV12 bị đổi. **Không còn điểm mở nào:** mọi điểm cần team chốt (mã `O-F6-01` → `O-F6-21`) đã chốt ngày 23/10/2026 và đã đưa vào nội dung bên dưới. Mã `O-F6-xx` trong ngoặc ở các mục chỉ là nhãn của quyết định đó. Các UC chỉ-đọc/báo cáo (RA, AU) không ghi DB; xem Mục 10–14. **BE và FE lưu ý: UC-62 và UC-65 dùng chung `flow4.md` HO5 (không có endpoint riêng cho UC-65).** Flow 6 chỉ bổ sung vào HO5 `DELIVERY`: thêm `effects.hasDiscrepancy` và `effects.releasedVehicles`, xe có thể vào `MAINTENANCE`, đổi nội dung thông báo LM/RC, thêm thông báo cho TS, email Customer có link e-POD, tạo `FinancialReport` sau commit. Chi tiết và bảng đối chiếu ở [Mục 11](#11-hoàn-tất-chuyến-hiệu-ứng-bổ-sung-uc-65); API mới duy nhất của UC-65 là EP1 (tải e-POD PDF).
>
> **Cập nhật 23/10/2026 (BE, nhánh `fix/219-align-invoice-with-flow6-contract`):** đưa phần hóa đơn của contract về khớp code BE. (1) **Dòng phí của `QUOTATION` (1–9 ngựa), `DEPOSIT`, `FINAL` do server tự dựng** theo công thức báo giá (R28): client **không gửi `items`** (`422 INVOICE_ITEMS_GENERATED`), thêm `transitDays` ở IV1/IV2/IV3, thêm mã lỗi `QUOTATION_REQUIRED`, `PENDING_EMERGENCY_COSTS`, `HORSE_COUNT_UNSUPPORTED`, `INVOICE_SOURCE_CHANGED`; `FINAL` tự gồm chi phí khẩn cấp đã duyệt (R16). (2) **`dueDate` là ngày giờ ISO 8601 UTC** thay cho chỉ ngày, không được ở quá khứ (R29). (3) **Job quá hạn chạy mỗi giờ**, so theo thời điểm, báo Customer (web + email) và LM (R13; riêng `CREDIT_NOTE` chỉ báo LM). (4) Receipt `PENDING` không bị chuyển `FAILED` ở IV8/IV11, IV11 dùng lại và trả `200` (O-F6-01) và thuế `CREDIT_NOTE` bằng 0 (R8): BE đã làm đúng như contract mô tả. Bảng giá, công thức và ví dụ số ở `Backend.Everything/clear-flow/COST_ESTIMATION_PROPOSAL.md`; các job nền ở `BACKGROUND_JOBS.md` cùng thư mục.
>
> **Thông báo:** Flow 6 không có endpoint thông báo. IV7, IV8, IV9, IV12, job quá hạn (và CL2, CL5, CL6, AU3, HO5 `DELIVERY` ở nửa sau) phải tự ghi `Notification`; xem [bảng Thông báo](#thông-báo-mà-be-tự-ghi-trong-các-api-không-có-endpoint--be-đọc-trước).

## Tự điền dòng phí theo bảng báo giá: BE đã làm, còn vài điểm mở

> **Nguồn:** `Backend.Everything/clear-flow/COST_ESTIMATION_PROPOSAL.md`. BE đã cập nhật contract này ngày 23–24/10/2026 (nhánh `fix/219-align-invoice-with-flow6-contract`: Mục 4–6, R16, R28, R29, bảng lỗi) và code đã có trên BE `dev`. Ngày 26/10/2026 đã đọc code BE `origin/dev` (`InvoiceService/Quotation.cs`, `Queries.cs`, `Commands.cs`, `FinancialReportService/Build.cs`) để trả lời các câu hỏi cũ; nội dung contract hiện **khớp code**.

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

## Thay đổi ở API cũ so với bản trước 21/10/2026 — BE và FE đọc trước

Chỉ liệt kê chỗ **đổi hành vi** của IV1–IV12 (Mục 4–9). Cả ba đều theo quyết định của team ngày 23/10/2026.

| # | API | Trước | Sau | Ai phải sửa |
| - | --- | ----- | --- | ----------- |
| 1 | **IV8** ghi nhận thanh toán thủ công | Các `Receipt` `PENDING` còn lại của hóa đơn chuyển `FAILED` | Các `Receipt` `PENDING` **giữ nguyên**, không chuyển `FAILED`. Webhook của chúng tới sau thì chỉ ghi log vì hóa đơn đã `PAID` (IV12) | BE |
| 2 | **IV11** thanh toán ngay | Mỗi lần bấm tạo `Receipt` `PENDING` mới, các `Receipt` `PENDING` cũ chuyển `FAILED`; luôn `201` | Nếu hóa đơn đã có `Receipt` `PENDING`: **dùng lại**, không tạo mới, không chuyển `FAILED`, lấy lại `paymentUrl` theo cùng `receiptCode`, trả **`200`** cùng cấu trúc. Chưa có `Receipt` `PENDING` thì vẫn tạo mới và trả `201` | BE; FE xử lý cả `200` lẫn `201` |
| 3 | **IV2, IV3, IV6** (và xem trước ở IV1) tính tiền | `tax = subtotal × 20%` cho mọi loại hóa đơn | `CREDIT_NOTE`: `tax = 0`, `summary.taxRatePercent = 0`, `grandTotal = subtotal`. Các loại khác vẫn 20% (R8) | BE; FE hiển thị thuế 0% cho `CREDIT_NOTE` |

**Chỉ sửa chữ, không đổi hành vi:** một câu ở IV1 trỏ sang FS1 (UC-66 giờ đã có); nhãn "DB V8" đổi thành "DB V10"; R1 và dòng `403` ở Mục 0 ghi rõ phạm vi là IV1–IV12; nhãn "đề xuất" của O-F6-01 đổi thành "đã chốt"; bảng "Điểm còn mở" (O-F6-01 → O-F6-05 của nửa đầu) đã xóa vì mọi điểm đã chốt.

## Chờ BE cập nhật DB (chưa xài được)

BE chưa cập nhật field và enum mới cho phần thanh toán của Flow 6; BE sẽ cập nhật sau và báo lại. Đây **không** phải conflict, nhưng cho tới lúc đó **chưa xài được**.

| #    | Hạng mục                                         | Loại          | DB V10 hiện có                                                                                       | Dùng ở trong contract                                                            | Trạng thái                                   |
| ---- | ------------------------------------------------ | ------------- | --------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------- | -------------------------------------------- |
| P-01 | `payment.method` của hóa đơn (mẫu: `CASH \| BANKING`) | **Enum mới**  | Chỉ có `payment_method` = `CASH, BANK_TRANSFER, OTHER`, và chỉ gắn với `Receipt`, không gắn `Invoice` | Mục 3.1 (`payment.method`), IV2, IV3 (`payment`), ví dụ JSON IV2/IV3/IV6          | ⏳ DB chưa thêm enum mới nên chưa xài được   |
| P-02 | `Invoice.payment_qr_code_url`                    | Field mới     | Không có                                                                                            | Mục 3.1 (`payment.qrCodeUrl`), IV2, IV3                                          | ⏳ DB chưa thêm field nên chưa xài được      |
| P-03 | `InvoiceItem.item_date`                          | Field mới     | Không có                                                                                            | Mục 3.2 (`itemDate`), IV2, IV3                                                   | ⏳ DB chưa thêm field nên chưa xài được      |
| P-04 | Cổng thanh toán online: **SePay** (đã chốt 16/10) | Tích hợp mới | Không có bảng/cột riêng cho cổng | IV11, IV12: webhook xác thực bằng header `X-Secret-Key`, chỉ nhận `VND`; mã lỗi `AMOUNT_MISMATCH`, `RECEIPT_NOT_FOUND`, `INVALID_SIGNATURE` | ✅ BE đã làm theo SePay (IPN, auth `SECRET_KEY`) |
| P-05 | Bảng giá/đơn giá dịch vụ | **Cấu hình hoặc bảng mới (tùy chọn)** | Không có trong DB; bảng giá hiện là tài liệu `business/quotation.md` | FS1 `suggestedItems[].suggestedPrice` | ⏳ Ban đầu BE hard-code hoặc đọc cấu hình theo `quotation.md`; chuyển vào bảng DB nếu muốn sửa giá mà không cần deploy (O-F6-12) |
| P-06 | Lịch sử xuất gói kiểm toán | **Bảng mới (tùy chọn)** | Không có (job lưu Redis 24 giờ) | AU3, AU4 | ⏳ Chỉ làm nếu cần lưu vết lâu dài (O-F6-17) |
| P-07 | Nguyên nhân chậm của chuyến (ví dụ `Transport.delay_cause`) | **Field mới (tùy chọn)** | Không có | RA1 `delayCauses` (hiện suy ra từ `IncidentReport`) | ⏳ Chỉ làm nếu cần nhập nguyên nhân tay (O-F6-15) |

**Cách xử lý tới khi BE cập nhật:**

- BE **không lưu, không đọc** các field ⏳ ở request; ở response trả `payment: null` và `itemDate: null`. FE không dựa vào các field này (không bắt buộc, không validate).
- Không dùng enum `PaymentMethod` của `Receipt` thay cho `payment.method` của hóa đơn. Hai thứ khác nhau: `payment.method` là phương thức in trên hóa đơn (enum mới, chưa có), còn `Receipt.paymentMethod` là phương thức thực tế đã thu (enum DB, dùng được).
- Khi BE báo xong: cập nhật giá trị enum thật vào Mục 2.1, bỏ dấu ⏳, đổi `payment`/`itemDate` sang bắt buộc theo Mục 3.
- Phần thanh toán online (IV11, IV12) đã chốt dùng SePay, xem P-04.
- P-05 → P-07 là hạng mục **tùy chọn** của nửa sau: contract đã có cách làm không cần bảng/cột mới (O-F6-12, O-F6-15, O-F6-17), nên **không chờ**.

---

## Field BE tính khi trả response (không lưu DB) — BE đọc trước

Các field dưới đây **không có cột riêng trong DB V10** (hoặc đổi tên so với cột); BE tính từ bảng có sẵn mỗi lần trả response. Field cần cột mới nằm ở bảng [Chờ BE cập nhật DB](#chờ-be-cập-nhật-db-chưa-xài-được).

| Field (API)                                                  | Công thức                                                                                                                                                       | Bảng nguồn                                          |
| ------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- |
| `invoiceNumber`                                              | `Invoice.invoice_code`                                                                                                                                          | `Invoice`                                           |
| `invoiceDate`                                                | Ngày của `issued_at` nếu đã phát hành; chưa phát hành (DRAFT) thì ngày của `created_at`                                                                         | `Invoice`                                           |
| `note`                                                       | `Invoice.billing_note`                                                                                                                                          | `Invoice`                                           |
| `isPaymentRequired`                                          | `type ≠ QUOTATION`                                                                                                                                              | `Invoice`                                           |
| `payment` (`method`, `qrCodeUrl`)                            | ⏳ P-01, P-02: chưa có cột, tạm trả `null`. Sau khi BE thêm: `payment = null` khi `type = QUOTATION`                                                              | `Invoice`                                           |
| `customer` (`name`, `phone`, `address`, `email`)             | `Booking.customer_id → Customer.full_name, phone, address`; `email` = `Account.email` của `Customer.account_id`. Cố định theo Booking, không đổi được          | `Booking`, `Customer`, `Account`                    |
| `items[].price`, `items[].total`                             | `InvoiceItem.unit_price`, `InvoiceItem.line_amount`                                                                                                             | `InvoiceItem`                                       |
| `items[].itemDate`                                           | ⏳ P-03: chưa có cột, tạm trả `null`                                                                                                                             | `InvoiceItem`                                       |
| `items[].isDepositDeduction`                                 | `Invoice.type = FINAL` và `item_type = OTHER` và `line_amount < 0` (chỉ hệ thống sinh được dòng âm, client bị chặn bởi R8)                                       | `Invoice`, `InvoiceItem`                            |
| `items[].horse`                                              | `InvoiceItem.horse_id → Horse.horse_name` (`null` nếu dòng chung cả chuyến)                                                                                     | `InvoiceItem`, `Horse`                              |
| `summary.subtotal`, `discount`, `tax`, `grandTotal`          | `subtotal`, `discount_amount` (luôn 0), `tax_amount`, `total_amount`                                                                                            | `Invoice`                                           |
| `summary.taxRatePercent`                                     | Hằng số `20` (UC-67 BR-006), riêng `type = CREDIT_NOTE` là `0` (O-F6-10). Không lưu cột                                                                                                                      | —                                                   |
| `summary.depositDeduction`                                   | Tổng `line_amount` của các dòng `isDepositDeduction` (số âm hoặc `0`)                                                                                           | `InvoiceItem`                                       |
| `contactPerson` (`name`, `email`, `phone`)                   | LM của `Invoice.employee_id` (LM tạo nháp; sau khi phát hành là LM phát hành): `Employee.full_name`, `Account.email` của `Employee.account_id`, `Employee.phone`                                                | `Employee`, `Account`                               |
| `booking`, `transport`, `transportPlan`                      | Nối `Invoice.booking_id → Booking → Transport → TransportPlan` (TransportPlan chưa hủy mới nhất). `transport`/`transportPlan` là `null` nếu chưa có            | `Booking`, `Transport`, `TransportPlan`             |
| `receipts[]`                                                 | Các dòng `Receipt` của hóa đơn, sắp xếp `createdAt` tăng dần. `recordedBy` = `changed_by_account_id` của dòng `InvoiceStatusHistory` `RECORD_PAYMENT` tương ứng; `null` nếu thanh toán qua cổng | `Receipt`, `InvoiceStatusHistory`, `Employee`       |
| `availableActions` (IV6)                                     | Xem [R12](#23-quy-tắc): suy ra từ `status`, `type`, role người gọi, có `Receipt` `CONFIRMED` hay chưa                                                            | `Invoice`, `Receipt`                                |
| `customerName`, `bookingCode`, `transportPlanId` (list)      | Nối `Booking`, `Customer`, `TransportPlan` như trên                                                                                                             | `Booking`, `Customer`, `TransportPlan`              |
| `changedBy` (IV10)                                           | `InvoiceStatusHistory.changed_by_account_id → Employee.full_name, role`; `null` → `{ accountId: null, fullName: "System", role: null }`                          | `InvoiceStatusHistory`, `Employee`                  |
| `effects.transportPlanStatus` (IV8, IV12)                    | Trạng thái `TransportPlan` sau khi API chạy xong; `null` nếu API không đụng tới plan                                                                            | `TransportPlan`                                     |

### Bổ sung cho Mục 10–14

| Field (API)                                                           | Công thức                                                                                                                                                      | Bảng nguồn                                                     |
| --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------- |
| `claimDeadline`, `remainingSeconds`, `canSubmit` (CL1)                | `HandoverRecord.completed_at + 24 giờ`; `remainingSeconds = max(0, claimDeadline − now)`; `canSubmit` theo R19                                                  | `HandoverRecord`                                               |
| `handover.claimDeadline` (CL2, CL4)                                   | Như trên, tính từ biên bản của claim                                                                                                                           | `Claim`, `HandoverRecord`                                      |
| `availableActions` (CL2, CL4–CL7)                                     | `CANCEL` khi `PENDING` (cả Customer chủ claim và LM); `RESOLVE` khi `PENDING` (chỉ LM, CL5); `COMPLETE` khi `APPROVED` (chỉ LM, CL7); `CREATE_CREDIT_NOTE` khi `billing.creditNote.eligible` (chỉ LM); còn lại `[]` | `Claim`, `ClaimResolution`                                     |
| `billing` (CL4, CL5; chỉ LM)                                          | `finalInvoice` = `FINAL` chưa hủy mới nhất của Booking; `creditNote` theo R22; `bookingCreditNotes` = mọi `CREDIT_NOTE` chưa hủy của Booking                   | `Invoice`, `InvoiceItem`                                       |
| `healthLogSummary` (CL4; chỉ LM)                                      | `totalCount` = số `HorseHealthLog` của Transport; `abnormalCount` = số dòng `health_status ≠ NORMAL`; `lastCheckedAt` = `checked_at` lớn nhất                  | `HorseHealthLog`                                               |
| `incidents[]` (CL4; chỉ LM)                                           | `IncidentReport` `≠ CANCELLED` của Transport của biên bản                                                                                                      | `IncidentReport`                                               |
| `claimCount` (CL1), `claimCount`/`incidentCount` (AU1)                | Đếm `Claim` `≠ CANCELLED` / `IncidentReport` `≠ CANCELLED` theo Booking / Transport                                                                            | `Claim`, `IncidentReport`                                      |
| `totalInvoicedAmount`, `totalPaidAmount`, `totalEmergencyCost`, `outstandingAmount` (FS1–FS3) | Theo [R23](#23-quy-tắc)                                                                                                                              | `Invoice`, `Receipt`, `EmergencyCostRequest`                   |
| `isStale`, `reconciliation`, `suggestedItems` (FS1)                   | Tính mỗi lần gọi (R23, R24); không lưu                                                                                                                         | `Invoice`, `Receipt`, `EmergencyCostRequest`, bảng giá `quotation.md` |
| Mọi KPI, biểu đồ, bảng của RA1–RA3                                    | Tính khi gọi từ `Transport`, `TransportPlan`, `RoutePlan`, `IncidentReport`, `Claim`, `EmergencyCostRequest` theo R25. Không có bảng tổng hợp                   | (nhiều bảng)                                                   |
| `timeline` (AU2)                                                      | Gộp từ `HandoverRecord`, `IncidentReport`, `AuditDossier`, đổi trạng thái `Transport`; sắp xếp thời gian tăng dần                                                | (nhiều bảng)                                                   |
| `effects.hasDiscrepancy`, `effects.releasedVehicles` (HO5 `DELIVERY`) | Mục 11                                                                                                                                                       | `HandoverRecord`, `Vehicle`, `VehicleIncidentDetail`           |

## Thông báo mà BE tự ghi trong các API (không có endpoint) — BE đọc trước

Dùng cùng cơ chế SignalR của BE như Flow 3 (`NotificationService.Queue` → `SaveChanges` cùng transaction → `FlushAsync` sau khi commit): mỗi người nhận một lần `Queue`, không gọi `IHubContext` trực tiếp, không `Clients.All`. Mọi thông báo của Flow 6 là **persistent notification**.

Khác Flow 3: UC-68, UC-70, UC-71 yêu cầu **cả Web Notification lẫn Email**. Email do BE ghi một dòng `OutboxMessage` (Flow 9) trong **cùng transaction**; `Notification` + `AccountNotification` cho Web. Người nhận **duy nhất là Customer** của Booking (UC-68 AC-003); không gửi cho Driver, Escort, đối tác bên ngoài.

`Notification.transport_id` là `NOT NULL` ở DB V10: lấy từ `Transport` của Booking (Booking `APPROVED` thì đã có `Transport`, R3). `notification_type` luôn `PAYMENT`; `ReferenceType = Invoice`, `ReferenceId = invoiceId`. `Title`/`Message` do BE viết; cột "Title gợi ý" chỉ là ví dụ, nội dung `Message` theo UC ở cột Nguồn. `Priority` dùng `notification_priority` của DB (`LOW, NORMAL, HIGH, URGENT`).

| API gây ra                                      | Người nhận | `Priority` | Title gợi ý        | `ActionUrl`                                                      | Nguồn                                                                          |
| ----------------------------------------------- | ---------- | ---------- | ------------------ | ---------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| IV7 phát hành `QUOTATION`                       | Customer   | `NORMAL`   | Quotation issued   | `/bookings/{bookingId}` (Booking Details của Customer, Flow 1) kèm `?invoiceId={invoiceId}` | UC-68 bước 6: "…Báo giá không yêu cầu thanh toán"                              |
| IV7 phát hành `DEPOSIT`/`FINAL`/`SUPPLEMENTARY` | Customer   | `HIGH`     | Invoice issued     | như trên                                                         | UC-68 bước 6: kèm `grandTotal`, `currency`, `dueDate`                          |
| IV7 phát hành `CREDIT_NOTE`                     | Customer   | `NORMAL`   | Credit note issued | như trên                                                         | UC-68 bước 6: số tiền ghi nhận chi trả/giảm trừ                                |
| IV8 ghi nhận thanh toán (LM)                    | Customer   | `NORMAL`   | Payment confirmed  | như trên                                                         | UC-70 ALT-01: kèm `receiptCode`, `amount`, `currency`                          |
| IV12 webhook thanh toán thành công              | Customer   | `NORMAL`   | Payment confirmed  | như trên                                                         | UC-70 bước 8: "Thanh toán trực tuyến cho hóa đơn … đã được xác nhận"           |
| IV9 hủy (chỉ khi đã `issuedAt`)                 | Customer   | `NORMAL`   | Invoice cancelled  | như trên                                                         | UC-71 bước 6: kèm `cancellationReason`. Hủy từ `DRAFT` thì **không** thông báo |
| Job `MARK_OVERDUE`                              | Customer (trừ `CREDIT_NOTE`) | `HIGH` + Email (`OutboxMessage`) | Invoice overdue    | như trên                                                         | R13. Ngoài UC (UC-72 chỉ nêu mốc `MARK_OVERDUE`). `CREDIT_NOTE` là khoản chi trả cho khách nên **không** báo và không gửi email cho Customer |
| Job `MARK_OVERDUE`                              | LM (mọi LM `is_active`) | `HIGH`     | Invoice overdue    | `/admin/invoices/{invoiceId}` (route FE do FE chốt)              | R13. Ngoài UC. Gồm cả hóa đơn `CREDIT_NOTE` quá hạn                                                      |

### Bổ sung cho Mục 10–14 (khiếu nại, hoàn tất chuyến, xuất hồ sơ)

Cùng cơ chế và cùng quy tắc `Notification.transport_id` ở trên. Khác phần hóa đơn: `notification_type` là `CLAIM` cho khiếu nại, `ReferenceType = Claim`, `ReferenceId = claimId`; `transport_id` lấy từ Transport của Booking. Các thông báo hoàn tất chuyến (HO5 `DELIVERY`) xem bảng ở [Mục 11](#11-hoàn-tất-chuyến-hiệu-ứng-bổ-sung-uc-65).

| API gây ra                                   | Người nhận            | Type / `Priority`      | Title gợi ý                  | `ActionUrl`                                                  | Nguồn                                                                                       |
| -------------------------------------------- | --------------------- | ---------------------- | ---------------------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| CL2 gửi khiếu nại                             | LM (mọi LM `is_active`) | `CLAIM` / `HIGH`       | New claim submitted          | `/admin/claims/{claimId}` (route FE do FE chốt)              | UC-63 bước 6: "…khiếu nại mới…" kèm `claimCode`, `bookingCode`                              |
| CL2 gửi khiếu nại                             | Customer              | Email (`OutboxMessage`) | Claim received               | —                                                            | UC-63 bước 6: email xác nhận đã tiếp nhận. Chỉ email, không thêm thông báo web (khách vừa thao tác) |
| CL5 chốt kết quả (kể cả từ chối)              | Customer              | `CLAIM` / `NORMAL`     | Claim approved / rejected    | `/bookings/{bookingId}?claimId={claimId}`                    | UC-64 bước 9: kèm kết quả, `resolutionSummary` (không kèm `internalNote`, `correctiveAction`) |
| CL5 chốt kết quả (kể cả từ chối)              | Customer              | Email (`OutboxMessage`) | Claim result                 | —                                                            | UC-64 bước 9: gửi đồng thời với thông báo web                                               |
| CL7 xác nhận đã bồi thường                    | Customer              | `CLAIM` / `NORMAL`     | Claim compensation completed | `/bookings/{bookingId}?claimId={claimId}`                    | O-F6-06: kèm `claimCode`, kết quả cuối                                                      |
| CL7 xác nhận đã bồi thường                    | Customer              | Email (`OutboxMessage`) | Claim closed                 | —                                                            | Gửi đồng thời với thông báo web                                                             |
| CL6 Customer hủy                              | LM                    | `CLAIM` / `NORMAL`     | Claim cancelled by customer  | `/admin/claims/{claimId}`                                    | UC-63 ALT-02: kèm `cancellationReason`                                                      |
| CL6 LM hủy                                    | Customer              | `CLAIM` / `NORMAL`     | Claim cancelled              | `/bookings/{bookingId}?claimId={claimId}`                    | Đã chốt (O-F6-08)                                                                           |
| AU3 gói > 500 MB sẵn sàng (chỉ khi `delivery = EMAIL`) | LM yêu cầu | `SYSTEM` / `NORMAL` + Email (`OutboxMessage`) | Audit package ready | `/admin/transport-archive/{transportId}`            | UC-77 EXC: gói quá lớn gửi link tải qua email. `ReferenceType = Transport`                    |

CL1, CL3, CL4, FS1–FS3, RA1–RA4, AU1, AU2, AU4 và EP1 chỉ đọc hoặc không đổi trạng thái nghiệp vụ nên **không** ghi thông báo.

---


## 0. Quy ước chung

Kế thừa `api-contract/flow1.md`, `flow2.md`, `flow3.md`: Base URL `/api/v1`, ID `uuid`, timestamp ISO 8601 UTC, ngày `YYYY-MM-DD`, field camelCase, endpoint 🔒 `Authorization: Bearer <accessToken>` (**trừ IV12 webhook**, xem Mục 7), response envelope `{ isSuccess, code, message, value }`, lỗi có `errorCode` và `errors` nằm **ngoài** `value`.

**Riêng Flow 6:**

- **Tiền:** chỉ **VND, số nguyên** (JSON number không có phần thập phân; DB vẫn là `decimal(18,2)` nhưng luôn lưu số nguyên). Response trả `currency = "VND"`, request **không gửi `currency`** (gửi cũng bị bỏ qua). `price`, `amount` có phần thập phân (kể cả `1000.0`) → `400 VALIDATION_ERROR` ("Amount must be a whole number of VND"); `quantity` phải là số nguyên ≥ 1 ("Quantity must be a whole number"). Dữ liệu cũ có phần thập phân khi đọc → `422 AMOUNT_NOT_WHOLE_VND`.
- **Thuế:** cố định **20%** cho mọi loại hóa đơn **trừ `CREDIT_NOTE` (0%, tiền bồi thường không chịu thuế, O-F6-10)** (UC-67 BR-006), không có field nhập. **Không có giảm giá:** `discount` luôn `0`.
- **Ngày hiển thị:** API chỉ trả ngày dạng `YYYY-MM-DD`; FE tự định dạng khi in (ví dụ `January 05, 2018`). Riêng `dueDate` của hóa đơn là **ngày giờ** ISO 8601 UTC (R29); FE đổi sang giờ địa phương khi hiển thị.
- **Mã tự sinh:** `invoiceNumber = INV-YYYYMMDD-XXXX`, `receiptCode = RCP-YYYYMMDD-XXXX`; `XXXX` 4 chữ số, unique, retry tối đa 20 lần. Server sinh, client không gửi.
- **Phân trang:** như flow3 (`pageIndex`, `pageSize` mặc định 20, `sortBy` dạng `createdAt:desc`; response `items`, `pageIndex`, `pageSize`, `totalItems`, `totalPages`). Danh sách rỗng trả `200` với `items: []`.
- **Chống ghi đè:** API sửa và phát hành gửi `lastUpdatedAt` (giá trị `updatedAt` FE đang giữ); lệch → `409 INVOICE_MODIFIED`.
- **Actor viết tắt:** `LM` = Logistics Manager, `CUS` = Customer.
- **Nửa sau (Mục 10–14):** mã tự sinh thêm `claimCode = CLM-YYYYMMDD-XXXX`, `reportCode = FR-YYYYMMDD-XXXX` (cùng quy tắc `XXXX`, retry như trên). Ngày lọc báo cáo (`dateFrom`, `dateTo`) tính theo **UTC**. Phân trang giữ quy ước trên.
- **File nhị phân:** EP1, RA4 trả file, **không** dùng envelope JSON (tiền lệ `flow3.md` RP6); khi lỗi vẫn trả JSON envelope lỗi. AU4 trả URL tải ký sẵn trong envelope thường.
- **Phạm vi role:** bảng lỗi chung ngay dưới (`403`) và R1 áp cho IV1–IV12. Mục 10–14 và EP1 có role riêng ghi ở đầu mỗi mục (R18, R25, R26).

**Lỗi chung** (không lặp lại ở từng API):

| HTTP | errorCode          | Khi nào                                                                                                                                                |
| ---- | ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| 400  | `VALIDATION_ERROR` | Thiếu field bắt buộc / sai kiểu / sai khoảng giá trị; `errors[]` liệt kê `{ field, message }`                                                          |
| 401  | `UNAUTHORIZED`     | Token sai hoặc hết hạn                                                                                                                                 |
| 403  | `FORBIDDEN`        | Sai role: `TRANSPORT_SPECIALIST`, `FLEET_ROUTE_COORDINATOR`, `DRIVER`, `ESCORT` không có quyền ở **mọi** API hóa đơn IV1–IV12 (ngoại lệ: EP1 theo role của HO2; Mục 10–14 có phân quyền riêng, R18, R25, R26); Customer gọi API chỉ dành cho LM; LM gọi API chỉ dành cho Customer (IV11) |
| 500  | `SYSTEM_ERROR`     | Lỗi hệ thống                                                                                                                                           |

**Quy ước HTTP cho lỗi nghiệp vụ:** như flow3 — `404` không tìm thấy (kể cả Customer truy cập hóa đơn không thuộc mình) · `409` xung đột trạng thái / trùng / bị khóa / bị sửa trước · `422` vi phạm quy tắc nghiệp vụ.

**Bỏ qua trong contract này:** không trả `statusName`; không có xuất PDF hóa đơn (UC-69 Out of Scope; xuất file ở EP1, RA4, AU3 là chức năng khác); không có API riêng cho điều chỉnh hóa đơn (UC-71 ALT-01 là hủy rồi lập mới); không có API đánh dấu quá hạn (job nền); không có hoàn tiền (`Receipt.REFUNDED` không dùng ở Flow 6).

---

## 1. Tài liệu khác cần cập nhật

Không phải conflict của contract: đây là chỗ UC/screen cũ đang lệch với quyết định đã chốt, cần sửa cho khớp.

| Tài liệu                | Nội dung cần sửa                                                                                                                                                              |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| UC-71                   | Bỏ EXC-02, BR-004 (`DEPENDENT_CLAIM_EXISTS`) và dòng "FINAL đã có CREDIT_NOTE phụ thuộc" ở Context/Preconditions, vì không tới được                                          |
| UC-67                   | BR-008 ghi "chi phí khẩn cấp luôn bằng 0, không tính vào hóa đơn"; quyết định team là LM nhập tay dòng `EMERGENCY_COST` khi có                                               |
| UC-67 (Preconditions)   | Ghi `Booking đang PENDING` (QUOTATION) / `Booking đang APPROVED` (DEPOSIT) / `Booking PLANNING`, `COMPLETED`: cần sửa thành trạng thái `Transport`, theo bảng điều kiện R3 |
| UC-72                   | Precondition Customer còn ghi `status >= ISSUED`, cần sửa thành "đã từng phát hành"; khối DBML dùng `bigint` (DB hiện tại dùng `uuid`)                                                |
| UC-69                   | AC-006 bị cụt câu ("…tương ứng mức thuế suất cố định 20% và")                                                                                                                |
| UC-69 (Alt flow, AC-001)| Bước 2 của luồng xem chi tiết và AC-001 còn ghi `status != DRAFT` / "từ `ISSUED` trở lên"; đúng theo Preconditions và BR-005 của chính UC-69 là "đã từng phát hành" (hóa đơn `DRAFT` bị hủy cũng không được thấy) |
| UC-70                   | Nhảy từ ALT-01 sang ALT-03 (thiếu ALT-02); chưa nêu cách xử lý khi `Receipt` `PENDING` (O-F6-01)                                                                             |
| Screen `flow6-screen-inventory.md` | §2 thiếu `contactPerson`, `address` khách, `payment`, `itemDate`, `summary.depositDeduction`; §3 thiếu `horseId`, `payment`, `itemDate`; §5B thiếu `transaction_reference`; §2 `PAY_NOW` ghi "không phải QUOTATION" nhưng UC-70 chỉ cho `DEPOSIT`/`FINAL`/`SUPPLEMENTARY`; §1 nút **[+ Create Invoice]** cần **bỏ** (team chốt: LM không tạo hóa đơn từ danh sách, chỉ từ Transport Plans hoặc "Create another" ở chi tiết hóa đơn); các tên cột screen theo DB (`invoice_code`, `unit_price`…) khác tên field contract |
| UC-67 (BR-006, AC-006)  | Thuế 20% đang ghi cho mọi loại hóa đơn; đã chốt `CREDIT_NOTE` không áp thuế (O-F6-10)                                                                                                         |
| UC-63                   | Trigger/ActionUrl của thông báo LM và `customer_id` cần ghi rõ route (`/admin/claims/{claimId}`); mô tả "đính kèm bằng chứng" không có chỗ lưu file trong DB (chỉ `evidence_note` văn bản)                                  |
| UC-64                   | Cần ghi rõ: `PENDING → APPROVED` (đồng ý bồi thường) `→ RESOLVED` (đã bồi thường xong, CL7); từ chối = `REJECTED` với lý do ở `claim_resolution.resolution_summary`; `reviewed_at` đặt khi LM mở lần đầu (O-F6-06, O-F6-07, O-F6-09)                                               |
| UC-65                   | Không còn là chức năng tách rời: phần lớn đã nằm trong `flow4.md` HO5 `DELIVERY`; phần còn thiếu ở [Mục 11](#11-hoàn-tất-chuyến-hiệu-ứng-bổ-sung-uc-65). Cần sửa bước "đóng hồ sơ pháp lý" (O-F6-20) và "đính kèm e-POD" (O-F6-18) |
| UC-66                   | Cần ghi rõ công thức (thu = `FINAL` + `SUPPLEMENTARY`, chi = `EMERGENCY_COST`) và nguồn bảng giá `business/quotation.md` (O-F6-11, O-F6-12); báo cáo không có trạng thái nháp nên bỏ mọi ý "lưu nháp"                                                                              |
| UC-73                   | AC-002 lấy mốc thực tế bằng GPS; đúng theo `flow4.md` M6/M7 mốc thực tế là `actual_arrival_at` từ biên bản e-POD, không dùng GPS                                                                                          |
| UC-74, UC-75            | Công thức và nhóm theo tuyến chưa nêu (O-F6-16); ALT-02 của UC-74 (dự báo bảo trì) và ALT-02 của UC-75 (điểm nghẽn BCP) chưa làm vì DB thiếu dữ liệu                                                                      |
| UC-77                   | Tra cứu theo hợp đồng và tải chứng nhận chưa có dữ liệu (O-F6-21); thiếu quy tắc xuất > 500 MB (O-F6-17)                                                                                                                  |
| Screen `flow6-screen-inventory.md` §9–16 | Dùng tên field theo DB (`claim_code`, `requested_compensation_amount`…) khác contract (camelCase); §12 nút "Sử dụng đề xuất" thực chất là IV1 + IV2 (không có API riêng); §10 "Từ Chối Khiếu Nại" là CL5 với `NO_COMPENSATION` |
| `Role_Permission_Matrix_And_RACI.md` | `FinancialReport` ghi Customer `R.O`, `Claim` ghi TS `R.A`: lệch UC/screen (O-F6-14)                                                                                                                   |
| BR-062 (`business-rules.md`) | Đường dẫn webhook `/payments/sepay-webhook` và `Authorization: Apikey` đã cũ; thực tế là IV12 `POST /api/v1/payments/webhook` + `X-Secret-Key`                                                                       |
| `flow4.md` (HO5 `DELIVERY`, Mục 8.5) | Cần thêm `effects.hasDiscrepancy`, `effects.releasedVehicles`, thông báo TS, đổi nội dung thông báo LM/RC và nhánh xe `MAINTENANCE`, theo [Mục 11](#11-hoàn-tất-chuyến-hiệu-ứng-bổ-sung-uc-65)                             |

---

## 2. Quy tắc nghiệp vụ & state machine

### 2.0. Luồng tổng thể

```text
LM duyệt Booking (Flow 1 B9) → Booking APPROVED → Transport CREATED
  ↓
LM lập QUOTATION (tuỳ chọn) → phát hành                                      [IV1, IV2, IV7]
LM lập TransportPlan                                                         [Flow 3 TP1]
  ↓
LM lập DEPOSIT → phát hành                                                   [IV1, IV2, IV7]
  ↓  Customer chuyển khoản qua cổng (IV11 → webhook IV12)  hoặc  LM xác nhận tiền mặt/đối soát (IV8)
DEPOSIT PAID → TransportPlan APPROVED                                        (R15)
  ↓
... chuyến đi chạy (Flow 3, 4, 5) ...   Transport COMPLETED
  ↓
LM lập FINAL (tự trừ cọc) → phát hành → thanh toán (IV8 / IV11+IV12)         → FINAL PAID
  ├─ có thêm chi phí sau quyết toán → SUPPLEMENTARY                          [IV2, IV7, IV8/IV11]
  └─ có Claim → CREDIT_NOTE (chỉ khi FINAL PAID) → phát hành → LM ghi nhận chi trả [IV2, IV7, IV8]
```

Luồng sau khi chuyến giao xong (nửa sau, Mục 10–14):

```text
HO5 DELIVERY (flow4) → Transport COMPLETED, tạo FinancialReport                (Mục 11)
  ├─ trong 24 giờ: Customer gửi Claim [CL1, CL2] → LM xử lý [CL3, CL4, CL5]
  │     └─ APPROVED (đồng ý bồi thường) + FINAL PAID → CREDIT_NOTE [IV1, IV2, IV7, IV8] → bồi thường xong → RESOLVED [CL7]
  ├─ LM xem thu chi của chuyến [FS1–FS3] → lập FINAL [IV1, IV2, IV7]
  └─ về sau: báo cáo [RA1–RA4], tra cứu và xuất hồ sơ kiểm toán [AU1–AU4]
```

### 2.1. Enum

Mọi enum dùng **đúng giá trị DB** (đối chiếu `racehorse_transport_physical_erd_final_v10.dbml`).

| Enum (DB)                | Giá trị                                                                                 | Ghi chú                                                                                        |
| ------------------------ | --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `invoice_type`           | `QUOTATION, DEPOSIT, FINAL, SUPPLEMENTARY, CREDIT_NOTE`                                 | Không đổi sau khi tạo                                                                          |
| `invoice_status`         | `DRAFT, ISSUED, PAID, OVERDUE, CANCELLED`                                               | Không có `PARTIALLY_PAID` (R10)                                                                |
| `invoice_item_type`      | `TRANSPORT_FEE, HORSE_SERVICE_FEE, HANDLING_FEE, COMPLIANCE_FEE, EMERGENCY_COST, OTHER` |                                                                                                |
| `invoice_history_type`   | `CREATE, ISSUE, RECORD_PAYMENT, MARK_OVERDUE, CANCEL`                                   | Sửa nháp (IV3) **không** ghi lịch sử                                                           |
| `payment_method`         | `CASH, BANK_TRANSFER, OTHER`                                                            | **Chỉ** dùng cho `Receipt.paymentMethod` (IV8, IV11, IV12)                                     |
| `receipt_status`         | `PENDING, CONFIRMED, FAILED, REFUNDED`                                                  | Flow 6 tạo `PENDING` (IV11), `CONFIRMED` (IV8, IV12), `FAILED` (IV12). Không dùng `REFUNDED`   |
| `booking_status`         | `PENDING, APPROVED, REJECTED, CANCELLED`                                                | Flow 6 chỉ dùng `APPROVED` (duyệt xong mới có `Transport`)                                     |
| `transport_status`       | `CREATED, PLANNING, READY, IN_TRANSIT, COMPLETED, CANCELLED`                            | `CREATED/PLANNING/READY` (DEPOSIT), `COMPLETED` (FINAL), `≠ CANCELLED` (QUOTATION, SUPPLEMENTARY) |
| `transport_plan_status`  | `DRAFT, PENDING, APPROVED, IN_PROGRESS, COMPLETED, CANCELLED`                           | Flow 6 chỉ ghi `APPROVED` (R15)                                                                |
| `notification_type`      | (gồm) `PAYMENT`, `CLAIM`, `HANDOVER`, `TRANSPORT`, `SYSTEM`                                                                         | Hóa đơn luôn `PAYMENT`; khiếu nại `CLAIM`; hiệu ứng hoàn tất chuyến `HANDOVER`/`TRANSPORT`                                                                          |
| `notification_priority`  | `LOW, NORMAL, HIGH, URGENT`                                                             | Flow 6 dùng `NORMAL`, `HIGH`                                                                   |
| `employee_role`          | (gồm) `LOGISTICS_MANAGER`                                                               | Dùng cho `changedBy.role`                                                                      |
| `claim_status`           | `PENDING, APPROVED, REJECTED, RESOLVED, CANCELLED`                                      | Mục 10: `APPROVED` = đã đồng ý bồi thường nhưng chưa bồi thường, `RESOLVED` = đã bồi thường xong (O-F6-06)                                                        |
| `claim_type`             | `HORSE_INJURY, HORSE_HEALTH, LOSS, DAMAGE, DELAY, DOCUMENT_ISSUE, SERVICE_ISSUE, OTHER` | Mục 10 (CL2, CL3); `claimsByType` (RA2)                                                       |
| `claim_resolution_type`  | `COMPENSATION, PARTIAL_COMPENSATION, REFUND, SERVICE_RECOVERY, NO_COMPENSATION, OTHER`  | Mục 10 (CL5); `NO_COMPENSATION` = từ chối (O-F6-07)                                            |
| `incident_category`      | `VEHICLE, HORSE_HEALTH, BOTH, ROUTE_CHANGE`                                             | `incidents[].category` (CL4), RA1, RA2, AU2                                                    |
| `incident_severity`      | `LOW, MEDIUM, HIGH, CRITICAL`                                                           | RA2 (bộ lọc), AU2 (Customer chỉ thấy `HIGH`, `CRITICAL`)                                       |
| `horse_health_status`    | `NORMAL, OBSERVATION_REQUIRED, AT_RISK, CRITICAL`                                       | `healthLogSummary` (CL4)                                                                       |
| `handover_type`          | `PICKUP, TRANSFER, BORDER_HANDOVER, CARRIER_HANDOVER, DELIVERY, OTHER`                  | Mục 10: claim gắn biên bản `DELIVERY`                                                          |
| `vehicle_status`         | `AVAILABLE, ASSIGNED, IN_USE, MAINTENANCE, INACTIVE, SUSPENDED, OUT_OF_SERVICE`         | Mục 11: xe sau chuyến `AVAILABLE` hoặc `MAINTENANCE`                                           |
| `emergency_cost_category` | `VETERINARY, MEDICATION, VEHICLE_REPAIR, TOWING, REPLACEMENT_VEHICLE, EMERGENCY_STABLE, ROUTE_CHANGE, ACCOMMODATION, OTHER` | `emergencyCostByCategory` (RA2)                                                |
| `audit_visibility`       | `PUBLIC, INTERNAL`                                                                      | AU2: `INTERNAL` chỉ LM                                                                         |
| **`payment.method` của hóa đơn** | ⏳ **chưa có trong DB** (mẫu team: `CASH \| BANKING`)                           | **DB chưa thêm enum mới nên chưa xài được** (P-01). Không thay bằng `payment_method` ở trên    |

> Không phải enum DB (khái niệm của API): `availableActions` = `EDIT, ISSUE, RECORD_PAYMENT, PAY_NOW, CANCEL, CREATE_ANOTHER` (lấy từ screen §2, xem R12).

### 2.2. State machine hóa đơn

```text
                 IV7 issue               IV8 (LM) / IV12 webhook (Customer qua IV11)
   (IV2) DRAFT ───────────► ISSUED ───────────────────────────────────────► PAID
            │ ▲               │                                                ▲
            │ └ IV3 edit      │ job mỗi giờ: due_date < now                        │ cùng IV8 / IV12
            │   (giữ DRAFT)   ▼ (type ≠ QUOTATION)                             │
            │               OVERDUE ───────────────────────────────────────────┘
            │                 │
   IV9 cancel │      IV9 cancel │       IV9 cancel (ISSUED)
            ▼                 ▼               ▼
                          CANCELLED   (terminal, không mở lại)
```

- `DRAFT`: sửa/xóa dòng phí tự do (IV3). `ISSUED`, `OVERDUE`, `PAID`, `CANCELLED`: nội dung **bất biến** (R9).
- `QUOTATION`: sau `ISSUED` đứng yên; **không** bị job đánh `OVERDUE`, **không** nhận thanh toán, chỉ có thể `CANCELLED`.
- `PAID` và `CANCELLED` là trạng thái cuối. `OVERDUE` chỉ đi tiếp sang `PAID` hoặc `CANCELLED`.

### 2.3. Quy tắc

| #   | Quy tắc                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| R1  | **Phân quyền:** chỉ `LOGISTICS_MANAGER` tạo, sửa, phát hành, ghi nhận thanh toán thủ công, hủy và xem **mọi** hóa đơn (kể cả `DRAFT`). `CUSTOMER` **xem** hóa đơn của Booking mình (IV5, IV6, IV10) và **thanh toán online** (IV11); chỉ **đã từng phát hành** (`issued_at IS NOT NULL`), không thấy `DRAFT` và `DRAFT` bị hủy; chỉ qua Booking Details; `GET /invoices` (IV4) trả `403`. Role nhân viên khác `403` ở mọi API hóa đơn (IV1–IV12). Server luôn kiểm tra role, không chỉ ẩn nút ở FE. |
| R2  | **Người nhận:** luôn là `Customer` của Booking, lấy từ `Booking.customer_id`; request **không** có field người nhận.                                                                                                                                                                                                                                                                                                                                                       |
| R3  | **Điều kiện lập theo loại** (UC-67; các trạng thái UC ghi là của `Transport`, không phải `Booking`). Mọi loại: `Booking.status = APPROVED` (khi đó mới có `Transport`), nếu không `409 INVALID_BOOKING_STATUS`. Theo `Transport.status`, nếu không `409 INVALID_TRANSPORT_STATUS`: `QUOTATION` và `SUPPLEMENTARY` — `≠ CANCELLED`; `DEPOSIT` — `∈ {CREATED, PLANNING, READY}` (trước khi chạy); `FINAL` — `= COMPLETED` (và R4); `CREDIT_NOTE` — `≠ CANCELLED` và R6. |
| R4  | **Chống trùng (UC-67 EXC-04):** Booking đã có hóa đơn **cùng loại** ở `DRAFT`/`ISSUED`/`OVERDUE` → `409 INVOICE_ALREADY_EXISTS` (áp cho cả 5 loại, O-F6-02). Riêng `FINAL`: đã có `FINAL` ở **bất kỳ** trạng thái ≠ `CANCELLED` (kể cả `PAID`) → `409 FINAL_INVOICE_ALREADY_EXISTS`; chỉ lập được `FINAL` mới khi mọi `FINAL` trước đã `CANCELLED`. `QUOTATION` `ISSUED` không bao giờ rời `ISSUED`, nên muốn lập báo giá mới phải hủy báo giá cũ (UC-71).                    |
| R5  | **Khấu trừ cọc (BR-003):** khi lập/sửa `FINAL`, BE tự thêm **một dòng cho mỗi `DEPOSIT` có `status = PAID`** của Booking: `itemType = OTHER`, `description = "Deposit deduction (INV-…)"`, `quantity = 1`, `price = −{totalAmount của DEPOSIT}` (số đã thanh toán, gồm thuế của chính `DEPOSIT`), `total = −{…}`, `note` giải thích tiền cọc không hoàn bằng tiền mặt. Client **không gửi, không sửa, không xóa** dòng này; BE bỏ qua dòng `isDepositDeduction` nếu FE lỡ gửi lại. Vì mỗi Booking chỉ có một `FINAL` chưa hủy (R4) nên một `DEPOSIT` không bị trừ hai lần. Dòng khấu trừ nằm trong tập dòng do server dựng của `FINAL` (R28). |
| R6  | **Cổng Claim (BR-004):** lập `CREDIT_NOTE` chỉ khi Booking có `FINAL` ở `PAID`; chưa có `FINAL` hoặc `FINAL` ≠ `PAID` → `422 UNPAID_FINAL_INVOICE`. IV1 kiểm ngay khi LM chọn loại này (UC-67 bước 3).                                                                                                                                                                                                                                                                       |
| R7  | **Báo giá (BR-005):** `QUOTATION` không yêu cầu thanh toán, không sinh biên nhận, không bị `OVERDUE`; `isPaymentRequired = false`; `dueDate` đóng vai trò "hạn hiệu lực báo giá".                                                                                                                                                                                                                                                                                            |
| R8  | **Dòng phí & tính tiền (server tính, không tin client; UC-67 AC-006):** mọi dòng LM nhập tay (chỉ `SUPPLEMENTARY`, `CREDIT_NOTE` và `QUOTATION` từ 10 ngựa; các loại còn lại do server dựng, R28) có `quantity` là số nguyên `≥ 1` và `price` là số nguyên VND `> 0`, nếu không `400 VALIDATION_ERROR`. `total = quantity × price`. `subtotal = Σ total` các dòng LM nhập (**không** gồm dòng khấu trừ cọc). `discount = 0`. `tax = subtotal × 20%` làm tròn half-up về số nguyên VND (ví dụ `2,5 → 3`); **riêng `CREDIT_NOTE` không tính thuế: `tax = 0`** (tiền bồi thường, O-F6-10). `depositDeduction = Σ` dòng khấu trừ (≤ 0). `grandTotal = subtotal + tax + depositDeduction` (lưu ở `Invoice.total_amount`). Nhờ vậy `FINAL` giảm đúng bằng tiền cọc đã trả (UC-67 AC-002). |
| R9  | **Khóa nội dung (UC-68 AC-004):** chỉ sửa được hóa đơn `DRAFT`; mọi trạng thái khác → `409 INVOICE_LOCKED` ở IV3. Phát hành đặt `status = ISSUED`, `issued_at = now()`, `employee_id = LM phát hành`.                                                                                                                                                                                                                                                                     |
| R10 | **Chỉ thanh toán toàn phần (BR-006):** `amount` bằng đúng `grandTotal`; khác → `422 PARTIAL_PAYMENT_NOT_SUPPORTED`. Mỗi hóa đơn tối đa **một** `Receipt` `CONFIRMED`; thanh toán xong chuyển thẳng `PAID`. Không dùng `PARTIALLY_PAID`.                                                                                                                                                                                                                                  |
| R11 | **Hủy:** `DRAFT`/`ISSUED`/`OVERDUE` và chưa có `Receipt` `CONFIRMED`; bắt buộc `cancellationReason` ≥ 10 ký tự sau trim. Hóa đơn `PAID` (đã có `Receipt` `CONFIRMED`) → `422 INVOICE_HAS_PAYMENT`, áp cho cả `FINAL` (kể cả `FINAL` đã có claim). Điều chỉnh sai sót = hủy rồi lập hóa đơn mới (UC-71 ALT-01), không có API sửa hóa đơn đã phát hành. Hủy từ `DRAFT`: Customer không thấy hóa đơn và không có thông báo.                                                |
| R12 | **`availableActions` theo người gọi:** *LM* — `EDIT`, `ISSUE` khi `DRAFT`; `RECORD_PAYMENT` khi `ISSUED`/`OVERDUE` và `type ≠ QUOTATION`; `CANCEL` khi `DRAFT`/`ISSUED`/`OVERDUE` và chưa có `Receipt` `CONFIRMED`; `CREATE_ANOTHER` luôn có. *Customer* — `PAY_NOW` khi `ISSUED`/`OVERDUE`, `type ∈ {DEPOSIT, FINAL, SUPPLEMENTARY}` và chưa có `Receipt` `CONFIRMED`; không thì `[]`.                                                                              |
| R13 | **Quá hạn:** job nền `InvoiceOverdueWorker` chạy **mỗi giờ** (và ngay khi ứng dụng khởi động); hóa đơn `ISSUED`, `type ≠ QUOTATION`, `dueDate` **trước thời điểm hiện tại** (so nghiêm ngặt: đúng thời điểm hạn vẫn còn đúng hạn) → `OVERDUE`, ghi `InvoiceStatusHistory` `MARK_OVERDUE`, `changed_by_account_id = null`, `previous_status = ISSUED`. Mỗi lượt tối đa 100 hóa đơn, chạy lại không làm gì thêm. Thông báo: Customer (web `HIGH` + email), mọi LM đang hoạt động (web `HIGH`); **riêng `CREDIT_NOTE`** là khoản công ty chi trả nên chỉ báo LM, không báo và không gửi email cho Customer. Hóa đơn `OVERDUE` vẫn thanh toán và hủy được như `ISSUED`. Không phải API. Chi tiết: `BACKGROUND_JOBS.md`. |
| R14 | **Atomic:** mỗi API ghi lưu `Invoice` + `InvoiceItem` + `Receipt` + `InvoiceStatusHistory` + `Notification`/`OutboxMessage` + hiệu ứng lên `TransportPlan` bằng **một** `SaveChanges`/transaction; lỗi thì rollback toàn bộ. `FlushAsync` đẩy SignalR chỉ chạy sau khi commit. `InvoiceStatusHistory` là append-only (UC-72 BR-003), không sửa/xóa.                                                                                                                         |
| R15 | **Hiệu ứng lên chuyến:** khi `DEPOSIT` chuyển `PAID` (IV8 hoặc IV12) → `TransportPlan` chưa hủy mới nhất của Booking `DRAFT`/`PENDING` → `APPROVED`, `approved_at = now()`, `approved_by_employee_id` = LM gọi (IV8) hoặc `null` (IV12, hệ thống tự duyệt). Chưa có plan thì bỏ qua, không lỗi (O-F6-04). `FINAL` `PAID` mở cổng R6 (không đổi cột nào).                                                                                                                  |
| R16 | **Dòng `EMERGENCY_COST`:** `FINAL` tự gồm **mỗi `EmergencyCostRequest` `APPROVED` của chuyến một dòng** (`itemType = EMERGENCY_COST`, `quantity = 1`, `price = approvedAmount`, `emergencyCostRequestId` = mã yêu cầu); còn yêu cầu chi phí `PENDING` thì chưa lập được `FINAL` (`422 PENDING_EMERGENCY_COSTS`). Mỗi yêu cầu chỉ nằm trong một hóa đơn `FINAL` chưa hủy; hủy `FINAL` nhả liên kết để lập lại được. Với `SUPPLEMENTARY` LM vẫn **nhập tay** dòng `EMERGENCY_COST` (`emergencyCostRequestId = null`). |
| R17 | **Thanh toán online (UC-70):** chỉ `DEPOSIT`/`FINAL`/`SUPPLEMENTARY` ở `ISSUED`/`OVERDUE`. IV11 tạo `Receipt` `PENDING`; **chỉ webhook hợp lệ (IV12) mới chuyển `Receipt` → `CONFIRMED` và hóa đơn → `PAID`**; redirect về FE không đủ để xác nhận. Webhook phải xác thực bằng header `X-Secret-Key` (SePay IPN, auth `SECRET_KEY`) và idempotent. Webhook báo thất bại/hết hạn → `Receipt` `FAILED`, hóa đơn giữ nguyên để trả lại.                                                                                     |
| R18 | **Phân quyền & hiển thị Claim (Mục 10):** chỉ `LOGISTICS_MANAGER` và `CUSTOMER`. Customer chỉ thấy claim của mình (`Claim.customer_id`); claim/Booking của người khác → `404`. Customer **không** thấy `internalNote`, `correctiveAction`, `pickupHandover`, `healthLogSummary`, `incidents`, `billing`. `TS`, `RC/FC`, `DRV`, `ESC` → `403` (O-F6-14). Server luôn kiểm role, không chỉ ẩn nút ở FE. |
| R19 | **Điều kiện gửi khiếu nại (UC-63, BR-037):** Booking thuộc Customer, Transport có biên bản `DELIVERY` ở `COMPLETED` (lấy biên bản mới nhất nếu có nhiều) và `now ≤ completed_at + 24 giờ`. Thiếu biên bản → `422 HANDOVER_NOT_COMPLETED`; quá hạn → `422 CLAIM_WINDOW_EXPIRED`. **Không** giới hạn số claim trên một biên bản (UC-63 ALT-01). `Claim.handover_record_id` luôn là biên bản `DELIVERY` này; `currency = VND`. |
| R20 | **State machine Claim (O-F6-06):** `PENDING → APPROVED` (CL5, LM đồng ý bồi thường/xử lý: `resolutionType ≠ NO_COMPENSATION`) · `PENDING → REJECTED` (CL5, `NO_COMPENSATION`) · `APPROVED → RESOLVED` (CL7, đã bồi thường xong) · `PENDING → CANCELLED` (CL6). `RESOLVED`, `REJECTED`, `CANCELLED` là trạng thái cuối. `APPROVED` chỉ đi tiếp sang `RESOLVED`: không hủy, không sửa kết quả. `PENDING` gồm cả claim chưa ai mở (`reviewedAt = null`) lẫn đang xem xét. Mọi thao tác ghi dùng `lastUpdatedAt` → `409 CLAIM_MODIFIED`; sai trạng thái → `409 INVALID_CLAIM_STATUS`. |
| R21 | **Quy tắc chốt (CL5) và hoàn tất (CL7):** mỗi claim tối đa **một** `ClaimResolution` (`claim_id` unique); đã có → `409 CLAIM_ALREADY_RESOLVED`. `approvedCompensationAmount` là số nguyên VND: `> 0` với `COMPENSATION`, `PARTIAL_COMPENSATION`, `REFUND`; `0` với `NO_COMPENSATION`, `SERVICE_RECOVERY`; `OTHER` tùy chọn `≥ 0`. Không ràng buộc với `requestedCompensationAmount` (LM được duyệt khác số khách đề nghị). CL5 tạo `ClaimResolution` (`resolvedAt` = `now()` là lúc LM chốt) và đặt `Claim.status = APPROVED` hoặc `REJECTED` trong cùng transaction (R14); `Claim.resolvedAt` chỉ đặt khi claim `REJECTED` (= lúc chốt) hoặc `RESOLVED`. CL7 chỉ LM, chỉ claim `APPROVED`: đặt `status = RESOLVED`, `resolved_at = now()`, không đổi `ClaimResolution`. BE **không tự** chuyển `RESOLVED` khi `CREDIT_NOTE` được chi trả, vì DB không liên kết hóa đơn với claim (O-F6-03). |
| R22 | **Liên kết với hóa đơn `CREDIT_NOTE`:** BE **không tự tạo** hóa đơn; LM tạo bằng IV1/IV2 `type = CREDIT_NOTE` (R6 vẫn áp dụng). `billing.creditNote.eligible = true` khi Claim `APPROVED` ∧ `approvedCompensationAmount > 0` ∧ Booking có `FINAL` ở `PAID`. Nếu không, `blockedReason` lần lượt là `CLAIM_NOT_APPROVED` (chưa chốt, đã từ chối, đã hủy hoặc đã `RESOLVED`), `NO_COMPENSATION_APPROVED`, `FINAL_NOT_PAID` (gồm cả chưa có `FINAL`). `suggestedItem` = `{ itemType: OTHER, description: "Compensation for claim {claimCode}", quantity: 1, price: approvedCompensationAmount }`; `CREDIT_NOTE` không tính thuế nên `grandTotal` đúng bằng số được duyệt (O-F6-10). LM ghi `claimCode` vào `note` (O-F6-03). |
| R23 | **Công thức `FinancialReport` (UC-66, O-F6-11):** khoản **thu** = hóa đơn `FINAL` + `SUPPLEMENTARY` ở trạng thái `≠ CANCELLED`; khoản **chi** = chi phí khẩn cấp. `totalInvoicedAmount` = Σ `total_amount` (`FINAL`, `SUPPLEMENTARY`). `totalPaidAmount` = Σ `Receipt` `CONFIRMED` của hai loại đó. `outstandingAmount = totalInvoicedAmount − totalPaidAmount`. `totalEmergencyCost` = Σ `EmergencyCostRequest.approved_amount` ở `APPROVED` thuộc `IncidentReport` của Transport. `DEPOSIT`, `QUOTATION`, `CREDIT_NOTE` **không** tính vào các số trên. `currency = VND`. `reconciliation.items[].issue` (kiểm trên hóa đơn `DEPOSIT`, `FINAL`, `SUPPLEMENTARY` ≠ `CANCELLED`): `PAID_WITHOUT_RECEIPT` (hóa đơn `PAID` không có `Receipt` `CONFIRMED`), `RECEIPT_AMOUNT_MISMATCH` (`Receipt.amount ≠ total_amount`), `RECEIPT_ON_UNPAID_INVOICE` (`Receipt` `CONFIRMED` nhưng hóa đơn ≠ `PAID`), `MULTIPLE_CONFIRMED_RECEIPTS` (vi phạm R10). Chỉ là cảnh báo, không chặn. |
| R24 | **Dòng gợi ý (`suggestedItems`, FS1; O-F6-12):** chỉ gợi ý, **không** tự lập hóa đơn. Nguồn đơn giá là `business/quotation.md` (mục 2 và 4). Dòng xe theo số ngựa của Booking: `≤ 3` Tier S `1.600`, `4–6` Tier M `2.400`, `≥ 7` Tier L `3.400`. Chín dòng chuẩn: `TRANSPORT_FEE` cước xe (qty 1) và phụ phí khoang `120`/ngựa; `HORSE_SERVICE_FEE` dinh dưỡng `35`/ngựa/ngày (qty = số ngựa × `transportDays`) và chăm sóc y tế `110`/ngựa; `HANDLING_FEE` dắt ngựa `50`/ngựa và khử trùng xe `150`/chuyến; `COMPLIANCE_FEE` khai báo `250`/bộ hồ sơ và khám BCP `90`/ngựa (hai dòng này chỉ khi chuyến có `ComplianceDossier`); `OTHER` bảo hiểm `80`/ngựa. `transportDays = max(1, ceil(giờ thực tế ÷ 24))` tính từ `actual_departure_at` đến `actual_arrival_at`, thiếu mốc thì dùng `2` (mặc định của bảng giá). Thêm dòng `EMERGENCY_COST` chỉ khi `totalEmergencyCost > 0`: `referenceAmount` = tổng, `suggestedPrice null`, LM tự quyết có tính cho khách không (R16, O-F6-13). Cước thuê ngoài (`RoutePlanRoute.outsourcing_cost_amount`) **không** gợi ý riêng vì bảng giá cước xe đã gồm vé phà/hầm. Giá gợi ý là giá niêm yết: Với `SUPPLEMENTARY` và `CREDIT_NOTE` LM được sửa trước khi gửi IV2 (IV2 vẫn áp R8); `QUOTATION`, `DEPOSIT`, `FINAL` do server dựng (R28) nên FS1 chỉ để tham khảo. |
| R25 | **Báo cáo (Mục 13):** chỉ `LM`; chỉ đọc. Tập chuyến nền = Transport `COMPLETED` có `completed_at` trong `[dateFrom 00:00, dateTo 23:59:59]` UTC. Chuyến thiếu dữ liệu để tính bị **loại** và đếm ở `excluded` (không làm lỗi API). Tỷ lệ làm tròn 1 chữ số thập phân; `previous`/`change` theo kỳ liền trước cùng độ dài; mẫu số bằng `0` → `null`. Chi tiết công thức nằm ở từng API (RA1–RA3) và O-F6-15, O-F6-16. |
| R26 | **Kiểm toán (Mục 14):** LM xem đầy đủ mọi khối; Customer xem bản rút gọn của chuyến thuộc Booking mình: ẩn nhân sự, biển số, chi phí thuê ngoài, ghi chú nội bộ, bản ghi `AuditDossier` `INTERNAL`, `FinancialReport`, `veterinarianNote`; biên bản chỉ `PICKUP`/`DELIVERY`; sự cố chỉ `HIGH`/`CRITICAL` và đã lược nội dung nội bộ. Xuất gói (AU3) chỉ cho Transport `COMPLETED`, job nền, **idempotent** cho cùng `(transportId, format, mode, người yêu cầu)` đang `QUEUED`/`PROCESSING`. Trạng thái job ở Redis (TTL 24 giờ), file có `sha256` và `manifest.json` (O-F6-17). |
| R27 | **Hiệu ứng hoàn tất chuyến (UC-65):** nằm trong cùng transaction với HO5 `DELIVERY` (R14), **trừ** việc tạo `FinancialReport` được chạy **sau commit** theo kiểu best-effort (lỗi chỉ ghi log, không làm hỏng HO5; FS1 tự tạo bù). `reportCode = FR-YYYYMMDD-XXXX` (cùng quy tắc sinh mã ở Mục 0). Chi tiết thay đổi và thông báo ở [Mục 11](#11-hoàn-tất-chuyến-hiệu-ứng-bổ-sung-uc-65). |
| R28 | **Công thức báo giá và dòng phí do server dựng (O-F6-12):** `QUOTATION` (1–9 ngựa), `DEPOSIT`, `FINAL` **không nhận `items`** (gửi → `422 INVOICE_ITEMS_GENERATED`); server dựng dòng từ các dòng giá (`PriceListItem`) của **bảng giá đang active** trong DB (`PriceList`, quản lý qua UC-78, UC-79, xem `business/price-list.md`); bảng khởi tạo "Default price list" mang giá của `business/quotation.md`. **`QUOTATION`**: 9 dòng (với bảng mặc định) theo số ngựa `n` và số ngày vận chuyển `d`. `d` lấy từ `transitDays` client gửi (1–60); không có thì ngày đến − ngày đi + 1 của Booking (kẹp 1–60); không có nữa thì 2. Cước xe theo dòng xe S (1–3 ngựa), M (4–6), L (7–9) ×1; phụ phí khoang ×n; dinh dưỡng ×n×d; y tế ×n; dắt ngựa ×n; khử trùng xe ×1; hồ sơ ×1; khám BCP ×n; bảo hiểm ×n. `note` tự thêm câu cảnh báo "Additional costs may arise during the trip and will be added to the final invoice." **`DEPOSIT`**: **một dòng** `OTHER` "Deposit 40% of quotation INV-…" bằng 40% subtotal của `QUOTATION` đã phát hành (làm tròn số nguyên VND, tính trước thuế); thuế 20% cộng một lần ở hóa đơn cọc. (40% và 20% là `deposit_rate` và `tax_rate` của bảng giá active, mặc định 40 và 20.) **`FINAL`**: các dòng của `QUOTATION` đã phát hành, cộng dòng chi phí khẩn cấp đã duyệt (R16), cộng dòng khấu trừ cọc (R5). `DEPOSIT`/`FINAL` cần `QUOTATION` đã phát hành (`409 QUOTATION_REQUIRED`). **Từ 10 ngựa** công thức không phủ: IV1 trả `items = []` và `isLocked = false`; `QUOTATION` do LM nhập tay và **bắt buộc có `note`**; gửi `QUOTATION` không kèm `items` → `422 HORSE_COUNT_UNSUPPORTED`. `transitDays` ngoài 1–60 → `400 VALIDATION_ERROR`. IV7 **tính lại** `DEPOSIT`/`FINAL` và so với bản nháp: khác → `409 INVOICE_SOURCE_CHANGED`. Bảng giá, công thức đầy đủ và ví dụ số: `business/price-list.md`, `business/quotation.md`, `Backend.Everything/clear-flow/COST_ESTIMATION_PROPOSAL.md`. |
| R29 | **Hạn thanh toán `dueDate`:** ngày giờ ISO 8601; request nhận `Z` hoặc offset (ví dụ `2026-11-15T17:00:00+07:00`), BE lưu và trả lại theo UTC. **Luôn gửi kèm múi giờ**: chuỗi chỉ có ngày (`2026-11-15`) hoặc không có offset được BE hiểu theo múi giờ của máy chủ nên không nên dùng. Phải `≥ thời điểm hiện tại` và `≤ hiện tại + 10 năm`, nếu không `400 VALIDATION_ERROR` (`dueDate`, "Due date must not be in the past."). Dữ liệu cũ (chỉ có ngày) đã được chuyển thành 23:59:59 UTC của ngày đó. `dueFrom`/`dueTo` của IV4 vẫn là ngày (khoảng ngày UTC). |
| R30 | **Thứ tự hạn thanh toán giữa các hóa đơn của một booking (04/11/2026):** `dueDate` phải **sau** hạn của hóa đơn đứng trước, so theo ngày UTC và nghiêm ngặt, chỉ tính hóa đơn chưa `CANCELLED` và đã có `dueDate`: `DEPOSIT` sau `QUOTATION`; `FINAL` sau `DEPOSIT` (không có `DEPOSIT` thì sau `QUOTATION`); `SUPPLEMENTARY` sau hạn lớn nhất của `QUOTATION` và `DEPOSIT`; `CREDIT_NOTE` sau `FINAL`. Trong chuỗi `QUOTATION` < `DEPOSIT` < `FINAL` còn kiểm chiều ngược lại: hạn của hóa đơn đứng trước phải **trước** hạn của hóa đơn đứng sau. Vi phạm thì `400 VALIDATION_ERROR` (`dueDate`, ví dụ "Due date must be after the DEPOSIT invoice due date (INV-…, 2026-11-15)." hoặc "Due date must be before …"). Áp dụng cho IV2 (tạo) và IV3 (sửa). |

---

## 3. Object dùng chung

Mọi `...Id` là `uuid` (string).

### 3.1. `Invoice` (chi tiết — IV2, IV3, IV6)

Cấu trúc dưới đây bám **mẫu hóa đơn của team** (các field `invoiceNumber`, `invoiceDate`, `dueDate`, `note`, `payment`, `customer`, `items`, `summary`, `contactPerson`), thêm các field kỹ thuật cần cho FE (`invoiceId`, `type`, `status`, …). Cột "Mô tả" tham chiếu [bảng field BE tính](#field-be-tính-khi-trả-response-không-lưu-db--be-đọc-trước).

| Field                    | Type                     | Mô tả                                                                                                                                    |
| ------------------------ | ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| `invoiceId`              | uuid                     |                                                                                                                                          |
| `invoiceNumber`          | string                   | `INV-YYYYMMDD-XXXX`                                                                                                                      |
| `type`                   | string                   | `invoice_type`                                                                                                                           |
| `status`                 | string                   | `invoice_status`                                                                                                                         |
| `isPaymentRequired`      | boolean                  | `false` với `QUOTATION`; FE hiện nhãn "Báo giá - Không yêu cầu thanh toán"                                                               |
| `invoiceDate`            | string (date)            | Ngày phát hành, hoặc ngày tạo nếu còn `DRAFT`                                                                                            |
| `dueDate`                | string (ISO 8601, UTC)   | Hạn thanh toán, gồm ngày và giờ (ví dụ `2026-11-15T10:30:00Z`), R29; với `QUOTATION` là hạn hiệu lực báo giá |
| `currency`               | string                   | Luôn `VND`                                                                                                                               |
| `note`                   | string \| null           | `billing_note`                                                                                                                           |
| `payment`                | object \| null           | ⏳ **P-01, P-02 — DB chưa thêm enum/field mới nên chưa xài được.** Dạng định sẵn: `{ method, qrCodeUrl }` (mẫu `method`: `CASH \| BANKING`). Hiện luôn trả `null` |
| `customer`               | object                   | `{ customerId, customerCode, name, phone, address, email }`; `phone`, `address` nullable                                                 |
| `items`                  | array                    | [`InvoiceItem`](#32-invoiceitem), thứ tự theo `createdAt` tăng dần                                                                       |
| `summary`                | object                   | `{ subtotal, discount, tax, taxRatePercent, depositDeduction, grandTotal }` — `discount` luôn `0`, `taxRatePercent` là `20` (riêng `CREDIT_NOTE` là `0`), R8        |
| `contactPerson`          | object                   | `{ name, email, phone }`; `phone` nullable                                                                                               |
| `issuedAt`, `paidAt`     | string \| null           | Timestamp                                                                                                                                |
| `cancelledAt`, `cancellationReason` | string \| null |                                                                                                                                          |
| `booking`                | object                   | `{ bookingId, bookingCode, status, originAddress, originCountry, destinationAddress, destinationCountry, requestedDepartureDate }`       |
| `transport`              | object \| null           | `{ transportId, transportCode, status }`                                              |
| `transportPlan`          | object \| null           | `{ transportPlanId, planCode, status }`                                                                                                  |
| `receipts`               | array                    | [`Receipt`](#33-receipt); rỗng nếu chưa có giao dịch                                                                                     |
| `availableActions`       | string[]                 | R12                                                                                                                                      |
| `createdAt`, `updatedAt` | string                   | `updatedAt` dùng cho `lastUpdatedAt`                                                                                                     |

### 3.2. `InvoiceItem`

| Field                      | Type           | Mô tả                                                                                                          |
| -------------------------- | -------------- | -------------------------------------------------------------------------------------------------------------- |
| `invoiceItemId`            | uuid \| null   | `null` trong response IV1 (chưa lưu)                                                                           |
| `itemType`                 | string         | `invoice_item_type`                                                                                            |
| `description`              | string         | ≤ 500 ký tự                                                                                                    |
| `itemDate`                 | string \| null | ⏳ **P-03 — DB chưa thêm field nên chưa xài được.** Dạng định sẵn `YYYY-MM-DD`; hiện luôn `null`               |
| `quantity`                 | integer        | Số nguyên `≥ 1`                                                                                                |
| `price`                    | integer        | Đơn giá VND `> 0`. Âm **chỉ** với dòng khấu trừ cọc                                                            |
| `total`                    | integer        | `quantity × price`; âm với dòng khấu trừ cọc                                                                   |
| `horse`                    | object \| null | `{ horseId, horseName }`; `null` = dòng chung cả chuyến                                                        |
| `emergencyCostRequestId`   | uuid \| null   | Có giá trị ở dòng `EMERGENCY_COST` của `FINAL` (mã yêu cầu chi phí đã duyệt, R16); các dòng khác `null`          |
| `isDepositDeduction`       | boolean        | R5. FE hiển thị read-only, không cho sửa/xóa                                                                   |
| `note`                     | string \| null |                                                                                                                |

### 3.3. `Receipt`

| Field                                       | Type           | Mô tả                                                                                               |
| ------------------------------------------- | -------------- | --------------------------------------------------------------------------------------------------- |
| `receiptId`, `receiptCode`                  |                | `RCP-YYYYMMDD-XXXX`                                                                                 |
| `amount`, `currency`                        | number, string | `amount = invoice.grandTotal`                                                                       |
| `paymentMethod`                             | string         | `payment_method` của DB: `CASH`, `BANK_TRANSFER`, `OTHER`                                           |
| `status`                                    | string         | `receipt_status`: `PENDING`, `CONFIRMED`, `FAILED` (Flow 6 không dùng `REFUNDED`)                   |
| `transactionReference`                      | string \| null | Mã giao dịch ngân hàng / chứng từ / mã giao dịch của cổng, ≤ 150 ký tự                              |
| `paidAt`, `confirmedAt`                     | string \| null | Timestamp; `null` khi `PENDING`/`FAILED`                                                            |
| `note`                                      | string \| null |                                                                                                     |
| `recordedBy`                                | object \| null | `{ accountId, fullName }` của LM ghi nhận; `null` nếu `Receipt` tạo qua cổng thanh toán             |

### 3.4. `InvoiceListItem` (IV4, IV5)

`invoiceId`, `invoiceNumber`, `type`, `status`, `bookingId`, `bookingCode`, `transportPlanId` (nullable), `customerName`, `totalAmount`, `currency`, `dueDate`, `issuedAt` (nullable), `paidAt` (nullable), `createdAt`, `updatedAt`.

### 3.5. `Claim` (CL2, CL4, CL5, CL6)

Ví dụ JSON đầy đủ ở [CL2](#cl2-gửi-khiếu-nại) (bản Customer) và [CL4](#cl4-chi-tiết-khiếu-nại) (bản LM). Khác nhau giữa hai bản ghi ở cột "Ai thấy".

| Field                                              | Type           | Ai thấy | Mô tả                                                                                                                         |
| -------------------------------------------------- | -------------- | ------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `claimId`, `claimCode`                              | uuid, string   | Cả hai  | `claimCode = CLM-YYYYMMDD-XXXX` (quy tắc sinh mã như Mục 0)                                                                    |
| `status`                                           | string         | Cả hai  | `claim_status` (R20)                                                                                                          |
| `claimType`                                        | string         | Cả hai  | `claim_type`                                                                                                                  |
| `title`, `description`                             | string         | Cả hai  |                                                                                                                               |
| `requestedCompensationAmount`                      | integer \| null | Cả hai  | VND, `null` = không đòi tiền                                                                                                  |
| `currency`                                         | string         | Cả hai  | Luôn `VND`                                                                                                                    |
| `evidenceNote`, `customerNote`                     | string \| null | Cả hai  |                                                                                                                               |
| `submittedAt`, `reviewedAt`, `resolvedAt`, `cancelledAt`, `cancellationReason` | string \| null | Cả hai  | `reviewedAt` theo O-F6-09; `resolvedAt` chỉ có khi `RESOLVED` hoặc `REJECTED`                                                                                |
| `customer`                                         | object         | Cả hai  | `{ customerId, customerCode, name, phone, email }`                                                                            |
| `booking`                                          | object         | Cả hai  | `{ bookingId, bookingCode }`                                                                                                  |
| `transport`                                        | object         | Cả hai  | `{ transportId, transportCode, status }`                                                                                      |
| `handover`                                         | object         | Cả hai  | CL2: `{ handoverRecordId, handoverCode, handoverType, status, completedAt, claimDeadline }`. LM (CL4/CL5) thêm `fromPartyName`, `toPartyName`, `horseConditionNote`, `discrepancyNote`, `senderSignatureUrl`, `receiverSignatureUrl` |
| `pickupHandover`                                   | object \| null | LM      | Biên bản `PICKUP` `COMPLETED` của Transport để đối chiếu tình trạng ngựa; `null` nếu không có                                    |
| `healthLogSummary`                                 | object         | LM      | `{ totalCount, abnormalCount, lastCheckedAt }`                                                                                |
| `incidents`                                        | array          | LM      | `{ incidentReportId, incidentCode, category, severity, status, occurredAt }`                                                   |
| `resolution`                                       | object \| null | Cả hai  | `{ claimResolutionId, resolutionType, approvedCompensationAmount, currency, resolutionSummary, resolvedAt }`; **LM** thêm `correctiveAction`, `internalNote` |
| `billing`                                          | object         | LM      | `{ finalInvoice, warning, creditNote, bookingCreditNotes }` (R22)                                                              |
| `availableActions`                                 | string[]       | Cả hai  | `CANCEL`, `RESOLVE`, `COMPLETE`, `CREATE_CREDIT_NOTE` (xem [bảng field BE tính](#field-be-tính-khi-trả-response-không-lưu-db--be-đọc-trước)) |
| `createdAt`, `updatedAt`                           | string         | Cả hai  | `updatedAt` dùng cho `lastUpdatedAt`                                                                                          |

### 3.6. `ClaimListItem` (CL3)

`claimId`, `claimCode`, `bookingId`, `bookingCode`, `customerName`, `claimType`, `status`, `title`, `requestedCompensationAmount` (nullable), `approvedCompensationAmount` (nullable, từ `ClaimResolution`), `currency`, `submittedAt`, `reviewedAt` (nullable), `resolvedAt` (nullable), `updatedAt`.

### 3.7. `FinancialReport` (FS1, FS2, FS3)

Ví dụ JSON đầy đủ ở [FS1](#fs1-xem-báo-cáo-thu-chi-của-chuyến).

| Field                                                         | Type              | Mô tả                                                                                                                   |
| ------------------------------------------------------------- | ----------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `serverTime`                                                  | string            | Thời điểm tính (để FE so với `generatedAt`)                                                                             |
| `financialReportId`, `reportCode`                             | uuid, string \| null | `FR-YYYYMMDD-XXXX`; `null` khi `isProvisional`                                                                       |
| `isProvisional`                                               | boolean           | `true` khi chuyến chưa `COMPLETED` (số tạm tính, không lưu)                                                              |
| `isStale`                                                     | boolean           | `true` khi dữ liệu nguồn đổi sau `generatedAt`                                                                           |
| `warnings`                                                    | string[]          | Ví dụ `TRANSPORT_NOT_COMPLETED`                                                                                         |
| `transport`, `booking`                                        | object            | `{ transportId, transportCode, status }`, `{ bookingId, bookingCode }`                                                  |
| `dossierTemplateId`                                           | uuid \| null      | Mẫu hồ sơ pháp lý của chuyến (`ComplianceDossier` `MAIN`)                                                                |
| `currency`                                                    | string            | Luôn `VND`                                                                                                              |
| `totalInvoicedAmount`, `totalPaidAmount`, `totalEmergencyCost`, `outstandingAmount` | integer | R23                                                                             |
| `summaryNote`                                                 | string \| null    | Ghi chú đánh giá của LM (FS3)                                                                                           |
| `generatedAt`                                                 | string \| null    | Thời điểm quét số liệu gần nhất                                                                                         |
| `reconciliation`                                              | object            | `{ hasMismatch, items[] }` (R23)                                                                                        |
| `suggestedItems`                                              | array             | R24. `{ itemType, description, quantity, suggestedPrice, referenceAmount, basis, sourceRefs[], warning }`                |
| `createdAt`, `updatedAt`                                      | string \| null    | `updatedAt` dùng cho `lastUpdatedAt` của FS3                                                                            |

---

## 4. Lập & sửa hóa đơn nháp (UC-67)

| #   | API                                       | Method & Endpoint                                              | Role |
| --- | ----------------------------------------- | -------------------------------------------------------------- | ---- |
| IV1 | Kiểm tra điều kiện & xem trước dòng phí   | `GET /bookings/{bookingId}/invoices/suggestion?type=`          | LM   |
| IV2 | Tạo hóa đơn nháp                          | `POST /bookings/{bookingId}/invoices`                          | LM   |
| IV3 | Sửa hóa đơn nháp                          | `PUT /invoices/{invoiceId}`                                    | LM   |

**Lấy `bookingId` ở đâu:**

| Lối vào                                                    | Lấy `bookingId` từ                                                                                                  |
| ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| Transport Plans (Actions, Plan Details)                    | Flow 3 TP2/TP3                                                                                                      |
| Invoice Detail → "Create another invoice for this transport" | `booking.bookingId` của IV6                                                                                       |

**Lỗi dùng chung (IV1, IV2, IV3):**

| HTTP | errorCode                       | Message                                                                                                          | Dùng ở      |
| ---- | ------------------------------- | ---------------------------------------------------------------------------------------------------------------- | ----------- |
| 404  | `BOOKING_NOT_FOUND`             | Booking not found                                                                                                | IV1, IV2    |
| 404  | `INVOICE_NOT_FOUND`             | Invoice not found                                                                                                | IV3         |
| 409  | `INVALID_BOOKING_STATUS`        | Booking must be APPROVED                                                                  | IV1, IV2    |
| 409  | `INVALID_TRANSPORT_STATUS`      | Transport status does not allow this invoice type                                                                | IV1, IV2    |
| 409  | `INVOICE_ALREADY_EXISTS`        | An unresolved invoice of the same type already exists. Please edit or cancel the existing invoice.               | IV1, IV2    |
| 409  | `FINAL_INVOICE_ALREADY_EXISTS`  | This booking already has a FINAL invoice. A second FINAL invoice is only allowed after the previous one is cancelled. | IV1, IV2 |
| 409  | `INVOICE_LOCKED`                | Only DRAFT invoices can be edited                                                                                | IV3         |
| 409  | `INVOICE_MODIFIED`              | The invoice was just modified. Please reload the page                                                            | IV3         |
| 422  | `UNPAID_FINAL_INVOICE`          | Cannot create a claim/compensation invoice. The FINAL invoice of this booking must be PAID first.                | IV1, IV2    |
| 409  | `QUOTATION_REQUIRED`            | An issued quotation is required before creating this invoice                                                     | IV1, IV2, IV3 (`DEPOSIT`, `FINAL`) |
| 422  | `INVOICE_ITEMS_GENERATED`       | Fee lines for this invoice type are generated by the system and cannot be edited                                 | IV2, IV3 (`QUOTATION` 1–9 ngựa, `DEPOSIT`, `FINAL`) |
| 422  | `PENDING_EMERGENCY_COSTS`       | Emergency cost requests are still pending. Approve or reject them before creating the final invoice              | IV1, IV2, IV3 (`FINAL`) |
| 422  | `HORSE_COUNT_UNSUPPORTED`       | The formula covers 1 to 9 horses. Enter the quotation lines manually                                             | IV2, IV3 (`QUOTATION` từ 10 ngựa, thiếu `items`) |

`403 FORBIDDEN` message ở IV2: `Only Logistics Manager is authorized to create invoices.`

### IV1. Kiểm tra điều kiện & xem trước dòng phí

UC-67 bước 3–4. FE gọi ngay khi LM chọn `type` trong form tạo, để (a) chặn sớm các lỗi R3/R4/R6, (b) lấy **dòng phí do server dựng** (R28) cho `QUOTATION`, `DEPOSIT`, `FINAL` và (c) biết có được sửa dòng hay không (`isLocked`). **Không ghi DB.** Với `SUPPLEMENTARY` và `CREDIT_NOTE`, `items` là `[]` vì LM tự nhập.

`GET /api/v1/bookings/{bookingId}/invoices/suggestion?type=DEPOSIT`

| Query         | Type    | Bắt buộc | Mô tả                                                                                 |
| ------------- | ------- | -------- | ------------------------------------------------------------------------------------- |
| `type`        | string  | Yes      | `invoice_type`                                                                        |
| `transitDays` | integer | No       | Chỉ có nghĩa với `QUOTATION`: số ngày vận chuyển 1–60 (R28). Ngoài khoảng → `400 VALIDATION_ERROR` |

`items` trả về: `QUOTATION` (1–9 ngựa) — 9 dòng của công thức; `DEPOSIT` — một dòng cọc 40%; `FINAL` — các dòng báo giá, dòng chi phí khẩn cấp đã duyệt (kèm `emergencyCostRequestId`) và mỗi `DEPOSIT` `PAID` một dòng khấu trừ (`isDepositDeduction = true`); `QUOTATION` từ 10 ngựa, `SUPPLEMENTARY`, `CREDIT_NOTE` — `[]`.

`isLocked = true` khi các dòng do server dựng (client không được gửi `items`); `false` khi LM nhập tay (`QUOTATION` từ 10 ngựa, `SUPPLEMENTARY`, `CREDIT_NOTE`). `pricing` là `null` với `SUPPLEMENTARY` và `CREDIT_NOTE`.

**`200 OK`** (ví dụ `DEPOSIT` của booking 4 ngựa, báo giá có subtotal 4.880)

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Invoice precheck retrieved successfully",
  "value": {
    "bookingId": "uuid",
    "bookingCode": "REQ-20261001-0005",
    "bookingStatus": "APPROVED",
    "transportId": "uuid",
    "transportStatus": "READY",
    "type": "DEPOSIT",
    "currency": "VND",
    "isPaymentRequired": true,
    "items": [
      {
        "invoiceItemId": null,
        "itemType": "OTHER",
        "description": "Deposit 40% of quotation INV-20261002-0003",
        "itemDate": null,
        "quantity": 1,
        "price": 1952,
        "total": 1952,
        "horse": null,
        "emergencyCostRequestId": null,
        "isDepositDeduction": false,
        "note": null
      }
    ],
    "pricing": {
      "version": "QUOTATION_V1",
      "horseCount": 4,
      "transitDays": null,
      "vehicleTier": null,
      "depositRatePercent": 40,
      "taxRatePercent": 20
    },
    "isLocked": true
  }
}
```

`pricing.transitDays` và `pricing.vehicleTier` (`S`, `M`, `L`) chỉ có giá trị với `QUOTATION` 1–9 ngựa, ngoài ra `null`. `currency`: luôn `VND`. Lỗi riêng: các lỗi ở bảng dùng chung (đặc biệt `409 QUOTATION_REQUIRED` khi `type = DEPOSIT`/`FINAL` chưa có báo giá đã phát hành, `422 PENDING_EMERGENCY_COSTS` khi `type = FINAL`, `422 UNPAID_FINAL_INVOICE` khi `type = CREDIT_NOTE`, `409 FINAL_INVOICE_ALREADY_EXISTS` khi `type = FINAL`).

### IV2. Tạo hóa đơn nháp

UC-67 bước 5–8, ALT-01 → ALT-03. Một transaction (R14): sinh `invoiceNumber`, **dựng dòng phí của `QUOTATION`/`DEPOSIT`/`FINAL` ở server (R28)** hoặc nhận dòng LM nhập (`SUPPLEMENTARY`, `CREDIT_NOTE`, `QUOTATION` từ 10 ngựa), tính tiền (R8), lưu `Invoice` (`status = DRAFT`, `employee_id` = LM gọi) + `InvoiceItem`, thêm dòng khấu trừ cọc nếu `FINAL` (R5), ghi `InvoiceStatusHistory` `CREATE` (`previous_status = null`, `new_status = DRAFT`).

`POST /api/v1/bookings/{bookingId}/invoices`

| Field                    | Type           | Bắt buộc   | Mô tả                                                                                                              |
| ------------------------ | -------------- | ---------- | ------------------------------------------------------------------------------------------------------------------ |
| `type`                   | string         | Yes        | `invoice_type`                                                                                                     |
| `dueDate`                | string (ISO 8601) | Yes     | Ngày giờ, nên có `Z` hoặc offset; không được ở quá khứ (R29)                                                       |
| `note`                   | string         | No         | `billing_note`. **Bắt buộc** với `QUOTATION` từ 10 ngựa (nhập tay)                                                 |
| `transitDays`            | integer        | No         | Chỉ với `QUOTATION`: số ngày vận chuyển 1–60 (R28)                                                                 |
| `payment`                | object         | No         | ⏳ **P-01, P-02 — DB chưa thêm enum/field mới nên chưa xài được.** BE bỏ qua field này. Dạng định sẵn: `{ method, qrCodeUrl }` |
| `items`                  | array          | Chỉ `SUPPLEMENTARY`, `CREDIT_NOTE`, `QUOTATION` từ 10 ngựa (được rỗng) | **Không gửi** với `QUOTATION` 1–9 ngựa, `DEPOSIT`, `FINAL` (`422 INVOICE_ITEMS_GENERATED`). Rỗng thì vẫn lưu nháp được, nhưng IV7 sẽ từ chối. **Không** gửi dòng khấu trừ cọc |
| `items[].itemType`       | string         | Yes        | `invoice_item_type`                                                                                                |
| `items[].description`    | string         | Yes        | ≤ 500 ký tự                                                                                                        |
| `items[].itemDate`       | string (date)  | No         | ⏳ **P-03 — chưa xài được.** BE bỏ qua                                                                              |
| `items[].quantity`       | integer        | Yes        | Số nguyên `≥ 1`                                                                                                    |
| `items[].price`          | integer        | Yes        | Số nguyên VND `> 0`                                                                                                |
| `items[].horseId`        | uuid           | No         | Phải là ngựa thuộc Booking                                                                                         |
| `items[].note`           | string         | No         |                                                                                                                    |

Không có `discountAmount`, `taxRatePercent`, `emergencyCostRequestId`: không giảm giá, thuế cố định 20% (riêng `CREDIT_NOTE` 0%, R8); `emergencyCostRequestId` do server gắn ở dòng chi phí khẩn cấp của `FINAL` (R16).

Ví dụ `SUPPLEMENTARY` (loại LM nhập dòng):

```json
{
  "type": "SUPPLEMENTARY",
  "dueDate": "2026-11-19T17:00:00Z",
  "note": "Supplementary charges for REQ-20261001-0005",
  "items": [
    {
      "itemType": "EMERGENCY_COST",
      "description": "Emergency cost: tyre replacement",
      "quantity": 1,
      "price": 3500000,
      "horseId": null,
      "note": null
    },
    {
      "itemType": "OTHER",
      "description": "Extra night of stabling",
      "quantity": 2,
      "price": 1000000,
      "horseId": null,
      "note": null
    }
  ]
}
```

Ví dụ `DEPOSIT`, `QUOTATION` (1–9 ngựa) hoặc `FINAL` chỉ gồm `type`, `dueDate`, `note` (và `transitDays` cho `QUOTATION`), **không có `items`**:

```json
{ "type": "DEPOSIT", "dueDate": "2026-11-15T17:00:00Z", "note": "Deposit for REQ-20261001-0005" }
```

**`201 Created`** — `value` là object [`Invoice`](#31-invoice-chi-tiết--iv2-iv3-iv6) đầy đủ (ví dụ cho `SUPPLEMENTARY` ở trên; `DEPOSIT`/`QUOTATION`/`FINAL` có cùng cấu trúc, `items` do server dựng và `FINAL` có thêm dòng khấu trừ cọc):

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Invoice created successfully",
  "value": {
    "invoiceId": "uuid",
    "invoiceNumber": "INV-20261112-0001",
    "type": "SUPPLEMENTARY",
    "status": "DRAFT",
    "isPaymentRequired": true,
    "invoiceDate": "2026-11-12",
    "dueDate": "2026-11-19T17:00:00Z",
    "currency": "VND",
    "note": "Supplementary charges for REQ-20261001-0005",
    "payment": null,
    "customer": {
      "customerId": "uuid",
      "customerCode": "CUS-0001",
      "name": "Example Racing Club",
      "phone": "+33 1 23 45 67 89",
      "address": "12 Rue des Courses, Chantilly, France",
      "email": "contact@exampleracing.com"
    },
    "items": [
      {
        "invoiceItemId": "uuid",
        "itemType": "EMERGENCY_COST",
        "description": "Emergency cost: tyre replacement",
        "itemDate": null,
        "quantity": 1,
        "price": 3500000,
        "total": 3500000,
        "horse": null,
        "emergencyCostRequestId": null,
        "isDepositDeduction": false,
        "note": null
      },
      {
        "invoiceItemId": "uuid",
        "itemType": "OTHER",
        "description": "Extra night of stabling",
        "itemDate": null,
        "quantity": 2,
        "price": 1000000,
        "total": 2000000,
        "horse": null,
        "emergencyCostRequestId": null,
        "isDepositDeduction": false,
        "note": null
      }
    ],
    "summary": {
      "subtotal": 5500000,
      "discount": 0,
      "tax": 1100000,
      "taxRatePercent": 20,
      "depositDeduction": 0,
      "grandTotal": 6600000
    },
    "contactPerson": {
      "name": "Le Hoang Phuc",
      "email": "phuc.lh@pegaxus.example",
      "phone": "+84 90 123 4567"
    },
    "issuedAt": null,
    "paidAt": null,
    "cancelledAt": null,
    "cancellationReason": null,
    "booking": {
      "bookingId": "uuid",
      "bookingCode": "REQ-20261001-0005",
      "status": "APPROVED",
      "originAddress": "Haras de Chantilly, Paris",
      "originCountry": "France",
      "destinationAddress": "Newmarket Stables, London",
      "destinationCountry": "United Kingdom",
      "requestedDepartureDate": "2026-10-27"
    },
    "transport": { "transportId": "uuid", "transportCode": "TR-20261001-0005", "status": "COMPLETED" },
    "transportPlan": { "transportPlanId": "uuid", "planCode": "TP-20261001-0001", "status": "APPROVED" },
    "receipts": [],
    "availableActions": ["EDIT", "ISSUE", "CANCEL", "CREATE_ANOTHER"],
    "createdAt": "2026-11-12T08:00:00Z",
    "updatedAt": "2026-11-12T08:00:00Z"
  }
}
```

> **Kiểm (R8):** `subtotal = 3.500.000 + 2 × 1.000.000 = 5.500.000`; `tax = 20% × 5.500.000 = 1.100.000`; `grandTotal = 6.600.000`. Ví dụ ở các API sau rút gọn các field không đổi. Số liệu `DEPOSIT`/`FINAL` tính theo công thức báo giá nằm ở `COST_ESTIMATION_PROPOSAL.md`.
>
> `payment` và `itemDate` trong ví dụ là `null` vì ⏳ P-01 → P-03 chưa xài được; khi BE cập nhật DB, `payment` có dạng `{ "method": "<enum mới>", "qrCodeUrl": "/images/qr.png" }` và `itemDate` là `YYYY-MM-DD`.

Lỗi riêng thêm (ngoài bảng dùng chung): `400 VALIDATION_ERROR` — `items[i].quantity`/`items[i].price` ≤ 0 ("Quantity and unit price must be greater than 0"), `quantity` không phải số nguyên ("Quantity must be a whole number"), `price` có phần thập phân ("Amount must be a whole number of VND"), `items[i].horseId` không thuộc Booking, `dueDate` ở quá khứ ("Due date must not be in the past.") hoặc quá 10 năm, `transitDays` ngoài 1–60, `QUOTATION` nhập tay thiếu `note`.

### IV3. Sửa hóa đơn nháp

UC-67 ALT-04. Chỉ khi `status = DRAFT` (R9). `type` **không đổi** được (gửi giá trị khác `400 VALIDATION_ERROR`). Với `SUPPLEMENTARY`, `CREDIT_NOTE`, `QUOTATION` từ 10 ngựa, `items` là **thay thế toàn bộ**: dòng có `invoiceItemId` = giữ và cập nhật, dòng không có = thêm mới, dòng cũ vắng mặt = xóa. Với `QUOTATION` (1–9 ngựa), `DEPOSIT`, `FINAL`, **không gửi `items`** (`422 INVOICE_ITEMS_GENERATED`): BE **dựng lại** toàn bộ dòng theo báo giá, chi phí khẩn cấp đã duyệt và các `DEPOSIT` `PAID` tại thời điểm này (R28, R16, R5), nên bản nháp luôn phản ánh dữ liệu mới nhất; `transitDays` đổi được số ngày của `QUOTATION`. BE tính lại tiền (R8). Không ghi `InvoiceStatusHistory`; chỉ đổi `updated_at`.

`PUT /api/v1/invoices/{invoiceId}`

Body giống IV2, bỏ `type`, thêm:

| Field                   | Type   | Bắt buộc | Mô tả                                   |
| ----------------------- | ------ | -------- | --------------------------------------- |
| `lastUpdatedAt`         | string | Yes      | Chống ghi đè                            |
| `items[].invoiceItemId` | uuid   | No       | Có = dòng đã lưu; vắng = dòng mới (chỉ với loại nhập tay) |

Ví dụ sửa `SUPPLEMENTARY` (gia hạn):

```json
{
  "lastUpdatedAt": "2026-11-12T08:00:00Z",
  "dueDate": "2026-11-26T17:00:00Z",
  "note": "Supplementary charges for REQ-20261001-0005 (extended due date)",
  "items": [
    {
      "invoiceItemId": "uuid",
      "itemType": "EMERGENCY_COST",
      "description": "Emergency cost: tyre replacement",
      "quantity": 1,
      "price": 3500000,
      "horseId": null,
      "note": null
    }
  ]
}
```

Ví dụ sửa `FINAL` (BE dựng lại dòng): `{ "lastUpdatedAt": "2026-11-12T08:00:00Z", "dueDate": "2026-11-26T17:00:00Z", "note": "..." }`.

**`200 OK`** — trả `Invoice` đầy đủ (cùng cấu trúc IV2), `updatedAt` mới.

---

## 5. Xem hóa đơn (UC-69)

| #   | API                             | Method & Endpoint                          | Role                                                          |
| --- | ------------------------------- | ------------------------------------------ | ------------------------------------------------------------- |
| IV4 | Danh sách hóa đơn toàn hệ thống | `GET /invoices`                            | LM                                                            |
| IV5 | Danh sách hóa đơn của Booking   | `GET /bookings/{bookingId}/invoices`       | LM (mọi Booking), CUS (Booking của mình)                      |
| IV6 | Chi tiết hóa đơn                | `GET /invoices/{invoiceId}`                | LM (mọi hóa đơn), CUS (hóa đơn đã phát hành của Booking mình) |

**Mapping lối vào UC-69:**

| Lối vào                                                          | Role    | API                                                                          |
| ---------------------------------------------------------------- | ------- | ---------------------------------------------------------------------------- |
| Sidebar "Invoices"                                               | LM      | IV4                                                                          |
| Transport Plans → Actions "View Invoices"                        | LM      | IV4 với `transportPlanId`, hoặc IV5 với `bookingId` của plan                 |
| Transport Plan Details → tab "Invoices"                          | LM      | IV5                                                                          |
| My Bookings → Booking Details → tab "Invoices" (**duy nhất**)    | CUS     | IV5                                                                          |
| Mở một hóa đơn từ danh sách                                      | LM, CUS | IV6                                                                          |

**Lỗi riêng:**

| HTTP | errorCode           | Message                             | Dùng ở | Khi nào                                                                                       |
| ---- | ------------------- | ----------------------------------- | ------ | --------------------------------------------------------------------------------------------- |
| 404  | `BOOKING_NOT_FOUND` | Booking not found                   | IV5    | Không tồn tại, hoặc Customer gọi Booking không thuộc mình                                     |
| 404  | `INVOICE_NOT_FOUND` | Invoice not found                   | IV6    | Không tồn tại, hoặc Customer gọi hóa đơn của Booking không thuộc mình (UC-69 EXC-01)          |
| 403  | `FORBIDDEN`         | Customer cannot view draft invoices | IV6    | Customer gọi hóa đơn của **chính mình** nhưng chưa từng phát hành (UC-69 EXC-02)              |
| 403  | `FORBIDDEN`         | Customer cannot access the invoice list | IV4 | Customer gọi `GET /invoices` (UC-69 EXC-03)                                                  |

### IV4. Danh sách hóa đơn toàn hệ thống

`GET /api/v1/invoices?pageIndex=1&pageSize=20&type=FINAL&status=ISSUED&search=INV-2026&sortBy=createdAt:desc`

| Query                     | Type          | Bắt buộc | Mô tả                                                                          |
| ------------------------- | ------------- | -------- | ------------------------------------------------------------------------------ |
| `type`                    | string        | No       | `invoice_type`                                                                 |
| `status`                  | string        | No       | `invoice_status`                                                               |
| `bookingId`               | uuid          | No       | Lọc theo Booking                                                               |
| `transportPlanId`         | uuid          | No       | Lọc theo chuyến (lối vào từ Transport Plans)                                   |
| `issuedFrom` / `issuedTo` | string (date) | No       | Khoảng `issued_at`                                                             |
| `dueFrom` / `dueTo`       | string (date) | No       | Khoảng ngày UTC của `dueDate`; `dueTo` gồm hết ngày cuối (R29)                 |
| `search`                  | string        | No       | `invoiceNumber`, `bookingCode`, `customerName`                                 |
| `sortBy`                  | string        | No       | `createdAt`, `issuedAt`, `dueDate`, `totalAmount`. Mặc định `createdAt:desc`   |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Invoices retrieved successfully",
  "value": {
    "items": [
      {
        "invoiceId": "uuid",
        "invoiceNumber": "INV-20261105-0001",
        "type": "FINAL",
        "status": "ISSUED",
        "bookingId": "uuid",
        "bookingCode": "REQ-20261001-0005",
        "transportPlanId": "uuid",
        "customerName": "Example Racing Club",
        "totalAmount": 151800000,
        "currency": "VND",
        "dueDate": "2026-11-15T10:30:00Z",
        "issuedAt": "2026-11-05T09:00:00Z",
        "paidAt": null,
        "createdAt": "2026-11-05T08:00:00Z",
        "updatedAt": "2026-11-05T09:00:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### IV5. Danh sách hóa đơn của Booking

`GET /api/v1/bookings/{bookingId}/invoices?pageIndex=1&pageSize=20&type=&status=&sortBy=createdAt:desc`

Query như IV4 nhưng chỉ `type`, `status`, `sortBy`, phân trang. **Customer:** BE tự thêm điều kiện `issued_at IS NOT NULL` (R1) — thấy `ISSUED`, `PAID`, `OVERDUE` và `CANCELLED` (chỉ khi đã từng phát hành); không bao giờ thấy `DRAFT` hay `DRAFT` bị hủy.

**`200 OK`** — cùng cấu trúc IV4 (`items` là [`InvoiceListItem`](#34-invoicelistitem-iv4-iv5)).

### IV6. Chi tiết hóa đơn

`GET /api/v1/invoices/{invoiceId}`

**`200 OK`** — `value` là object [`Invoice`](#31-invoice-chi-tiết--iv2-iv3-iv6) đầy đủ (ví dụ ở IV2). Khác biệt theo role:

- **Customer:** `availableActions` theo R12 (`["PAY_NOW"]` hoặc `[]`); `receipts` hiển thị đầy đủ; các dòng khấu trừ cọc và `summary` hiển thị như LM.
- **LM:** `availableActions` theo R12.
- Hóa đơn `FINAL` đã `PAID` qua IV8: `receipts` có một phần tử, `paidAt` có giá trị:

```json
{
  "receipts": [
    {
      "receiptId": "uuid",
      "receiptCode": "RCP-20261110-0001",
      "amount": 151800000,
      "currency": "VND",
      "paymentMethod": "BANK_TRANSFER",
      "status": "CONFIRMED",
      "transactionReference": "FT26314123456",
      "paidAt": "2026-11-10T03:20:00Z",
      "confirmedAt": "2026-11-10T04:00:00Z",
      "note": "Matched with bank statement 10/11",
      "recordedBy": { "accountId": "uuid", "fullName": "Le Hoang Phuc" }
    }
  ]
}
```

---

## 6. Phát hành hóa đơn (UC-68)

| #   | API                | Method & Endpoint                      | Role |
| --- | ------------------ | -------------------------------------- | ---- |
| IV7 | Phát hành hóa đơn  | `POST /invoices/{invoiceId}/issue`     | LM   |

**Lỗi riêng:**

| HTTP | errorCode                    | Message                                                                                         | Khi nào                                                                                           |
| ---- | ---------------------------- | ----------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| 404  | `INVOICE_NOT_FOUND`          | Invoice not found                                                                               |                                                                                                   |
| 409  | `INVALID_INVOICE_STATUS`     | Invoice must be in DRAFT status to be issued                                                    | Không phải `DRAFT` (UC-68 EXC-01)                                                                 |
| 409  | `INVOICE_MODIFIED`           | The invoice was just modified. Please reload the page                                           | `lastUpdatedAt` lệch                                                                              |
| 409  | `DEPOSIT_DEDUCTION_CHANGED`  | The paid deposits changed after this draft was saved. Please open the draft and save it again   | `FINAL` nháp: tập `DEPOSIT` `PAID` khác với các dòng khấu trừ đang có                             |
| 409  | `INVOICE_SOURCE_CHANGED`     | The quotation or emergency costs changed after this draft was saved. Please open the draft and save it again | `DEPOSIT`/`FINAL` nháp: tổng dòng tính lại khác với bản nháp (báo giá hoặc chi phí khẩn cấp đổi sau khi lưu) |
| 422  | `EMPTY_INVOICE_ITEMS`        | The invoice must have at least one fee line before it can be issued                             | Không còn dòng phí nào ngoài dòng khấu trừ cọc (UC-68 EXC-02)                                     |
| 422  | `INVOICE_TOTAL_NOT_POSITIVE` | Invoice total must be greater than 0                                                            | `grandTotal ≤ 0` (ví dụ tiền cọc lớn hơn tổng phí sau thuế)                                       |

### IV7. Phát hành hóa đơn

UC-68. Một transaction (R14): `status = ISSUED`, `issued_at = now()`, `employee_id` = LM gọi; khóa nội dung (R9); ghi `InvoiceStatusHistory` `ISSUE` (`DRAFT → ISSUED`); `Queue` thông báo + `OutboxMessage` email cho Customer. Phát hành **không** đổi `TransportPlan` (R15). Với `QUOTATION`, **không** đặt lịch quá hạn (UC-68 ALT-01). Với `DEPOSIT` và `FINAL`, BE **tính lại** dòng phí từ báo giá và chi phí khẩn cấp hiện tại rồi so với bản nháp (R28); lệch → `409 INVOICE_SOURCE_CHANGED`. Hóa đơn phát hành xong có hạn `dueDate` (R29); quá hạn thì job R13 chuyển `OVERDUE`.

`POST /api/v1/invoices/{invoiceId}/issue`

```json
{ "lastUpdatedAt": "2026-11-05T08:00:00Z" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Invoice issued successfully",
  "value": {
    "invoiceId": "uuid",
    "invoiceNumber": "INV-20261105-0001",
    "type": "FINAL",
    "status": "ISSUED",
    "invoiceDate": "2026-11-05",
    "issuedAt": "2026-11-05T09:00:00Z",
    "grandTotal": 151800000,
    "currency": "VND",
    "dueDate": "2026-11-15T10:30:00Z",
    "availableActions": ["RECORD_PAYMENT", "CANCEL", "CREATE_ANOTHER"],
    "updatedAt": "2026-11-05T09:00:00Z"
  }
}
```

---

## 7. Thanh toán & ghi nhận thanh toán (UC-70)

UC-70 có hai hình thức:

| Hình thức                                  | Ai                  | API  | `Receipt`                                                         |
| ------------------------------------------ | ------------------- | ---- | ----------------------------------------------------------------- |
| Thanh toán online qua cổng (chuyển khoản/QR) | Customer           | IV11 (khởi tạo) → IV12 (webhook xác nhận) | `PENDING` → `CONFIRMED` hoặc `FAILED`            |
| Ghi nhận thủ công (tiền mặt, chuyển khoản đối soát ngoài, chi trả `CREDIT_NOTE`) | LM | IV8 | tạo thẳng `CONFIRMED`                                             |

| #    | API                                | Method & Endpoint                            | Role                       |
| ---- | ---------------------------------- | -------------------------------------------- | -------------------------- |
| IV8  | Ghi nhận thanh toán thủ công       | `POST /invoices/{invoiceId}/receipts`        | LM                         |
| IV11 | Thanh toán ngay (khởi tạo online)  | `POST /invoices/{invoiceId}/online-payments` | CUS (chủ Booking)          |
| IV12 | Webhook cổng thanh toán            | `POST /payments/webhook`                     | Cổng thanh toán (công khai) |

**Lỗi riêng (IV8, IV11):**

| HTTP | errorCode                        | Message                                                                                    | Dùng ở     | Khi nào                                                                          |
| ---- | -------------------------------- | ------------------------------------------------------------------------------------------ | ---------- | -------------------------------------------------------------------------------- |
| 404  | `INVOICE_NOT_FOUND`              | Invoice not found                                                                          | IV8, IV11  | Không tồn tại, hoặc Customer gọi hóa đơn không thuộc mình / chưa phát hành       |
| 409  | `INVALID_INVOICE_STATUS`         | Cannot pay an invoice in status {status}                                                   | IV8, IV11  | `DRAFT`, `PAID`, `CANCELLED` (UC-70 EXC-02)                                      |
| 422  | `UNPAYABLE_INVOICE_TYPE`         | This invoice type cannot be paid                                                           | IV8, IV11  | `QUOTATION` (UC-70 EXC-01), và `CREDIT_NOTE` ở IV11 (khoản chi ra, không online). Kiểm **trước** `INVALID_INVOICE_STATUS` |
| 422  | `PARTIAL_PAYMENT_NOT_SUPPORTED`  | Only full payment of the invoice total is accepted                                         | IV8        | `amount ≠ grandTotal` (UC-70 EXC-03)                                             |
| 409  | `PAYMENT_IN_PROGRESS`            | A payment for this invoice is being processed                                              | IV9        | Đã chốt, O-F6-01 (ghi ở Mục 8)                                                    |
| 502  | `PAYMENT_GATEWAY_ERROR`          | Payment gateway is unavailable. Please try again later                                    | IV11       | Gọi cổng thất bại; không tạo `Receipt`                                           |

### IV8. Ghi nhận thanh toán thủ công

UC-70 ALT-01. FE khóa `amount` = `grandTotal` (VND); server **vẫn kiểm lại** (R10). Một transaction (R14):

1. Tạo `Receipt` `CONFIRMED`: `receiptCode` sinh tự động, `amount = grandTotal`, `confirmed_at = now()`. Các `Receipt` `PENDING` của hóa đơn (nếu có) **giữ nguyên**, không chuyển `FAILED` (O-F6-01); webhook của chúng tới sau thì chỉ ghi log vì hóa đơn đã `PAID` (IV12).
2. `Invoice.status = PAID`, `paid_at = now()`.
3. Ghi `InvoiceStatusHistory` `RECORD_PAYMENT` (`previous_status` → `PAID`, `changed_by_account_id` = LM gọi).
4. Hiệu ứng (R15): `DEPOSIT` → `TransportPlan` `→ APPROVED` (`approved_by_employee_id` = LM gọi); `FINAL` → mở cổng lập `CREDIT_NOTE` (R6).
5. `Queue` thông báo + `OutboxMessage` email cho Customer.

Với `CREDIT_NOTE` (UC-70 mô tả công ty chi trả bồi thường), `paymentMethod` thường là `BANK_TRANSFER` và `transactionReference` là mã ủy nhiệm chi; `Receipt` thể hiện khoản chi ra cho Customer.

`POST /api/v1/invoices/{invoiceId}/receipts`

| Field                  | Type   | Bắt buộc | Mô tả                                                                                  |
| ---------------------- | ------ | -------- | -------------------------------------------------------------------------------------- |
| `amount`               | integer | Yes     | Số nguyên VND, phải bằng `grandTotal`                                                  |
| `paymentMethod`        | string | Yes      | `payment_method` của DB: `CASH`, `BANK_TRANSFER`, `OTHER`                              |
| `transactionReference` | string | No       | ≤ 150 ký tự; khuyến nghị với `BANK_TRANSFER`                                           |
| `paidAt`               | string | No       | Thời điểm giao dịch thực tế; mặc định `now()`; không ở tương lai                       |
| `note`                 | string | No       | Ghi chú đối soát                                                                       |

```json
{
  "amount": 151800000,
  "paymentMethod": "BANK_TRANSFER",
  "transactionReference": "FT26314123456",
  "paidAt": "2026-11-10T03:20:00Z",
  "note": "Matched with bank statement 10/11"
}
```

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Payment recorded successfully",
  "value": {
    "receipt": {
      "receiptId": "uuid",
      "receiptCode": "RCP-20261110-0001",
      "amount": 151800000,
      "currency": "VND",
      "paymentMethod": "BANK_TRANSFER",
      "status": "CONFIRMED",
      "transactionReference": "FT26314123456",
      "paidAt": "2026-11-10T03:20:00Z",
      "confirmedAt": "2026-11-10T04:00:00Z",
      "note": "Matched with bank statement 10/11",
      "recordedBy": { "accountId": "uuid", "fullName": "Le Hoang Phuc" }
    },
    "invoice": {
      "invoiceId": "uuid",
      "invoiceNumber": "INV-20261105-0001",
      "type": "FINAL",
      "status": "PAID",
      "paidAt": "2026-11-10T04:00:00Z",
      "availableActions": ["CREATE_ANOTHER"],
      "updatedAt": "2026-11-10T04:00:00Z"
    },
    "effects": {
      "transportPlanStatus": null,
      "creditNoteUnlocked": true
    }
  }
}
```

`effects.transportPlanStatus = "APPROVED"` khi `type = DEPOSIT` và Booking có `TransportPlan` (R15); `effects.creditNoteUnlocked = true` khi `type = FINAL`; ngược lại `null`/`false`.

### IV11. Thanh toán ngay (khởi tạo thanh toán online)

UC-70 Main Flow bước 1–5. Customer nhấn **[Thanh toán ngay]**. Một transaction (R14), sau đó gọi cổng:

1. Kiểm hóa đơn: thuộc Booking của Customer, đã phát hành, `status ∈ {ISSUED, OVERDUE}`, `type ∈ {DEPOSIT, FINAL, SUPPLEMENTARY}`, chưa có `Receipt` `CONFIRMED`.
2. Tạo `Receipt` `PENDING`: `receiptCode` sinh tự động, `amount = grandTotal`, `currency` của hóa đơn, `paymentMethod = BANK_TRANSFER` (chuyển khoản/QR ngân hàng; phương thức khác của cổng thì `OTHER`), `transactionReference = null`. **Nếu hóa đơn đã có `Receipt` `PENDING`** thì bỏ bước tạo này: dùng lại `Receipt` đó, không tạo `Receipt` mới và **không** chuyển `PENDING` cũ sang `FAILED` (O-F6-01). Chỉ dùng lại `Receipt` có `amount` và `currency` khớp `grandTotal` và tiền tệ hiện tại của hóa đơn; không khớp thì tạo `Receipt` mới. Có nhiều `PENDING` thì dùng cái mới nhất.
3. Gọi cổng thanh toán để tạo phiên giao dịch (dùng `receiptCode` làm mã đơn), nhận `paymentUrl`.
4. Trả `paymentUrl` để FE chuyển hướng Customer sang trang thanh toán của cổng. Gọi cổng lỗi → rollback, `502 PAYMENT_GATEWAY_ERROR`.

Không có `InvoiceStatusHistory`, không đổi `Invoice` ở bước này.

`POST /api/v1/invoices/{invoiceId}/online-payments`

Không có body.

**`201 Created`**

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Online payment initiated successfully",
  "value": {
    "receipt": {
      "receiptId": "uuid",
      "receiptCode": "RCP-20261110-0002",
      "amount": 151800000,
      "currency": "VND",
      "paymentMethod": "BANK_TRANSFER",
      "status": "PENDING",
      "transactionReference": null,
      "paidAt": null,
      "confirmedAt": null,
      "note": null,
      "recordedBy": null
    },
    "paymentUrl": "https://gateway.example/pay/RCP-20261110-0002"
  }
}
```

`paymentUrl`: URL do cổng trả về, **không lưu DB**; định dạng và việc cổng có trả thêm mã QR do SePay quyết định (P-04). Sau khi thanh toán xong cổng chuyển Customer về trang Chi tiết Hóa đơn; FE gọi IV6 để xem trạng thái. `PAID` chỉ có sau khi webhook IV12 tới (R17), nên FE có thể thấy `PENDING` trong thời gian ngắn và cần tải lại. Bấm **[Thanh toán ngay]** lần nữa khi hóa đơn đã có `Receipt` `PENDING`: không tạo `Receipt` mới, trả `200 OK` cùng cấu trúc với `Receipt` `PENDING` cũ và `paymentUrl` lấy lại từ cổng theo cùng `receiptCode` (O-F6-01).

### IV12. Webhook cổng thanh toán

UC-70 Main Flow bước 7–8, ALT-03, EXC-05. **Endpoint công khai: không có `Authorization: Bearer`**; xác thực bằng header `X-Secret-Key` khớp secret cấu hình ở SePay (R17). Đây là ngoại lệ duy nhất của Flow 6 so với quy ước 🔒.

`POST /api/v1/payments/webhook`

Header `X-Secret-Key` và body do SePay quy định (IPN; P-04). Chỉ nhận giao dịch `VND`: số tiền hoặc tiền tệ lệch `Receipt`/hóa đơn → `422 AMOUNT_MISMATCH`. Dữ liệu tối thiểu BE cần lấy từ payload: mã đơn (= `receiptCode`), mã giao dịch của cổng (→ `Receipt.transaction_reference`), số tiền, kết quả (thành công / thất bại / hết hạn).

**Xử lý** (idempotent theo `receiptCode`/mã giao dịch):

| Tình huống                                                        | Hành vi                                                                                                                                                                                                                          | Trả cổng                          |
| ----------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------- |
| `X-Secret-Key` sai/thiếu                                          | Không đổi dữ liệu, log cảnh báo bảo mật                                                                                                                                                                                         | `400 INVALID_SIGNATURE`           |
| Không tìm thấy `Receipt` theo mã đơn                              | Không đổi dữ liệu (đề xuất, P-04)                                                                                                                                                                                            | `404 RECEIPT_NOT_FOUND`           |
| Thành công, số tiền khớp `Receipt.amount`, `Receipt` `PENDING`    | Một transaction (R14): `Receipt` → `CONFIRMED`, `confirmed_at = now()`, `paid_at = now()`, lưu `transaction_reference`; `Invoice` → `PAID`, `paid_at = now()`; ghi `InvoiceStatusHistory` `RECORD_PAYMENT` với `changed_by_account_id = null`; hiệu ứng R15 (`DEPOSIT` → plan `APPROVED`, `approved_by_employee_id = null`); `Queue` thông báo + `OutboxMessage` email cho Customer | `200`                             |
| Thành công nhưng `Receipt` đã `CONFIRMED` (cổng gửi trùng)        | Không làm gì (UC-70 AC-002)                                                                                                                                                                                                      | `200`                             |
| Thất bại / hết hạn (UC-70 ALT-03)                                 | `Receipt` → `FAILED`; `Invoice` giữ nguyên `ISSUED`/`OVERDUE` để Customer trả lại                                                                                                                                                | `200`                             |
| Số tiền lệch `Receipt.amount`                                     | Không xác nhận, log (đề xuất, P-04)                                                                                                                                                                                          | `422 AMOUNT_MISMATCH`             |
| Hóa đơn đã `PAID`/`CANCELLED` khi webhook thành công tới          | Không đổi hóa đơn, log để kế toán xử lý (O-F6-01)                                                                                                                                                                               | `200`                             |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Webhook processed successfully",
  "value": null
}
```

---

## 8. Hủy / điều chỉnh hóa đơn (UC-71)

| #   | API           | Method & Endpoint                      | Role |
| --- | ------------- | -------------------------------------- | ---- |
| IV9 | Hủy hóa đơn   | `POST /invoices/{invoiceId}/cancel`    | LM   |

**Điều chỉnh** (UC-71 ALT-01) không có endpoint riêng: LM hủy hóa đơn sai bằng IV9, lập hóa đơn thay thế bằng IV2, rồi phát hành bằng IV7. Với `FINAL`, chỉ sau khi `FINAL` cũ `CANCELLED` mới lập được `FINAL` mới (R4).

**Lỗi riêng:**

| HTTP | errorCode                | Message                                                                                                 | Khi nào                                                                    |
| ---- | ------------------------ | ------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| 404  | `INVOICE_NOT_FOUND`      | Invoice not found                                                                                       |                                                                            |
| 409  | `INVALID_INVOICE_STATUS` | Invoice is already cancelled                                                                            | `status = CANCELLED`                                                       |
| 409  | `PAYMENT_IN_PROGRESS`    | A payment for this invoice is being processed. Please try again after it completes                      | Có `Receipt` `PENDING` (đã chốt, O-F6-01)                                  |
| 422  | `INVOICE_HAS_PAYMENT`    | Cannot cancel an invoice that has a confirmed payment. Please contact accounting for the refund process | Đã có `Receipt` `CONFIRMED` / `status = PAID` (UC-71 EXC-01), kể cả `FINAL` |

Không có `DEPENDENT_CLAIM_EXISTS`: `CREDIT_NOTE` chỉ lập khi `FINAL` đã `PAID`, nên `FINAL` có claim luôn bị chặn bởi `INVOICE_HAS_PAYMENT`.

### IV9. Hủy hóa đơn

UC-71. `cancellationReason` bắt buộc, ≥ 10 ký tự sau trim, không thì `400 VALIDATION_ERROR` (UC-71 EXC-03). Một transaction (R14): `status = CANCELLED`, `cancelled_at = now()`, `cancellation_reason`; ghi `InvoiceStatusHistory` `CANCEL` (`reason = cancellationReason`); nếu hóa đơn đã từng `ISSUED` (`issued_at` có giá trị) thì `Queue` thông báo + `OutboxMessage` email cho Customer. Hủy từ `DRAFT`: không thông báo, Customer không bao giờ thấy hóa đơn này (R1).

`POST /api/v1/invoices/{invoiceId}/cancel`

```json
{ "cancellationReason": "Wrong unit price on the transport fee line" }
```

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Invoice cancelled successfully",
  "value": {
    "invoiceId": "uuid",
    "invoiceNumber": "INV-20261105-0001",
    "status": "CANCELLED",
    "cancelledAt": "2026-11-06T02:00:00Z",
    "cancellationReason": "Wrong unit price on the transport fee line",
    "availableActions": ["CREATE_ANOTHER"],
    "updatedAt": "2026-11-06T02:00:00Z"
  }
}
```

---

## 9. Lịch sử trạng thái hóa đơn (UC-72)

| #    | API                          | Method & Endpoint                            | Role                                     |
| ---- | ---------------------------- | -------------------------------------------- | ---------------------------------------- |
| IV10 | Lịch sử trạng thái hóa đơn   | `GET /invoices/{invoiceId}/status-history`   | LM (mọi hóa đơn), CUS (hóa đơn của mình) |

Được mở từ tab "Lịch sử trạng thái" của màn Chi tiết Hóa đơn (IV6). Sắp xếp `changedAt` **tăng dần**. Bảng append-only (R14).

- **LM:** thấy toàn bộ, gồm mốc `CREATE` (`new_status = DRAFT`).
- **Customer:** BE loại mốc `CREATE`/`new_status = DRAFT` và chỉ trả khi `issued_at IS NOT NULL` (R1). Hóa đơn không thuộc Booking mình → `404 INVOICE_NOT_FOUND`; hóa đơn của mình nhưng chưa từng phát hành → `403 FORBIDDEN`.

| Loại (`type`)    | Sinh bởi            | `previousStatus` → `newStatus`           | `changedBy`                              | `reason`             |
| ---------------- | ------------------- | ---------------------------------------- | ---------------------------------------- | -------------------- |
| `CREATE`         | IV2                 | `null` → `DRAFT`                         | LM                                       | `null`               |
| `ISSUE`          | IV7                 | `DRAFT` → `ISSUED`                       | LM                                       | `null`               |
| `RECORD_PAYMENT` | IV8 / IV12          | `ISSUED`/`OVERDUE` → `PAID`              | LM (IV8) hoặc `System` (IV12, webhook)   | `null`               |
| `MARK_OVERDUE`   | Job (R13)           | `ISSUED` → `OVERDUE`                     | `System`                                 | `null`               |
| `CANCEL`         | IV9                 | `DRAFT`/`ISSUED`/`OVERDUE` → `CANCELLED` | LM                                       | `cancellationReason` |

**`200 OK`** — `value` là mảng, cùng dạng với B11 của flow1:

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Invoice status history retrieved successfully",
  "value": [
    {
      "historyId": "uuid",
      "type": "CREATE",
      "previousStatus": null,
      "newStatus": "DRAFT",
      "reason": null,
      "changedBy": { "accountId": "uuid", "fullName": "Le Hoang Phuc", "role": "LOGISTICS_MANAGER" },
      "changedAt": "2026-11-05T08:00:00Z"
    },
    {
      "historyId": "uuid",
      "type": "ISSUE",
      "previousStatus": "DRAFT",
      "newStatus": "ISSUED",
      "reason": null,
      "changedBy": { "accountId": "uuid", "fullName": "Le Hoang Phuc", "role": "LOGISTICS_MANAGER" },
      "changedAt": "2026-11-05T09:00:00Z"
    },
    {
      "historyId": "uuid",
      "type": "MARK_OVERDUE",
      "previousStatus": "ISSUED",
      "newStatus": "OVERDUE",
      "reason": null,
      "changedBy": { "accountId": null, "fullName": "System", "role": null },
      "changedAt": "2026-11-16T00:05:00Z"
    },
    {
      "historyId": "uuid",
      "type": "RECORD_PAYMENT",
      "previousStatus": "OVERDUE",
      "newStatus": "PAID",
      "reason": null,
      "changedBy": { "accountId": null, "fullName": "System", "role": null },
      "changedAt": "2026-11-17T02:00:00Z"
    }
  ]
}
```

Lỗi riêng: `404 INVOICE_NOT_FOUND`. Hóa đơn tồn tại nhưng không có dòng lịch sử nào (lỗi dữ liệu, UC-72 EXC-03) → `200` với `value: []`; FE hiển thị "Không tìm thấy dữ liệu lịch sử trạng thái".

---

## 10. Khiếu nại (UC-63, UC-64)

Screen §9 (Customer gửi), §10 (LM xử lý; Customer xem tiến độ). Quy tắc R18 → R22. Vòng đời: `PENDING → APPROVED → RESOLVED` hoặc `PENDING → REJECTED` hoặc `PENDING → CANCELLED` (R20). UC-62 (biên bản bàn giao, nguồn của claim) là HO1–HO7 ở `flow4.md`, không lặp lại ở đây.

| #   | API                                           | Method & Endpoint                               | Role                              |
| --- | --------------------------------------------- | ----------------------------------------------- | --------------------------------- |
| CL1 | Kiểm tra điều kiện & hạn gửi khiếu nại        | `GET /bookings/{bookingId}/claim-eligibility`   | CUS (Booking của mình), LM        |
| CL2 | Gửi khiếu nại                                 | `POST /bookings/{bookingId}/claims`             | CUS (Booking của mình)            |
| CL3 | Danh sách khiếu nại                           | `GET /claims`                                   | LM (tất cả), CUS (của mình)       |
| CL4 | Chi tiết khiếu nại                            | `GET /claims/{claimId}`                         | LM (tất cả), CUS (của mình)       |
| CL5 | Chốt kết quả giải quyết (kể cả từ chối)       | `POST /claims/{claimId}/resolution`             | LM                                |
| CL6 | Hủy khiếu nại                                 | `POST /claims/{claimId}/cancel`                 | CUS (của mình), LM                |
| CL7 | Xác nhận đã bồi thường (`APPROVED → RESOLVED`) | `POST /claims/{claimId}/complete`               | LM                                |

**Lối vào:**

| Lối vào                                                                 | Role | API                                                                                      |
| ----------------------------------------------------------------------- | ---- | ---------------------------------------------------------------------------------------- |
| My Bookings → Booking Details → tab "Handover & Claims"                  | CUS  | CL1 (nút **Gửi Khiếu Nại**, đồng hồ đếm ngược), CL3 với `bookingId` (danh sách claim của Booking) |
| Form gửi khiếu nại                                                       | CUS  | CL1 (dữ liệu read-only của form) rồi CL2                                                  |
| Mở một khiếu nại / bấm thông báo kết quả                                 | CUS  | CL4                                                                                      |
| Sidebar "Claims" (Claims Management)                                     | LM   | CL3                                                                                      |
| Bấm thông báo "khiếu nại mới"                                            | LM   | CL4                                                                                      |
| Claim Detail → **Xác Nhận Giải Quyết** / **Từ Chối Khiếu Nại**           | LM   | CL5 (từ chối = `resolutionType: NO_COMPENSATION`, O-F6-07)                                |
| Claim Detail → **Lập Hóa Đơn Bồi Thường (Credit Note)**                  | LM   | IV1 `type=CREDIT_NOTE` rồi IV2 (điền sẵn từ `billing.creditNote`, R22)                    |
| Claim Detail (đã `APPROVED`) → **Đã Bồi Thường Xong**                    | LM   | CL7                                                                                      |
| **Hủy Khiếu Nại**                                                        | CUS, LM | CL6                                                                                   |

**Lỗi dùng chung (CL1–CL7):**

| HTTP | errorCode                | Message                                                                                                                                  | Dùng ở      |
| ---- | ------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- | ----------- |
| 404  | `BOOKING_NOT_FOUND`      | Booking not found                                                                                                                        | CL1, CL2    |
| 404  | `CLAIM_NOT_FOUND`        | Claim not found                                                                                                                          | CL4–CL6     |
| 422  | `HANDOVER_NOT_COMPLETED` | The handover record has not been signed yet. A claim can only be submitted after the handover is completed.                              | CL2         |
| 422  | `CLAIM_WINDOW_EXPIRED`   | The claim period for this handover (24 hours after the e-POD is signed) has expired. Please contact customer care for assistance.        | CL2         |
| 409  | `INVALID_CLAIM_STATUS`   | This action cannot be performed while the claim is in {status} status                                                                    | CL5–CL7    |
| 409  | `CLAIM_ALREADY_RESOLVED` | This claim already has a resolution.                                                                                                    | CL5         |
| 409  | `CLAIM_MODIFIED`         | The claim was just modified. Please reload the page                                                                                      | CL5–CL7    |

`404` cho cả trường hợp Customer gọi Booking/claim của người khác (R18). `403 FORBIDDEN` ở CL5, CL7: `Only Logistics Manager is authorized to resolve claims.`; ở CL3/CL4: `TS`, `RC`, `DRV`, `ESC` (O-F6-14).

### CL1. Kiểm tra điều kiện & hạn gửi khiếu nại

UC-63 bước 2. FE gọi khi mở tab "Handover & Claims" và khi mở form để (a) hiện/ẩn nút **Gửi Khiếu Nại**, (b) lấy dữ liệu read-only của form (screen §9), (c) chạy đồng hồ đếm ngược. **Không ghi DB.** Luôn `200` cho chủ Booking, kể cả chưa/không được gửi; lý do nằm ở `blockedReason` (R19).

`GET /api/v1/bookings/{bookingId}/claim-eligibility`

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Claim eligibility retrieved successfully",
  "value": {
    "serverTime": "2026-10-15T10:00:00Z",
    "booking": { "bookingId": "uuid", "bookingCode": "REQ-20261001-0005" },
    "transport": { "transportId": "uuid", "transportCode": "TR-20261001-0005", "status": "COMPLETED" },
    "handover": {
      "handoverRecordId": "uuid",
      "handoverCode": "HO-20261014-0005",
      "handoverType": "DELIVERY",
      "completedAt": "2026-10-14T16:05:00Z"
    },
    "claimDeadline": "2026-10-15T16:05:00Z",
    "remainingSeconds": 21900,
    "canSubmit": true,
    "blockedReason": null,
    "claimCount": 1
  }
}
```

- `handover`, `claimDeadline`, `remainingSeconds`: `null` khi Booking chưa có biên bản `DELIVERY` `COMPLETED` (khi đó `canSubmit = false`, `blockedReason = "HANDOVER_NOT_COMPLETED"`). Quá hạn: `remainingSeconds = 0`, `canSubmit = false`, `blockedReason = "CLAIM_WINDOW_EXPIRED"`.
- `claimCount`: số claim `≠ CANCELLED` của Booking (cho nhãn "đã gửi N khiếu nại"). Danh sách chi tiết lấy bằng CL3 `bookingId=`.
- FE đếm ngược bằng `remainingSeconds` và `serverTime`, **không** tin đồng hồ máy; hết giờ thì vô hiệu nút và gọi lại CL1.

### CL2. Gửi khiếu nại

UC-63 bước 4–7, ALT-01 (nhiều claim cho cùng biên bản). Một transaction (R14): kiểm R19, sinh `claimCode`, lưu `Claim` (`status = PENDING`, `currency = "VND"`, `submitted_at = now()`, `handover_record_id` = biên bản `DELIVERY` của CL1), ghi `Notification` (LM) và `OutboxMessage` email xác nhận (Customer) — bảng Thông báo nửa sau.

`POST /api/v1/bookings/{bookingId}/claims`

| Field                         | Type    | Bắt buộc | Mô tả                                                                                       |
| ----------------------------- | ------- | -------- | ------------------------------------------------------------------------------------------- |
| `claimType`                   | string  | Yes      | `claim_type`                                                                                |
| `title`                       | string  | Yes      | 10–200 ký tự sau trim                                                                       |
| `description`                 | string  | Yes      | 10–2000 ký tự sau trim                                                                      |
| `requestedCompensationAmount` | integer | No       | Số nguyên VND `> 0`; bỏ trống = khiếu nại không đòi tiền. Phần thập phân → `400`           |
| `evidenceNote`                | string  | No       | ≤ 2000 ký tự. Mô tả/đường dẫn chứng cứ ngoài hệ thống (DB không lưu file, UC-63 Note)       |
| `customerNote`                | string  | No       | ≤ 2000 ký tự. Nguyện vọng hướng xử lý                                                        |

Không có `handoverRecordId`, `currency`, `customerId`: BE tự suy ra (R19, R2). Không upload file bằng chứng.

```json
{
  "claimType": "HORSE_INJURY",
  "title": "Pegasus King has a leg injury and fever on arrival",
  "description": "On arrival the horse has a bleeding cut on the front left leg and a fever of 39.4 C, which were not noted at pickup.",
  "requestedCompensationAmount": 30000000,
  "evidenceNote": "Independent vet report by Dr. Martin, photos at the shared link provided by email.",
  "customerNote": "Please cover the veterinary treatment cost."
}
```

**`201 Created`** — `value` là object [`Claim`](#35-claim-cl2-cl4-cl5-cl6) bản Customer:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Claim submitted successfully",
  "value": {
    "claimId": "uuid",
    "claimCode": "CLM-20261015-0005",
    "status": "PENDING",
    "claimType": "HORSE_INJURY",
    "title": "Pegasus King has a leg injury and fever on arrival",
    "description": "On arrival the horse has a bleeding cut on the front left leg and a fever of 39.4 C, which were not noted at pickup.",
    "requestedCompensationAmount": 30000000,
    "currency": "VND",
    "evidenceNote": "Independent vet report by Dr. Martin, photos at the shared link provided by email.",
    "customerNote": "Please cover the veterinary treatment cost.",
    "submittedAt": "2026-10-15T06:20:00Z",
    "reviewedAt": null,
    "resolvedAt": null,
    "cancelledAt": null,
    "cancellationReason": null,
    "customer": { "customerId": "uuid", "customerCode": "CUS-0001", "name": "Example Racing Club", "phone": "+33 1 23 45 67 89", "email": "contact@exampleracing.com" },
    "booking": { "bookingId": "uuid", "bookingCode": "REQ-20261001-0005" },
    "transport": { "transportId": "uuid", "transportCode": "TR-20261001-0005", "status": "COMPLETED" },
    "handover": {
      "handoverRecordId": "uuid",
      "handoverCode": "HO-20261014-0005",
      "handoverType": "DELIVERY",
      "status": "COMPLETED",
      "completedAt": "2026-10-14T16:05:00Z",
      "claimDeadline": "2026-10-15T16:05:00Z"
    },
    "resolution": null,
    "availableActions": ["CANCEL"],
    "createdAt": "2026-10-15T06:20:00Z",
    "updatedAt": "2026-10-15T06:20:00Z"
  }
}
```

Lỗi riêng thêm (ngoài bảng dùng chung): `400 VALIDATION_ERROR` — `claimType` ngoài enum, `title`/`description` quá ngắn/dài ("Title must be between 10 and 200 characters"), `requestedCompensationAmount` ≤ 0 hoặc có phần thập phân ("Amount must be a whole number of VND"). Thứ tự kiểm: `400` → `404 BOOKING_NOT_FOUND` → `422 HANDOVER_NOT_COMPLETED` → `422 CLAIM_WINDOW_EXPIRED`.

### CL3. Danh sách khiếu nại

Screen §10A. LM thấy mọi claim; Customer: BE tự thêm điều kiện `Claim.customer_id` = Customer của người gọi (R18). Cùng API cho tab "Handover & Claims" của Customer (truyền `bookingId`).

`GET /api/v1/claims?pageIndex=1&pageSize=20&status=PENDING&claimType=HORSE_INJURY&search=CLM-2026&sortBy=submittedAt:desc`

| Query                         | Type          | Bắt buộc | Mô tả                                                                                   |
| ----------------------------- | ------------- | -------- | --------------------------------------------------------------------------------------- |
| `search`                      | string        | No       | `claimCode`, `bookingCode`, `customerName` (chứa chuỗi, không phân biệt hoa thường, ≤ 200 ký tự) |
| `claimType`                   | string        | No       | CSV `claim_type`                                                                        |
| `status`                      | string        | No       | CSV `claim_status`                                                                      |
| `bookingId`                   | uuid          | No       | Lọc theo Booking                                                                        |
| `submittedFrom` / `submittedTo` | string (date) | No     | Khoảng `submitted_at` (UTC, gồm cả ngày `submittedTo`)                                  |
| `pageIndex`, `pageSize`       | number        | No       | Mặc định `1`, `20`                                                                      |
| `sortBy`                      | string        | No       | `submittedAt`, `status`, `requestedCompensationAmount`. Mặc định `submittedAt:desc`     |

**`200 OK`** — `items` là [`ClaimListItem`](#36-claimlistitem-cl3):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Claims retrieved successfully",
  "value": {
    "items": [
      {
        "claimId": "uuid",
        "claimCode": "CLM-20261015-0005",
        "bookingId": "uuid",
        "bookingCode": "REQ-20261001-0005",
        "customerName": "Example Racing Club",
        "claimType": "HORSE_INJURY",
        "status": "PENDING",
        "title": "Pegasus King has a leg injury and fever on arrival",
        "requestedCompensationAmount": 30000000,
        "approvedCompensationAmount": null,
        "currency": "VND",
        "submittedAt": "2026-10-15T06:20:00Z",
        "reviewedAt": null,
        "resolvedAt": null,
        "updatedAt": "2026-10-15T06:20:00Z"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### CL4. Chi tiết khiếu nại

Screen §10B, UC-64 bước 1–3. `value` là [`Claim`](#35-claim-cl2-cl4-cl5-cl6). Khác biệt theo role (R18):

- **LM:** đủ các khối đối chiếu (`handover` đầy đủ, `pickupHandover`, `healthLogSummary`, `incidents`, `billing`). **Lần đầu** LM mở một claim `PENDING` có `reviewedAt = null` thì BE ghi `reviewed_at = now()` và trả luôn giá trị mới (O-F6-09; mở lại không đổi).
- **Customer:** chỉ các field cơ bản như ví dụ CL2; `resolution` không có `correctiveAction`, `internalNote`; không có `pickupHandover`, `healthLogSummary`, `incidents`, `billing`.

Chi tiết các thành phần đối chiếu: nhật ký sức khỏe xem tiếp ở Flow 4 (HH1–HH3), sự cố ở Flow 5 (IN8), biên bản ở Flow 4 (HO2), hóa đơn ở IV6; CL4 chỉ trả phần tóm tắt để LM đối soát trên một màn.

`GET /api/v1/claims/{claimId}`

**`200 OK`** (LM, claim `PENDING`, Booking chưa có hóa đơn `FINAL`):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Claim retrieved successfully",
  "value": {
    "claimId": "uuid",
    "claimCode": "CLM-20261015-0005",
    "status": "PENDING",
    "claimType": "HORSE_INJURY",
    "title": "Pegasus King has a leg injury and fever on arrival",
    "description": "On arrival the horse has a bleeding cut on the front left leg and a fever of 39.4 C, which were not noted at pickup.",
    "requestedCompensationAmount": 30000000,
    "currency": "VND",
    "evidenceNote": "Independent vet report by Dr. Martin, photos at the shared link provided by email.",
    "customerNote": "Please cover the veterinary treatment cost.",
    "submittedAt": "2026-10-15T06:20:00Z",
    "reviewedAt": "2026-10-15T07:00:00Z",
    "resolvedAt": null,
    "cancelledAt": null,
    "cancellationReason": null,
    "customer": { "customerId": "uuid", "customerCode": "CUS-0001", "name": "Example Racing Club", "phone": "+33 1 23 45 67 89", "email": "contact@exampleracing.com" },
    "booking": { "bookingId": "uuid", "bookingCode": "REQ-20261001-0005" },
    "transport": { "transportId": "uuid", "transportCode": "TR-20261001-0005", "status": "COMPLETED" },
    "handover": {
      "handoverRecordId": "uuid",
      "handoverCode": "HO-20261014-0005",
      "handoverType": "DELIVERY",
      "status": "COMPLETED",
      "completedAt": "2026-10-14T16:05:00Z",
      "claimDeadline": "2026-10-15T16:05:00Z",
      "fromPartyName": "Pegasus Transport",
      "toPartyName": "Example Racing Club",
      "horseConditionNote": "All horses unloaded calmly. Pegasus King has a small scratch on the front left leg.",
      "discrepancyNote": "Scratch noted at delivery.",
      "senderSignatureUrl": "https://storage.example.com/handover/sender-abc.png",
      "receiverSignatureUrl": "https://storage.example.com/handover/receiver-abc.png"
    },
    "pickupHandover": {
      "handoverRecordId": "uuid",
      "handoverCode": "HO-20261013-0001",
      "completedAt": "2026-10-13T06:30:00Z",
      "horseConditionNote": "All horses in good condition, no visible injuries.",
      "discrepancyNote": null,
      "senderSignatureUrl": "https://storage.example.com/handover/sender-pickup.png",
      "receiverSignatureUrl": "https://storage.example.com/handover/receiver-pickup.png"
    },
    "healthLogSummary": { "totalCount": 12, "abnormalCount": 2, "lastCheckedAt": "2026-10-14T15:30:00Z" },
    "incidents": [
      { "incidentReportId": "uuid", "incidentCode": "INC-20261014-0003", "category": "HORSE_HEALTH", "severity": "MEDIUM", "status": "RESOLVED", "occurredAt": "2026-10-14T11:20:00Z" }
    ],
    "resolution": null,
    "billing": {
      "finalInvoice": null,
      "warning": "NO_FINAL_INVOICE",
      "creditNote": {
        "eligible": false,
        "blockedReason": "CLAIM_NOT_APPROVED",
        "approvedAmount": null,
        "suggestedItem": null
      },
      "bookingCreditNotes": []
    },
    "availableActions": ["RESOLVE", "CANCEL"],
    "createdAt": "2026-10-15T06:20:00Z",
    "updatedAt": "2026-10-15T07:00:00Z"
  }
}
```

- `billing.warning`: `NO_FINAL_INVOICE` hoặc `FINAL_NOT_PAID` khi chưa có/chưa thanh toán `FINAL`. FE hiện nhãn cảnh báo của screen §10B ("Hóa đơn FINAL chưa thanh toán (PAID). Chưa đủ điều kiện ban hành bồi thường qua hóa đơn ghi có CREDIT_NOTE (BR-057)"); `finalInvoice = null` khi chưa có.
- Khi claim `APPROVED` và `FINAL` đã `PAID`, `billing.creditNote` thành (xem CL5): `eligible: true`, `suggestedItem: { "itemType": "OTHER", "description": "Compensation for claim CLM-20261015-0005", "quantity": 1, "price": 18000000 }`. `CREDIT_NOTE` không tính thuế (O-F6-10) nên `grandTotal` đúng bằng số được duyệt.
- `abnormalCount`: số `HorseHealthLog` có `health_status ≠ NORMAL`.

### CL5. Chốt kết quả giải quyết

UC-64 bước 5–9, ALT-01. Một transaction (R14, R21): kiểm quyền/trạng thái, tạo `ClaimResolution`, cập nhật `Claim`, ghi `Notification` + `OutboxMessage` cho Customer. **Từ chối khiếu nại cũng đi qua API này** với `resolutionType = NO_COMPENSATION` (O-F6-07).

`POST /api/v1/claims/{claimId}/resolution`

| Field                        | Type    | Bắt buộc | Mô tả                                                                                                   |
| ---------------------------- | ------- | -------- | ------------------------------------------------------------------------------------------------------- |
| `lastUpdatedAt`              | string  | Yes      | `updatedAt` của claim FE đang giữ                                                                       |
| `resolutionType`             | string  | Yes      | `claim_resolution_type`                                                                                 |
| `approvedCompensationAmount` | integer | Theo loại | Số nguyên VND. Bắt buộc `> 0` với `COMPENSATION`, `PARTIAL_COMPENSATION`, `REFUND`; không gửi hoặc `0` với `NO_COMPENSATION`, `SERVICE_RECOVERY`; tùy chọn `≥ 0` với `OTHER` (R21) |
| `resolutionSummary`          | string  | Yes      | 10–2000 ký tự sau trim. Với từ chối: căn cứ từ chối (dẫn số liệu e-POD)                                   |
| `correctiveAction`           | string  | No       | ≤ 2000 ký tự. Chỉ LM xem                                                                                |
| `internalNote`               | string  | No       | ≤ 2000 ký tự. Chỉ LM xem                                                                                |

```json
{
  "lastUpdatedAt": "2026-10-15T07:00:00Z",
  "resolutionType": "PARTIAL_COMPENSATION",
  "approvedCompensationAmount": 18000000,
  "resolutionSummary": "Both parties agreed that the company covers 18,000,000 VND of veterinary treatment through a credit note.",
  "correctiveAction": "Review padding of the horse box with the escort team before the next transport.",
  "internalNote": "Customer accepted by phone on 2026-11-11."
}
```

**`201 Created`** — `value` là [`Claim`](#35-claim-cl2-cl4-cl5-cl6) bản LM, `status = APPROVED` (hoặc `REJECTED` khi `NO_COMPENSATION`). `APPROVED` nghĩa là LM đồng ý bồi thường nhưng **chưa** bồi thường (O-F6-06): `resolvedAt` vẫn `null` (có giá trị với `REJECTED`), `resolution` đã có, `availableActions` gồm `COMPLETE` và `CREATE_CREDIT_NOTE` (khi đủ điều kiện, R22); với `REJECTED` là `[]`:

```json
{
  "isSuccess": true,
  "code": 201,
  "message": "Claim approved successfully",
  "value": {
    "claimId": "uuid",
    "claimCode": "CLM-20261015-0005",
    "status": "APPROVED",
    "resolvedAt": null,
    "resolution": {
      "claimResolutionId": "uuid",
      "resolutionType": "PARTIAL_COMPENSATION",
      "approvedCompensationAmount": 18000000,
      "currency": "VND",
      "resolutionSummary": "Both parties agreed that the company covers 18,000,000 VND of veterinary treatment through a credit note.",
      "correctiveAction": "Review padding of the horse box with the escort team before the next transport.",
      "internalNote": "Customer accepted by phone on 2026-11-11.",
      "resolvedAt": "2026-11-12T03:00:00Z"
    },
    "billing": {
      "finalInvoice": { "invoiceId": "uuid", "invoiceNumber": "INV-20261105-0001", "status": "PAID", "totalAmount": 151800000, "currency": "VND", "paidAt": "2026-11-10T03:20:00Z" },
      "warning": null,
      "creditNote": {
        "eligible": true,
        "blockedReason": null,
        "approvedAmount": 18000000,
        "suggestedItem": { "itemType": "OTHER", "description": "Compensation for claim CLM-20261015-0005", "quantity": 1, "price": 18000000 }
      },
      "bookingCreditNotes": []
    },
    "availableActions": ["COMPLETE", "CREATE_CREDIT_NOTE"],
    "updatedAt": "2026-11-12T03:00:00Z",
    "…": "các field còn lại như CL4"
  }
}
```

Lỗi riêng: `400 VALIDATION_ERROR` (`approvedCompensationAmount` sai theo loại, `resolutionSummary` quá ngắn, số có phần thập phân), `409 CLAIM_MODIFIED`, `409 CLAIM_ALREADY_RESOLVED` (đã có `ClaimResolution`), `409 INVALID_CLAIM_STATUS` (claim không còn `PENDING`).

### CL6. Hủy khiếu nại

UC-63 ALT-02. Customer hủy claim **của mình**, LM hủy claim bất kỳ (khách rút đơn qua kênh ngoài hệ thống, O-F6-08). Chỉ khi `PENDING` (R20).

`POST /api/v1/claims/{claimId}/cancel`

| Field                | Type   | Bắt buộc | Mô tả                      |
| -------------------- | ------ | -------- | -------------------------- |
| `lastUpdatedAt`      | string | Yes      | `updatedAt` của claim      |
| `cancellationReason` | string | Yes      | 10–2000 ký tự sau trim     |

```json
{ "lastUpdatedAt": "2026-10-15T06:20:00Z", "cancellationReason": "The horse has recovered; we agreed with the driver directly." }
```

**`200 OK`** — `value` là [`Claim`](#35-claim-cl2-cl4-cl5-cl6) (theo role người gọi) với `status = CANCELLED`, `cancelledAt`, `cancellationReason`, `availableActions = []`. Lỗi riêng: `400 VALIDATION_ERROR` (lý do < 10 ký tự), `409 CLAIM_MODIFIED`, `409 INVALID_CLAIM_STATUS`.

### CL7. Xác nhận đã bồi thường

O-F6-06. Sau khi LM đã đồng ý bồi thường (CL5 → `APPROVED`) và việc bồi thường đã thực hiện xong (ví dụ hóa đơn `CREDIT_NOTE` đã được ghi nhận chi trả bằng IV8, hoặc đã xử lý dịch vụ/hoàn tiền ngoài hệ thống), LM bấm xác nhận để đóng khiếu nại. Một transaction (R14, R21): `Claim.status = RESOLVED`, `resolved_at = now()`; không đổi `ClaimResolution`; ghi `Notification` + `OutboxMessage` cho Customer. BE không tự chuyển `RESOLVED` khi `CREDIT_NOTE` được chi trả vì DB không liên kết hóa đơn với claim (O-F6-03).

`POST /api/v1/claims/{claimId}/complete`

| Field           | Type   | Bắt buộc | Mô tả                 |
| --------------- | ------ | -------- | --------------------- |
| `lastUpdatedAt` | string | Yes      | `updatedAt` của claim |

```json
{ "lastUpdatedAt": "2026-11-12T03:00:00Z" }
```

**`200 OK`** — `value` là [`Claim`](#35-claim-cl2-cl4-cl5-cl6) bản LM với `status = RESOLVED`, `resolvedAt = now()`, `availableActions = []`. Lỗi riêng: `409 CLAIM_MODIFIED`, `409 INVALID_CLAIM_STATUS` (claim không ở `APPROVED`).

---

## 11. Hoàn tất chuyến: hiệu ứng bổ sung (UC-65)

UC-65 là hệ thống tự chạy khi biên bản `DELIVERY` được ký, **không có endpoint riêng**. Sự kiện này chính là HO5 `DELIVERY` (`flow4.md` HO5, Mục 8.5), nơi BE đã làm gần hết việc của UC-65. Mục này chỉ ghi **phần còn thiếu**, để BE không làm hai lần và FE biết dữ liệu nào mới. Quy tắc R27.

| Việc UC-65 yêu cầu                                                                  | `flow4.md` đã có?                                                             | Việc bổ sung của Flow 6                                                                                                                                                             |
| ----------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `Transport`, `RoutePlan`, `TransportPlan` → `COMPLETED`, `actual_arrival_at`         | Có (Mục 8.5)                                                                  | Không                                                                                                                                                                                |
| Giải phóng xe `IN_USE → AVAILABLE`                                                  | Có                                                                            | Thêm nhánh `MAINTENANCE` (O-F6-19, UC-65 ALT-02)                                                                                                                                      |
| Thông báo + email Customer, mở khiếu nại 24 giờ                                     | Có (Customer `HANDOVER` `HIGH`; email qua `OutboxMessage`; `claimWindowEndsAt`) | Email thêm **link tải e-POD** (EP1) và đoạn nhắc quyền khiếu nại 24 giờ; nếu `discrepancyNote` có nội dung thì nhấn mạnh đoạn nhắc này (ALT-01)                                       |
| Thông báo LM, RC                                                                    | Có (`HANDOVER` `NORMAL`, `/admin/ongoing-transports/{transportId}`)           | Sửa nội dung: LM nhắc rà soát Financial Summary rồi lập `FINAL` (đổi `ActionUrl`); ALT-01 kèm cờ cảnh báo; RC kèm xe đã giải phóng / vào bảo trì                                     |
| Thông báo **TS** được phân công                                                      | Không                                                                         | **Thêm** (nhắc rà soát hồ sơ pháp lý chuyến; việc "đóng CDos" chưa có API, O-F6-20)                                                                                                    |
| Tạo `FinancialReport` (UC-66 trigger tự động)                                       | Không                                                                         | **Thêm**, sau commit (R27)                                                                                                                                                           |
| Tải e-POD PDF                                                                       | Không                                                                         | **Thêm EP1**                                                                                                                                                                         |
| Gửi lại email lỗi ≤ 3 lần (EXC-01)                                                   | `OutboxMessage` đã có retry                                                   | Không                                                                                                                                                                                |

**Bổ sung vào `effects` của HO5 `DELIVERY`** (`flow4.md` HO5, cộng thêm, không đổi field cũ):

| Field                   | Type    | Mô tả                                                                                                                                                          |
| ----------------------- | ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `effects.hasDiscrepancy` | boolean | `true` nếu `discrepancyNote` của biên bản có nội dung sau trim. Dùng cho cờ ALT-01. (`horseConditionNote` luôn có nội dung vì bắt buộc ở HO5, nên không dùng làm cờ) |
| `effects.releasedVehicles[]` | array | `{ vehicleId, vehicleCode, licensePlate, newStatus }` với `newStatus` = `AVAILABLE` hoặc `MAINTENANCE`. Rỗng nếu không có xe nội bộ                              |

**Xe sau chuyến (O-F6-19):** mỗi xe `IN_USE` không còn chặng chưa xong được chuyển sang `MAINTENANCE` nếu có `VehicleIncidentDetail.repair_required = true` thuộc `IncidentReport` `≠ CANCELLED` của chính Transport này; ngược lại `AVAILABLE` (như `flow4.md`). Xe đang `OUT_OF_SERVICE`, `INACTIVE`, `SUSPENDED` giữ nguyên. Không đổi gì ở `RoutePlanRouteVehicle`.

**Thông báo sau chuyến (`Notification.transport_id` = Transport):** các dòng Customer (`HANDOVER`, `HIGH`) giữ nguyên như `flow4.md`. Các dòng thay đổi hoặc thêm:

| Người nhận                      | `Type`      | `Priority` | Title gợi ý                                             | `ActionUrl` (FE chốt)                                       | Ghi chú                                                                                                                                |
| ------------------------------- | ----------- | ---------- | ------------------------------------------------------- | ----------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| LM (mọi LM `is_active`)         | `HANDOVER`  | `NORMAL`   | `Chuyến TR-… đã hoàn tất: rà soát thu chi và lập hóa đơn FINAL` | `/admin/transports/{transportId}/financial-summary`        | Thay dòng "Transport completed" cũ của LM. Nút nhanh **Mở Báo Cáo Thu Chi** (FS1), **Lập Hóa Đơn Final** (IV2). `effects.hasDiscrepancy = true` thì thêm câu cảnh báo ALT-01: "Biên bản bàn giao có ghi chú hiện trường, lưu ý rà soát trước khi lập hóa đơn quyết toán FINAL." |
| RC được phân công Transport Plan | `HANDOVER`  | `NORMAL`   | `Chuyến TR-… đã hoàn tất`                                | `/admin/ongoing-transports/{transportId}` (như cũ)          | Nội dung thêm danh sách `effects.releasedVehicles` (xe nào về `AVAILABLE`, xe nào vào `MAINTENANCE` để nhắc lịch bảo dưỡng)             |
| **TS** được phân công Transport Plan (`EmployeeTransportPlan`) | `TRANSPORT` | `NORMAL`   | `Chuyến TR-… đã hoàn tất: rà soát hồ sơ pháp lý`         | `/admin/transports/{transportId}`                          | **Mới.** Người nhận số 4 của UC-65; screen §11 mục 4. Không kèm hành động đóng hồ sơ (O-F6-20)                                          |

Email vẫn chỉ gửi **Customer** (`EMAIL_SYSTEM.md` mục 7.5); LM chỉ nhận thông báo web (O-F6-20).

| #   | API                | Method & Endpoint                                   | Role                                                               |
| --- | ------------------ | --------------------------------------------------- | ------------------------------------------------------------------ |
| EP1 | Tải biên bản e-POD | `GET /handover-records/{handoverRecordId}/epod`     | Cùng role và phạm vi với HO2 (`flow4.md`): LM, RC, TS, DRV/ESC được phân công, CUS (`PICKUP`, `DELIVERY` của Booking mình) |

### EP1. Tải biên bản e-POD (PDF)

Screen §11 nút **[Tải Biên Bản e-POD]**; UC-65 bước 6; UC-77 ALT-02 (Customer tải e-POD). Quy ước giống `flow3.md` RP6. Chỉ biên bản `COMPLETED` (đã đủ hai chữ ký). Nội dung PDF: mã biên bản/chuyến/đơn, hai bên giao nhận, địa điểm, thời điểm ký (`completed_at`, đóng dấu thời gian), danh sách ngựa của Booking, `horseConditionNote`, `documentHandoverNote`, `equipmentHandoverNote`, `discrepancyNote`, hai ảnh chữ ký. **Customer** nhận PDF với đúng các field mà HO2 cho Customer thấy (`flow4.md` O-F4-04, R15); Customer mở biên bản không phải `PICKUP`/`DELIVERY` hoặc của Booking khác → `404 HANDOVER_RECORD_NOT_FOUND`.

`GET /api/v1/handover-records/{handoverRecordId}/epod?format=pdf`

| Query    | Type   | Bắt buộc | Mô tả                     |
| -------- | ------ | -------- | ------------------------- |
| `format` | string | No       | Hiện chỉ `pdf` (mặc định) |

**`200 OK`** — **không** dùng envelope JSON:

```http
Content-Type: application/pdf
Content-Disposition: attachment; filename="HO-20261014-0005-epod.pdf"
```

Lỗi (JSON envelope lỗi): `404 HANDOVER_RECORD_NOT_FOUND`, `409 INVALID_HANDOVER_STATUS` (biên bản chưa `COMPLETED`: "This action cannot be performed while the handover record is in {status} status"), `400 VALIDATION_ERROR` (`format` khác `pdf`), `403 FORBIDDEN` (role hoặc phạm vi không được xem biên bản, như HO2).

---

## 12. Tổng hợp thu chi của chuyến (UC-66)

Screen §12. Chỉ `LM` (O-F6-14). Quy tắc R23, R24. `FinancialReport` 1-1 với Transport, **không có trạng thái nháp** (UC-66 AC-002); BE tạo tự động sau khi HO5 `DELIVERY` commit (R27) và FS1 tự tạo bù nếu chưa có.

| #   | API                              | Method & Endpoint                                              | Role |
| --- | -------------------------------- | -------------------------------------------------------------- | ---- |
| FS1 | Xem báo cáo thu chi của chuyến   | `GET /transports/{transportId}/financial-report`               | LM   |
| FS2 | Cập nhật số liệu (Refresh)       | `POST /transports/{transportId}/financial-report/refresh`      | LM   |
| FS3 | Lưu ghi chú đánh giá             | `PATCH /transports/{transportId}/financial-report`             | LM   |

**Lối vào:** Transport Plan Details / Transport Details → tab "Financial Summary"; bấm thông báo hoàn tất chuyến (mục 11). Lấy `transportId` từ Flow 3 TP2/TP3, Flow 4 OT1/OT3 hoặc `transport.transportId` của IV6. **Nút "Sử dụng đề xuất để lập hóa đơn FINAL" không có API riêng:** FE gọi IV1 `type=FINAL` (lấy dòng khấu trừ cọc, R5), điền sẵn form IV2 từ `suggestedItems[]` của FS1, LM kiểm tra và sửa đơn giá, số lượng nếu cần rồi gửi IV2 (O-F6-12).

**Lỗi dùng chung (FS1–FS3):**

| HTTP | errorCode                    | Message                                                                                                                       | Dùng ở      |
| ---- | ---------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ----------- |
| 404  | `TRANSPORT_NOT_FOUND`        | Transport not found                                                                                                           | FS1–FS3     |
| 404  | `FINANCIAL_REPORT_NOT_FOUND` | Financial report not found. Open the financial summary first.                                                                 | FS3         |
| 409  | `TRANSPORT_NOT_COMPLETED`    | The transport has not been completed, so costs may be incomplete. Do you want to view a provisional summary?                  | FS1, FS2    |
| 409  | `INVALID_TRANSPORT_STATUS`   | A cancelled transport has no financial summary                                                                                | FS1, FS2    |
| 409  | `FINANCIAL_REPORT_MODIFIED`  | The financial report was just modified. Please reload the page                                                                | FS3         |

### FS1. Xem báo cáo thu chi của chuyến

UC-66 bước 6, EXC-01, EXC-02. `value` là [`FinancialReport`](#37-financialreport-fs1-fs2-fs3).

`GET /api/v1/transports/{transportId}/financial-report`

| Query              | Type    | Bắt buộc | Mô tả                                                                                                                                                                     |
| ------------------ | ------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `allowProvisional` | boolean | No       | Mặc định `false`. Transport chưa `COMPLETED` mà không có `allowProvisional=true` → `409 TRANSPORT_NOT_COMPLETED` (FE hiện hộp thoại EXC-01 rồi gọi lại với `true`)          |

- Transport `COMPLETED`: trả số **đã lưu** ở `FinancialReport` (snapshot lúc `generatedAt`); nếu chưa có bản ghi thì BE tạo ngay (một lần). `isStale = true` khi có `Invoice`/`Receipt`/`EmergencyCostRequest` của chuyến cập nhật sau `generatedAt` → FE nhắc bấm **Cập nhật** (FS2). `reconciliation` và `suggestedItems` luôn tính lại theo thời điểm gọi.
- Transport chưa `COMPLETED` (`CREATED`, `PLANNING`, `READY`, `IN_TRANSIT`) với `allowProvisional=true`: trả số **tạm tính** tính tại chỗ, **không ghi DB** (`isProvisional = true`, `financialReportId`, `reportCode`, `generatedAt`, `createdAt`, `updatedAt` đều `null`, `warnings` có `TRANSPORT_NOT_COMPLETED`).

**`200 OK`** (chuyến đã hoàn tất, chưa lập `FINAL`):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Financial report retrieved successfully",
  "value": {
    "serverTime": "2026-10-15T01:00:00Z",
    "financialReportId": "uuid",
    "reportCode": "FR-20261014-0001",
    "isProvisional": false,
    "isStale": false,
    "warnings": [],
    "transport": { "transportId": "uuid", "transportCode": "TR-20261001-0005", "status": "COMPLETED" },
    "booking": { "bookingId": "uuid", "bookingCode": "REQ-20261001-0005" },
    "dossierTemplateId": "uuid",
    "currency": "VND",
    "totalInvoicedAmount": 0,
    "totalPaidAmount": 0,
    "totalEmergencyCost": 3500000,
    "outstandingAmount": 0,
    "summaryNote": null,
    "generatedAt": "2026-10-14T16:05:10Z",
    "reconciliation": { "hasMismatch": false, "items": [] },
    "suggestedItems": [
      {
        "itemType": "TRANSPORT_FEE",
        "description": "Base vehicle fee Tier M (4-6 horses)",
        "quantity": 1,
        "suggestedPrice": 2400,
        "referenceAmount": null,
        "basis": {
          "vehicleTier": "TIER_M",
          "horseCount": 4
        },
        "sourceRefs": [],
        "warning": null
      },
      {
        "itemType": "TRANSPORT_FEE",
        "description": "Cabin and load surcharge",
        "quantity": 4,
        "suggestedPrice": 120,
        "referenceAmount": null,
        "basis": {
          "horseCount": 4
        },
        "sourceRefs": [],
        "warning": null
      },
      {
        "itemType": "HORSE_SERVICE_FEE",
        "description": "Nutrition and electrolyte water (3 days)",
        "quantity": 12,
        "suggestedPrice": 35,
        "referenceAmount": null,
        "basis": {
          "horseCount": 4,
          "transportDays": 3
        },
        "sourceRefs": [],
        "warning": null
      },
      {
        "itemType": "HORSE_SERVICE_FEE",
        "description": "Medical care and sterile bedding",
        "quantity": 4,
        "suggestedPrice": 110,
        "referenceAmount": null,
        "basis": {
          "horseCount": 4
        },
        "sourceRefs": [],
        "warning": null
      },
      {
        "itemType": "HANDLING_FEE",
        "description": "Safe lift handling and e-POD handover",
        "quantity": 4,
        "suggestedPrice": 50,
        "referenceAmount": null,
        "basis": {
          "horseCount": 4
        },
        "sourceRefs": [],
        "warning": null
      },
      {
        "itemType": "HANDLING_FEE",
        "description": "Vehicle biosecurity disinfection",
        "quantity": 1,
        "suggestedPrice": 150,
        "referenceAmount": null,
        "basis": {},
        "sourceRefs": [],
        "warning": null
      },
      {
        "itemType": "COMPLIANCE_FEE",
        "description": "TRACES-NT declaration and customs dossier",
        "quantity": 1,
        "suggestedPrice": 250,
        "referenceAmount": null,
        "basis": {
          "dossierTemplateId": "uuid"
        },
        "sourceRefs": [
          {
            "type": "ComplianceDossier",
            "id": "uuid"
          }
        ],
        "warning": null
      },
      {
        "itemType": "COMPLIANCE_FEE",
        "description": "Clinical examination and microchip check at BCP",
        "quantity": 4,
        "suggestedPrice": 90,
        "referenceAmount": null,
        "basis": {
          "horseCount": 4
        },
        "sourceRefs": [
          {
            "type": "ComplianceDossier",
            "id": "uuid"
          }
        ],
        "warning": null
      },
      {
        "itemType": "OTHER",
        "description": "Equine transport liability insurance",
        "quantity": 4,
        "suggestedPrice": 80,
        "referenceAmount": null,
        "basis": {
          "horseCount": 4
        },
        "sourceRefs": [],
        "warning": null
      },
      {
        "itemType": "EMERGENCY_COST",
        "description": "Emergency cost (approved)",
        "quantity": 1,
        "suggestedPrice": null,
        "referenceAmount": 3500000,
        "basis": {
          "requestCount": 1,
          "incidentCodes": [
            "INC-20261014-0003"
          ]
        },
        "sourceRefs": [
          {
            "type": "EmergencyCostRequest",
            "id": "uuid"
          }
        ],
        "warning": null
      }
    ],
    "createdAt": "2026-10-14T16:05:10Z",
    "updatedAt": "2026-10-14T16:05:10Z"
  }
}
```

- `suggestedPrice` lấy từ bảng giá `business/quotation.md` (R24); LM sửa được. `suggestedPrice = null` chỉ có ở dòng `EMERGENCY_COST` (R16, O-F6-13): `referenceAmount` chỉ để tham khảo, LM tự nhập `price` nếu quyết định tính cho khách. FE chặn gửi IV2 tới khi mọi dòng giữ lại có `price > 0`; LM có thể bỏ dòng không muốn tính.
- `reconciliation.items[]` (UC-66 EXC-02, R23): `{ "invoiceId": "uuid", "invoiceNumber": "INV-20261002-0003", "issue": "RECEIPT_AMOUNT_MISMATCH", "expectedAmount": 30000000, "actualAmount": 29000000 }`; `hasMismatch = true` khi mảng khác rỗng. FE hiện cờ vàng và danh sách giao dịch cần xem lại; không chặn thao tác.
- Chuyến chưa hoàn tất, `allowProvisional=true`: `isProvisional: true`, `warnings: ["TRANSPORT_NOT_COMPLETED"]`, `suggestedItems` tính trên dữ liệu hiện có.

### FS2. Cập nhật số liệu (Refresh)

UC-66 ALT-02, screen §12 nút **[Cập Nhật Dữ Liệu Thu Chi]**. Quét lại `Invoice`, `Receipt`, `EmergencyCostRequest` theo R23 và ghi đè bốn số tiền, `dossierTemplateId`, `generatedAt = now()`, `updatedAt`. **Không** đổi `summaryNote`, `reportCode`. Tạo bản ghi nếu chưa có. Chỉ Transport `COMPLETED` (chuyến chưa xong chỉ xem tạm tính bằng FS1).

`POST /api/v1/transports/{transportId}/financial-report/refresh` — không có body.

**`200 OK`** — `value` là [`FinancialReport`](#37-financialreport-fs1-fs2-fs3) đầy đủ như FS1 (`isStale = false`). Lỗi riêng: `409 TRANSPORT_NOT_COMPLETED`, `409 INVALID_TRANSPORT_STATUS`.

### FS3. Lưu ghi chú đánh giá

UC-66 bước 7, screen §12 nút **[Lưu Ghi Chú Đánh Giá]**. Chỉ đổi `summary_note` và `updated_at`; không đụng số tiền.

`PATCH /api/v1/transports/{transportId}/financial-report`

| Field           | Type           | Bắt buộc | Mô tả                                                 |
| --------------- | -------------- | -------- | ----------------------------------------------------- |
| `lastUpdatedAt` | string         | Yes      | `updatedAt` của báo cáo FE đang giữ                   |
| `summaryNote`   | string \| null | Yes      | ≤ 2000 ký tự; `null` hoặc rỗng = xóa ghi chú          |

```json
{ "lastUpdatedAt": "2026-10-14T16:05:10Z", "summaryNote": "Margin is good; outsourced shuttle cost matched the quotation." }
```

**`200 OK`** — `value` là [`FinancialReport`](#37-financialreport-fs1-fs2-fs3) đầy đủ như FS1 với `summaryNote` mới. Lỗi riêng: `404 FINANCIAL_REPORT_NOT_FOUND` (chưa có bản ghi, gọi FS1 trước), `409 FINANCIAL_REPORT_MODIFIED`, `400 VALIDATION_ERROR` (> 2000 ký tự).

---

## 13. Báo cáo quản trị (UC-73, UC-74, UC-75)

Screen §13 (đúng giờ), §14 (sự cố & khiếu nại), §15 (thời gian vận chuyển). Chỉ `LM`. Quy tắc R25. Cả ba báo cáo **chỉ đọc, tính từ dữ liệu có sẵn**, không ghi DB.

| #   | API                                  | Method & Endpoint                                                              | Role |
| --- | ------------------------------------ | ------------------------------------------------------------------------------ | ---- |
| RA1 | Báo cáo tỷ lệ giao đúng giờ          | `GET /reports/on-time-delivery`                                                | LM   |
| RA2 | Báo cáo tần suất sự cố và khiếu nại  | `GET /reports/incident-claim-frequency`                                        | LM   |
| RA3 | Báo cáo thời gian vận chuyển thực tế | `GET /reports/transit-time`                                                    | LM   |
| RA4 | Xuất báo cáo (XLSX/PDF)              | `GET /reports/{reportType}/export?format=xlsx\|pdf`                            | LM   |

`reportType` của RA4: `on-time-delivery`, `incident-claim-frequency`, `transit-time`.

**Query chung (RA1–RA4):**

| Query                  | Type          | Bắt buộc | Mô tả                                                                                                                                                  |
| ---------------------- | ------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `dateFrom`, `dateTo`   | string (date) | Yes      | `YYYY-MM-DD`, tính theo UTC, gồm cả ngày `dateTo`. `dateFrom ≤ dateTo`, khoảng ≤ 366 ngày. Mặc định FE: tháng hiện tại. Sai → `400 VALIDATION_ERROR` |
| `originCountry`        | string        | No       | Lọc theo `Booking.origin_country`                                                                                                                      |
| `destinationCountry`   | string        | No       | Lọc theo `Booking.destination_country`                                                                                                                 |
| `routeId`              | uuid          | No       | Tuyến của Route Plan chính của chuyến                                                                                                                  |
| `transportProviderId`  | uuid          | No       | Chuyến có chặng thuê ngoài của đối tác này                                                                                                             |
| `pageIndex`, `pageSize`, `sortBy` | —  | No       | Chỉ cho bảng chi tiết (mặc định `1`, `20`)                                                                                                             |

**Kỳ so sánh:** mọi KPI có `previous` = cùng bộ lọc, khoảng liền trước và **cùng độ dài** (`dateFrom - n ngày … dateFrom - 1`). KPI trả `{ "value", "previous", "change" }` với `change = value - previous` (điểm % cho tỷ lệ, số tuyệt đối cho đếm; `null` nếu `previous` không có dữ liệu). Tập chuyến nền: Transport `COMPLETED` có `completed_at` trong khoảng (R25).

**Lỗi dùng chung:** `400 VALIDATION_ERROR` (khoảng ngày sai, `delayFilter` ngoài enum), `403 FORBIDDEN` (`Only Logistics Manager can view management reports.`). Không có dữ liệu trong khoảng → **`200`** với KPI `0`/`null`, `items: []` (FE hiện trạng thái rỗng của screen).

### RA1. Báo cáo tỷ lệ giao đúng giờ

UC-73. Thêm query: `driverEmployeeId` (uuid, lọc chuyến có tài xế này), `bucket` (`ON_TIME`, `MINOR_DELAY`, `MAJOR_DELAY`, lọc bảng), `trendBy` (`WEEK` mặc định, hoặc `MONTH`), `sortBy` (`delayMinutes`, `completedAt`; mặc định `delayMinutes:desc`).

`GET /api/v1/reports/on-time-delivery?dateFrom=2026-10-01&dateTo=2026-10-31&trendBy=WEEK`

**Cách tính (R25):**

- `delayMinutes = actual_arrival_at − TransportPlan.planned_end_at` (phút, có thể âm). `actual_arrival_at` null → dùng `completed_at` của biên bản `DELIVERY`. Chuyến thiếu `planned_end_at` hoặc cả hai mốc thực tế bị **loại** và đếm ở `excluded`.
- Phân nhóm: `ON_TIME` khi `delayMinutes ≤ 60`; `MINOR_DELAY` khi `60 < delayMinutes < 180`; `MAJOR_DELAY` khi `delayMinutes ≥ 180`.
- `onTimeRate = ON_TIME / tổng chuyến tính được × 100` (1 chữ số thập phân). `slaTargetRate` là hằng số cấu hình `92` (O-F6-16), `meetsSla = onTimeRate ≥ slaTargetRate`.
- `delayCauses`: nguyên nhân chỉ **suy ra** từ `IncidentReport` của chuyến chậm (O-F6-15): lấy `IncidentReport` `≠ CANCELLED` có `severity` cao nhất của chuyến (bằng nhau thì sớm nhất theo `occurred_at`): `category = VEHICLE` hoặc `BOTH` → `VEHICLE_INCIDENT`; `HORSE_HEALTH` → `HORSE_HEALTH_INCIDENT`; `ROUTE_CHANGE` → `ROUTE_CHANGE`; không có sự cố → `UNKNOWN`. Mỗi chuyến chỉ có một `mainCause`.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "On-time delivery report retrieved successfully",
  "value": {
    "period": { "dateFrom": "2026-10-01", "dateTo": "2026-10-31", "previousDateFrom": "2026-08-31", "previousDateTo": "2026-09-30" },
    "generatedAt": "2026-11-01T01:00:00Z",
    "kpi": {
      "totalTransports": { "value": 24, "previous": 20, "change": 4 },
      "onTimeRate": { "value": 87.5, "previous": 90.0, "change": -2.5 },
      "avgDelayMinutes": { "value": 38.2, "previous": 25.0, "change": 13.2 },
      "slaTargetRate": 92,
      "meetsSla": false
    },
    "distribution": { "ON_TIME": 21, "MINOR_DELAY": 2, "MAJOR_DELAY": 1 },
    "trend": [
      { "label": "2026-W40", "from": "2026-09-28", "to": "2026-10-04", "total": 5, "onTimeRate": 100.0 },
      { "label": "2026-W41", "from": "2026-10-05", "to": "2026-10-11", "total": 6, "onTimeRate": 83.3 }
    ],
    "byProvider": [
      { "transportProviderId": "uuid", "providerName": "Eurotunnel", "total": 8, "onTimeRate": 75.0 },
      { "transportProviderId": null, "providerName": "Internal fleet", "total": 16, "onTimeRate": 93.8 }
    ],
    "delayCauses": [
      { "cause": "VEHICLE_INCIDENT", "count": 2 },
      { "cause": "UNKNOWN", "count": 1 }
    ],
    "excluded": { "count": 1, "reasons": { "MISSING_PLANNED_END": 1, "MISSING_ACTUAL_ARRIVAL": 0 } },
    "items": [
      {
        "transportId": "uuid",
        "transportCode": "TR-20261001-0005",
        "bookingCode": "REQ-20261001-0005",
        "originCountry": "France",
        "destinationCountry": "United Kingdom",
        "plannedEndAt": "2026-10-14T14:00:00Z",
        "actualArrivalAt": "2026-10-14T16:05:00Z",
        "delayMinutes": 125,
        "bucket": "MINOR_DELAY",
        "mainCause": "VEHICLE_INCIDENT"
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 3,
    "totalPages": 1
  }
}
```

`items` chỉ gồm chuyến **trễ** (`bucket ≠ ON_TIME`) để đúng bảng "chuyến trễ" của screen §13; truyền `bucket=ON_TIME` để xem chuyến đúng giờ.

### RA2. Báo cáo tần suất sự cố và khiếu nại

UC-74. Thêm query: `incidentCategory` (CSV `incident_category`: `VEHICLE`, `HORSE_HEALTH`, `BOTH`, `ROUTE_CHANGE`), `severity` (CSV `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`), `vehicleId`, `horseId`, `claimType` (CSV), `sortBy` (`occurredAt` mặc định `desc`).

`GET /api/v1/reports/incident-claim-frequency?dateFrom=2026-10-01&dateTo=2026-10-31`

**Cách tính (R25):**

- `incidentRate = số chuyến hoàn tất có ≥ 1 IncidentReport (≠ CANCELLED) / tổng chuyến hoàn tất × 100`; `claimRate = số chuyến hoàn tất có ≥ 1 Claim (≠ CANCELLED) / tổng chuyến hoàn tất × 100`. Mẫu số là Transport `COMPLETED` trong khoảng (như RA1).
- `totalIncidents` đếm theo `IncidentReport.occurred_at` trong khoảng và các bộ lọc; `totalClaims` đếm theo `Claim.submitted_at`, `≠ CANCELLED`.
- `emergencyCostByCategory`: tổng `EmergencyCostRequest.approved_amount` (trạng thái `APPROVED`) theo `emergency_cost_category`.
- `vehicleReliability`: theo xe, số sự cố và `repairRequiredCount`; không có "lịch bảo dưỡng" trong DB nên chỉ xếp hạng theo số sự cố (ngoài phạm vi: `ALT-02` dự báo bảo trì).

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Incident and claim frequency report retrieved successfully",
  "value": {
    "period": { "dateFrom": "2026-10-01", "dateTo": "2026-10-31", "previousDateFrom": "2026-08-31", "previousDateTo": "2026-09-30" },
    "generatedAt": "2026-11-01T01:00:00Z",
    "kpi": {
      "completedTransports": { "value": 24, "previous": 20, "change": 4 },
      "totalIncidents": { "value": 5, "previous": 3, "change": 2 },
      "incidentRate": { "value": 16.7, "previous": 10.0, "change": 6.7 },
      "totalClaims": { "value": 2, "previous": 1, "change": 1 },
      "claimRate": { "value": 8.3, "previous": 5.0, "change": 3.3 },
      "totalEmergencyCost": { "value": 8500000, "previous": 3500000, "change": 5000000 },
      "currency": "VND"
    },
    "incidentsByCategory": [
      { "category": "VEHICLE", "count": 3 },
      { "category": "HORSE_HEALTH", "count": 2 },
      { "category": "BOTH", "count": 0 },
      { "category": "ROUTE_CHANGE", "count": 0 }
    ],
    "incidentsBySeverity": { "LOW": 1, "MEDIUM": 2, "HIGH": 1, "CRITICAL": 1 },
    "incidentsByType": [
      { "incidentType": "BREAKDOWN", "count": 2 },
      { "incidentType": "FEVER", "count": 1 }
    ],
    "claimsByType": [ { "claimType": "HORSE_INJURY", "count": 1 }, { "claimType": "DELAY", "count": 1 } ],
    "claimsByStatus": { "PENDING": 1, "APPROVED": 0, "RESOLVED": 1, "REJECTED": 0, "CANCELLED": 0 },
    "emergencyCostByCategory": [
      { "category": "VETERINARY", "amount": 5000000 },
      { "category": "VEHICLE_REPAIR", "amount": 3500000 }
    ],
    "vehicleReliability": [
      { "vehicleId": "uuid", "vehicleCode": "VEH-0003", "licensePlate": "51C-123.45", "incidentCount": 2, "repairRequiredCount": 1 }
    ],
    "items": [
      {
        "incidentReportId": "uuid",
        "incidentCode": "INC-20261014-0003",
        "occurredAt": "2026-10-14T11:20:00Z",
        "category": "HORSE_HEALTH",
        "incidentType": "FEVER",
        "severity": "MEDIUM",
        "status": "RESOLVED",
        "transportCode": "TR-20261001-0005",
        "emergencyCost": 3500000,
        "claimCodes": ["CLM-20261015-0005"]
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 5,
    "totalPages": 1
  }
}
```

`incidentsByType` gộp `vehicle_incident_type` và `horse_incident_type` (giá trị DB, xem DBML); `claimsByType` dùng `claim_type` (Mục 2.1). Các số trong ví dụ chỉ để minh họa.

### RA3. Báo cáo thời gian vận chuyển thực tế

UC-75. Thêm query: `delayFilter` (`LATE_OVER_1_DAY`: thực tế vượt ước tính > 1 ngày; `EARLY`: sớm hơn ước tính), `sortBy` (`actualDays`, `deltaDays`; mặc định `deltaDays:desc`).

`GET /api/v1/reports/transit-time?dateFrom=2026-10-01&dateTo=2026-10-31&delayFilter=LATE_OVER_1_DAY`

**Cách tính (R25):**

- `actualMinutes = actual_arrival_at − actual_departure_at` của Transport (nếu thiếu `actual_departure_at` → loại, đếm ở `excluded`). `estimatedMinutes`: ưu tiên Route Plan chính (`RoutePlan` có `primary_route_plan_id` null) rồi `TransportPlan.estimated_duration_minutes`; không có → loại.
- `deltaDays = (actualMinutes − estimatedMinutes) / 1440` (có dấu, 1 chữ số thập phân).
- `avgActualDays` = trung bình thực tế; `avgDelayDays` = trung bình `deltaDays` (có dấu); `accuracyRatio = Σ actualMinutes / Σ estimatedMinutes × 100` (tính gộp theo tổng, O-F6-16).
- `distribution`: các khoảng `deltaDays` `<= -1`, `(-1, 0]`, `(0, 1]`, `(1, 2]`, `> 2`.
- `routeBenchmark`: nhóm theo `(originCountry → destinationCountry)` (không có bảng tuyến chuẩn trong DB); chỉ nhóm có ≥ 1 chuyến.

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transit time report retrieved successfully",
  "value": {
    "period": { "dateFrom": "2026-10-01", "dateTo": "2026-10-31", "previousDateFrom": "2026-08-31", "previousDateTo": "2026-09-30" },
    "generatedAt": "2026-11-01T01:00:00Z",
    "kpi": {
      "totalTransports": { "value": 22, "previous": 18, "change": 4 },
      "avgActualDays": { "value": 3.4, "previous": 3.1, "change": 0.3 },
      "avgDelayDays": { "value": 0.4, "previous": 0.1, "change": 0.3 },
      "accuracyRatio": { "value": 112.0, "previous": 105.0, "change": 7.0 }
    },
    "distribution": [
      { "range": "<=-1", "count": 1 },
      { "range": "(-1,0]", "count": 9 },
      { "range": "(0,1]", "count": 8 },
      { "range": "(1,2]", "count": 3 },
      { "range": ">2", "count": 1 }
    ],
    "routeBenchmark": [
      { "originCountry": "France", "destinationCountry": "United Kingdom", "total": 12, "avgActualDays": 3.0, "avgEstimatedDays": 2.7, "avgDeltaDays": 0.3 }
    ],
    "excluded": { "count": 2, "reasons": { "MISSING_ACTUAL_DEPARTURE": 1, "MISSING_ESTIMATE": 1 } },
    "items": [
      {
        "transportId": "uuid",
        "transportCode": "TR-20261001-0005",
        "originCountry": "France",
        "destinationCountry": "United Kingdom",
        "actualDepartureAt": "2026-10-11T06:30:00Z",
        "actualArrivalAt": "2026-10-14T16:05:00Z",
        "estimatedDays": 3.0,
        "actualDays": 3.4,
        "deltaDays": 0.4
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 22,
    "totalPages": 2
  }
}
```

### RA4. Xuất báo cáo

UC-73/74/75 bước xuất. Cùng bộ lọc với báo cáo tương ứng (O-F6-17: BE dựng file từ đúng dữ liệu RA1/RA2/RA3, không phân trang: toàn bộ dòng khớp bộ lọc, tối đa 10.000 dòng).

`GET /api/v1/reports/{reportType}/export?format=xlsx&dateFrom=2026-10-01&dateTo=2026-10-31`

| Query    | Type   | Bắt buộc | Mô tả                                        |
| -------- | ------ | -------- | -------------------------------------------- |
| `format` | string | Yes      | `xlsx` hoặc `pdf`                            |
| (còn lại) | —     | —        | Giống query của RA1/RA2/RA3 tương ứng, trừ `pageIndex`/`pageSize` |

**`200 OK`** — **không** dùng envelope JSON:

```http
Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet   (xlsx)
Content-Type: application/pdf                                                    (pdf)
Content-Disposition: attachment; filename="on-time-delivery-2026-10-01_2026-10-31.xlsx"
```

Lỗi (envelope lỗi): `400 VALIDATION_ERROR` (`reportType` hoặc `format` sai, khoảng ngày sai), `403 FORBIDDEN`, `422 NO_DATA_TO_EXPORT` ("There is no data to export for the selected filters"), `422 EXPORT_TOO_LARGE` ("More than 10,000 rows match. Narrow the filters and try again").

---

## 14. Lịch sử và hồ sơ kiểm toán (UC-77)

Screen §16. Quy tắc R26. LM thấy đầy đủ; Customer chỉ thấy bản rút gọn của chuyến thuộc Booking của mình (UC-77 ALT-02). Không có bảng DB mới; việc xuất hồ sơ chạy nền, trạng thái job lưu ở Redis (O-F6-17).

| #   | API                                | Method & Endpoint                                   | Role                                   |
| --- | ---------------------------------- | --------------------------------------------------- | -------------------------------------- |
| AU1 | Tra cứu kho lưu trữ chuyến         | `GET /transport-archive`                            | LM                                     |
| AU2 | Xem hồ sơ kiểm toán của chuyến     | `GET /transports/{transportId}/audit`               | LM (đầy đủ), CUS (rút gọn, chuyến của mình) |
| AU3 | Yêu cầu xuất gói hồ sơ             | `POST /transports/{transportId}/audit-exports`      | LM                                     |
| AU4 | Xem trạng thái / tải gói đã xuất   | `GET /audit-exports/{exportId}`                     | LM (người yêu cầu hoặc LM khác)        |

**Lối vào:** sidebar LM "Audit & Archive" → AU1 → chọn một chuyến → AU2; nút **Xuất hồ sơ** → AU3 → thăm dò AU4. Customer: Booking Details → chuyến đã hoàn tất → "Xem lịch sử chuyến" → AU2; nút **Tải e-POD** dùng EP1 (Mục 11), không thuộc AU.

**Lỗi dùng chung:**

| HTTP | errorCode                  | Message                                                                                  | Dùng ở      |
| ---- | -------------------------- | ---------------------------------------------------------------------------------------- | ----------- |
| 404  | `TRANSPORT_NOT_FOUND`      | Transport not found                                                                      | AU2, AU3    |
| 404  | `EXPORT_NOT_FOUND`         | Export job not found or expired                                                          | AU4         |
| 409  | `INVALID_TRANSPORT_STATUS` | Only completed transports can be exported as an audit package                            | AU3         |
| 403  | `FORBIDDEN`                | Only Logistics Manager can access the audit archive.                                     | AU1, AU3, AU4 |

### AU1. Tra cứu kho lưu trữ chuyến

UC-77 bước 1–3. Chỉ chuyến `COMPLETED` (và `CANCELLED` khi `includeCancelled=true`). Tìm trên toàn bộ DB bằng một ô search.

`GET /api/v1/transport-archive?search=985120012345678&pageIndex=1&pageSize=20`

| Query                          | Type          | Bắt buộc | Mô tả                                                                                                                          |
| ------------------------------ | ------------- | -------- | ------------------------------------------------------------------------------------------------------------------------------ |
| `search`                       | string        | No       | ≤ 200 ký tự, chứa chuỗi, không phân biệt hoa thường, trên: `microchipNumber`, `passportNumber`, `horseName`, `bookingCode`, `transportCode`, `customerName` |
| `completedFrom`, `completedTo` | string (date) | No       | Khoảng `completed_at` (UTC)                                                                                                    |
| `originCountry`, `destinationCountry` | string | No       | Lọc theo Booking                                                                                                              |
| `hasClaim`                     | boolean       | No       | `true` chỉ chuyến có ≥ 1 claim `≠ CANCELLED`                                                                                    |
| `includeCancelled`             | boolean       | No       | Mặc định `false`                                                                                                                |
| `pageIndex`, `pageSize`        | number        | No       | Mặc định `1`, `20`                                                                                                              |
| `sortBy`                       | string        | No       | `completedAt` (mặc định `desc`), `transportCode`                                                                                |

**`200 OK`**

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport archive retrieved successfully",
  "value": {
    "items": [
      {
        "transportId": "uuid",
        "transportCode": "TR-20261001-0005",
        "status": "COMPLETED",
        "bookingId": "uuid",
        "bookingCode": "REQ-20261001-0005",
        "customerName": "Example Racing Club",
        "originCountry": "France",
        "destinationCountry": "United Kingdom",
        "horses": [ { "horseId": "uuid", "name": "Pegasus King", "microchipNumber": "985120012345678", "passportNumber": "FR-2020-0001" } ],
        "completedAt": "2026-10-14T16:05:00Z",
        "claimCount": 1,
        "incidentCount": 1
      }
    ],
    "pageIndex": 1,
    "pageSize": 20,
    "totalItems": 1,
    "totalPages": 1
  }
}
```

### AU2. Xem hồ sơ kiểm toán của chuyến

UC-77 bước 4–6, ALT-02. Một API trả các khối dữ liệu tổng hợp; FE chọn khối cần cho từng tab bằng `blocks` để tránh tải thừa. Khối bị thiếu dữ liệu trả `null` hoặc `[]`, không lỗi.

`GET /api/v1/transports/{transportId}/audit?blocks=booking,horses,routing`

| Query    | Type   | Bắt buộc | Mô tả                                                                                                                              |
| -------- | ------ | -------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `blocks` | string | No       | CSV trong `booking`, `horses`, `routing`, `compliance`, `operations`, `finance`. Bỏ trống = tất cả khối mà role được xem            |
| `limit`  | number | No       | Số dòng tối đa của `timeline` (mặc định `200`, tối đa `1000`). Dữ liệu dài hơn: dùng AU3 để xuất đủ                                  |

| Khối         | Nội dung                                                                                                                                                          | LM | CUS |
| ------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | -- | --- |
| `booking`    | Booking, Customer, báo giá/hóa đơn đã chốt (mã, trạng thái, tổng), claim (mã, trạng thái)                                                                           | ✓  | Rút gọn: không có báo giá nội bộ |
| `horses`     | Ngựa trong chuyến: `microchipNumber`, `passportNumber`, `weightKg`, `heightCm`, `HorseHealthLog` theo thời gian                                                      | ✓  | Ngựa của mình; nhật ký sức khỏe chỉ các dòng Customer đã được xem ở Flow 4 |
| `routing`    | Route Plan chính và các phương án thay đổi, từng chặng (nội bộ/thuê ngoài, `outsourcingCost` chỉ LM), mốc dự kiến và thực tế                                         | ✓  | Chặng và mốc thực tế; **không** có chi phí thuê ngoài, biển số, tên nhân sự |
| `compliance` | `ComplianceDossier` (MAIN/EXTRA), tài liệu và phiên bản, `QuarantineProof`, `CustomsClearanceProof`, ghi chú bác sĩ thú y                                             | ✓  | Danh sách tài liệu đã duyệt, không có `veterinarianNote` |
| `operations` | Biên bản bàn giao (LM: mọi loại; CUS: chỉ `PICKUP`/`DELIVERY`), sự cố (LM: đủ; CUS: chỉ `HIGH`/`CRITICAL`, đã lược nội dung nội bộ), `AuditDossier`                    | ✓  | Rút gọn; bản ghi `visibility = INTERNAL` bị ẩn |
| `finance`    | Hóa đơn và biên lai (IV6), `FinancialReport` (FS1 dạng đã lưu), chi phí khẩn cấp đã duyệt                                                                           | ✓  | **Không có khối này** (O-F6-14) |

- Customer gọi với `blocks` gồm khối không được xem: BE bỏ khối đó (không `403`); khối `finance` luôn vắng.
- `AuditDossier.visibility = INTERNAL` chỉ LM thấy; `PUBLIC` Customer thấy.

**`200 OK`** (LM, `blocks=booking,operations`):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Transport audit retrieved successfully",
  "value": {
    "viewMode": "FULL",
    "generatedAt": "2026-11-01T02:00:00Z",
    "transport": {
      "transportId": "uuid",
      "transportCode": "TR-20261001-0005",
      "status": "COMPLETED",
      "completedAt": "2026-10-14T16:05:00Z",
      "actualDepartureAt": "2026-10-11T06:30:00Z",
      "actualArrivalAt": "2026-10-14T16:05:00Z"
    },
    "booking": {
      "bookingId": "uuid",
      "bookingCode": "REQ-20261001-0005",
      "customer": { "customerId": "uuid", "name": "Example Racing Club" },
      "originCountry": "France",
      "destinationCountry": "United Kingdom",
      "invoices": [
        { "invoiceId": "uuid", "invoiceNumber": "INV-20261105-0001", "type": "FINAL", "status": "PAID", "totalAmount": 151800000, "currency": "VND" }
      ],
      "claims": [ { "claimId": "uuid", "claimCode": "CLM-20261015-0005", "status": "RESOLVED" } ]
    },
    "operations": {
      "handovers": [
        { "handoverRecordId": "uuid", "handoverCode": "HO-20261014-0005", "handoverType": "DELIVERY", "status": "COMPLETED", "completedAt": "2026-10-14T16:05:00Z" }
      ],
      "incidents": [
        { "incidentReportId": "uuid", "incidentCode": "INC-20261014-0003", "category": "HORSE_HEALTH", "severity": "MEDIUM", "status": "RESOLVED", "occurredAt": "2026-10-14T11:20:00Z" }
      ],
      "auditDossiers": [
        { "auditDossierId": "uuid", "actionType": "HANDOVER_COMPLETED", "targetEntity": "HandoverRecord", "summary": "Delivery handover completed", "visibility": "PUBLIC", "createdAt": "2026-10-14T16:05:00Z" }
      ]
    },
    "timeline": [
      { "at": "2026-10-14T16:05:00Z", "source": "HANDOVER", "title": "Delivery handover completed", "refId": "uuid", "visibility": "PUBLIC" }
    ]
  }
}
```

`viewMode`: `FULL` (LM) hoặc `CUSTOMER` (rút gọn). `timeline` gộp theo thời gian tăng dần từ biên bản, sự cố, `AuditDossier` và đổi trạng thái của chuyến, đã áp ẩn/hiện theo role. Customer xem chuyến của Booking khác → `404 TRANSPORT_NOT_FOUND`; chuyến chưa `COMPLETED` vẫn xem được (phục vụ tra cứu), chỉ khác là AU3 từ chối.

### AU3. Yêu cầu xuất gói hồ sơ

UC-77 bước 7–9. Tạo job chạy nền; trả ngay `202`. **Idempotent:** nếu đã có job `QUEUED`/`PROCESSING` cùng `transportId`, `format`, `mode` của chính người gọi thì trả lại job đó (không tạo thêm).

`POST /api/v1/transports/{transportId}/audit-exports`

| Field    | Type   | Bắt buộc | Mô tả                                                                                                                        |
| -------- | ------ | -------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `format` | string | Yes      | `ZIP` (gói file gốc + `manifest.json`) hoặc `PDF` (một file tổng hợp có dấu niêm phong)                                       |
| `mode`   | string | Yes      | `STANDARD` hoặc `INSURANCE` (bổ sung toàn bộ tài liệu khiếu nại, bằng chứng, hóa đơn/biên lai cho hồ sơ bảo hiểm)               |

```json
{ "format": "ZIP", "mode": "INSURANCE" }
```

**`202 Accepted`**

```json
{
  "isSuccess": true,
  "code": 202,
  "message": "Audit export queued",
  "value": {
    "exportId": "uuid",
    "transportId": "uuid",
    "format": "ZIP",
    "mode": "INSURANCE",
    "status": "QUEUED",
    "requestedAt": "2026-11-01T02:00:00Z"
  }
}
```

Lỗi riêng: `400 VALIDATION_ERROR` (`format`/`mode` sai), `404 TRANSPORT_NOT_FOUND`, `409 INVALID_TRANSPORT_STATUS` (chuyến chưa `COMPLETED`).

### AU4. Xem trạng thái / tải gói đã xuất

FE thăm dò mỗi 3–5 giây khi `status` là `QUEUED`/`PROCESSING`. Job lưu ở Redis, **hết hạn sau 24 giờ** kể từ lúc `READY` (`EXPIRED`); không có bảng lịch sử xuất (P-06).

`GET /api/v1/audit-exports/{exportId}`

**`200 OK`** (`READY`, tải trực tiếp):

```json
{
  "isSuccess": true,
  "code": 200,
  "message": "Audit export retrieved successfully",
  "value": {
    "exportId": "uuid",
    "transportId": "uuid",
    "transportCode": "TR-20261001-0005",
    "format": "ZIP",
    "mode": "INSURANCE",
    "status": "READY",
    "delivery": "DIRECT",
    "downloadUrl": "https://storage.example.com/exports/TR-20261001-0005-insurance.zip?X-Signature=...",
    "downloadUrlExpiresAt": "2026-11-02T02:03:00Z",
    "fileName": "TR-20261001-0005-insurance.zip",
    "sizeBytes": 48211032,
    "sha256": "9f2c…e1",
    "errorMessage": null,
    "requestedAt": "2026-11-01T02:00:00Z",
    "completedAt": "2026-11-01T02:03:00Z"
  }
}
```

- `status`: `QUEUED`, `PROCESSING`, `READY`, `FAILED`, `EXPIRED`. Khi chưa `READY`: `downloadUrl`, `sizeBytes`, `sha256`, `completedAt` là `null`. `FAILED`: `errorMessage` có nội dung.
- `delivery = EMAIL` khi gói > 500 MB: không có `downloadUrl`; BE gửi email có liên kết tải tới email của LM yêu cầu qua `OutboxMessage` và `Notification` (xem bảng Thông báo). `READY` vẫn trả `sizeBytes`, `sha256`.
- `sha256` là băm của **chính file** trả về; trong `ZIP` còn `manifest.json` liệt kê SHA-256 từng file bên trong. `PDF` có trang niêm phong ghi thời điểm xuất, người xuất và mã băm nội dung (O-F6-17).
- `downloadUrl` là URL ký sẵn (presigned), hạn 24 giờ; hết hạn → gọi lại AU4 để lấy URL mới, nếu job còn trong Redis.

Lỗi riêng: `404 EXPORT_NOT_FOUND` (không tồn tại hoặc đã bị xóa khỏi Redis sau 24 giờ).

---

## 15. Mapping UC → API

| UC    | API                                                                                          |
| ----- | -------------------------------------------------------------------------------------------- |
| UC-62 | **Không có trong file này:** `flow4.md` HO1–HO7 (biên bản bàn giao). Nguồn của khiếu nại (CL1, CL2) và e-POD (EP1) |
| UC-63 | CL1, CL2, CL3 (`bookingId=`), CL4, CL6 (+ HO5 `claimWindowEndsAt` của `flow4.md` để biết hạn)  |
| UC-64 | CL3, CL4, CL5, CL7 (+ IV1, IV2 cho hóa đơn bồi thường `CREDIT_NOTE`, IV7, IV8)                    |
| UC-65 | **Không có endpoint riêng:** sửa HO5 `DELIVERY` của `flow4.md` theo [Mục 11](#11-hoàn-tất-chuyến-hiệu-ứng-bổ-sung-uc-65), cộng EP1 |
| UC-66 | FS1, FS2, FS3 (+ IV1, IV2 để lập hóa đơn `FINAL` từ gợi ý)                                    |
| UC-67 | IV1, IV2, IV3 (+ IV6 để mở nháp và lấy `bookingId` ở "Create another", Flow 3 TP2–TP3 để lấy `bookingId` từ Transport Plans)           |
| UC-68 | IV7 (+ IV6)                                                                                  |
| UC-69 | IV4, IV5, IV6                                                                                |
| UC-70 | IV8 (LM thủ công), IV11 + IV12 (Customer online)                                             |
| UC-71 | IV9 (+ IV2, IV7 cho luồng điều chỉnh)                                                        |
| UC-72 | IV10                                                                                         |
| UC-73 | RA1, RA4                                                                                     |
| UC-74 | RA2, RA4                                                                                     |
| UC-75 | RA3, RA4                                                                                     |
| UC-77 | AU1, AU2, AU3, AU4 (+ EP1 cho Customer tải e-POD)                                            |

**Tổng endpoint:** 12 hóa đơn/thanh toán (3 lập/sửa IV1–IV3 + 3 xem IV4–IV6 + 1 phát hành IV7 + 3 thanh toán IV8, IV11, IV12 + 1 hủy IV9 + 1 lịch sử IV10) + 7 khiếu nại (CL1–CL7) + 1 e-POD (EP1) + 3 thu chi (FS1–FS3) + 4 báo cáo (RA1–RA4) + 4 kiểm toán (AU1–AU4) = **31 endpoint**. IV12 là webhook công khai; EP1, RA4 trả file nhị phân; UC-65 không có endpoint riêng (là thay đổi của HO5).
