# Hướng dẫn flow end-to-end: từ tạo Booking đến bàn giao ngựa

> **Cập nhật:** 25/10/2026.
>
> **Nguồn:** `api-contract/flow1.md` → `flow6.md` (6 contract), cộng đối chiếu code BE (`pegaxus-be`, nhánh `feat/220-flow6-claims-reports-audit`) ở những chỗ contract và code có thể lệch. Chỗ nào code khác contract được đánh dấu **[BE thực tế]**.
>
> **Mục đích:** đọc một lần để nắm thứ tự, ai làm gì, bước nào mở khóa bước nào, trước khi test thẳng trên UI.
>
> **Phạm vi:** từ lúc Customer tạo Booking đến lúc bàn giao ngựa xong (`Transport = COMPLETED`). [Mục 9](#9-sau-bàn-giao-liền-kề-ngoài-phạm-vi-chính) chỉ tóm tắt phần hậu kỳ (quyết toán, khiếu nại, báo cáo, kiểm toán).

## Mục lục

1. [Tổng quan: 10 giai đoạn, 6 flow, 3 nhánh](#1-tổng-quan)
2. [Vai trò](#2-vai-trò)
3. [Giai đoạn 0: chuẩn bị dữ liệu nền](#giai-đoạn-0-chuẩn-bị-dữ-liệu-nền-trước-khi-test)
4. [Giai đoạn 1–9 chi tiết](#giai-đoạn-1-booking-flow-1)
5. [Nhánh phụ](#nhánh-phụ)
6. [Bảng trạng thái các thực thể](#bảng-trạng-thái)
7. [Cổng chặn: bước nào mở khóa bước nào](#cổng-chặn)
8. [Checklist test theo thứ tự (happy path)](#checklist-test-theo-thứ-tự-happy-path)
9. [Sau bàn giao](#9-sau-bàn-giao-liền-kề-ngoài-phạm-vi-chính)
10. [Những chỗ dễ vướng khi test](#những-chỗ-dễ-vướng-khi-test)

---

## 1. Tổng quan

### Số quy trình

**10 giai đoạn** (0 là chuẩn bị, 1–9 chạy tuần tự theo thời gian), chạy trên **6 flow** của hệ thống, kèm **3 nhánh phụ** có thể rẽ vào bất cứ lúc nào.

| GĐ | Tên | Flow | Ai làm chính | Kết thúc khi |
| -- | --- | ---- | ------------ | ------------ |
| 0 | Chuẩn bị dữ liệu nền | 1, 2, 3 | LM, TS, RC, Customer | Có đủ tài khoản, địa điểm, xe, mẫu hồ sơ |
| 1 | Booking | 1 | Customer → LM | Booking `APPROVED`, sinh `Transport = CREATED` |
| 2 | Báo giá, kế hoạch tổng thể, đặt cọc | 6 + 3 | LM, Customer | Hóa đơn `DEPOSIT` `PAID` → `TransportPlan = APPROVED` |
| 3 | Phân công đợt 1 + lộ trình + thẩm định pháp lý | 3 + 2 | LM, RC, TS | `RoutePlan = CONFIRMED`, `CDos = IN_PREPARATION` |
| 4 | Hồ sơ pháp lý | 2 | Customer, TS | `CDos = APPROVED` |
| 5 | Phân công đợt 2 | 3 | LM | `Transport = READY` |
| 6 | Chuẩn bị và khởi hành | 4 | Escort, Driver | Biên bản `PICKUP` hoàn tất → `Transport = IN_TRANSIT` |
| 7 | Trên đường | 4 (+ 2) | Driver, Escort, TS | Đến điểm bàn giao cuối |
| 8 | Bàn giao cuối | 4 (+ 6) | Escort, Driver | Biên bản `DELIVERY` hoàn tất → `Transport = COMPLETED` |
| 9 | Sau bàn giao | 6 | LM, Customer | Quyết toán, khiếu nại, báo cáo (ngoài phạm vi chính) |

Ba nhánh phụ:

1. **Sự cố trên đường** (Flow 5): rẽ vào trong GĐ 7, có thể đổi lộ trình sang BACKUP hoặc RETURN.
2. **Hồ sơ pháp lý bị trả/từ chối** (Flow 2): vòng lặp ở GĐ 4.
3. **Customer gọi hotline đổi/hủy sau khi đã duyệt** (Flow 1 `negotiated-status`): kéo ngược Booking về `DRAFT` hoặc hủy.

### Sơ đồ tổng

```mermaid
flowchart TD
    A[GĐ1: Customer tạo Booking PENDING] --> B{LM duyệt?}
    B -- từ chối --> X1[REJECTED - kết thúc]
    B -- duyệt --> C[Booking APPROVED<br/>Transport CREATED]
    C --> D[GĐ2: LM lập + phát hành QUOTATION]
    D --> E[LM tạo TransportPlan DRAFT<br/>Transport PLANNING]
    E --> F[LM lập + phát hành DEPOSIT]
    F --> G[Customer thanh toán SePay<br/>hoặc LM ghi nhận tay]
    G --> H[DEPOSIT PAID<br/>TransportPlan APPROVED]
    H --> I[GĐ3: LM gán TS + RC]
    I --> J[TS: tạo CDos MAIN DRAFT]
    I --> K[RC: lập RoutePlan PRIMARY + BACKUP]
    J --> L{TS thẩm định<br/>khả thi pháp lý?}
    K --> L
    L -- không --> K
    L -- khả thi --> M[RoutePlan CONFIRMED<br/>CDos IN_PREPARATION]
    M --> N[GĐ4: Customer upload, TS duyệt<br/>→ nộp cơ quan → CDos APPROVED]
    M --> O[GĐ5: LM gán Driver + Escort<br/>Transport READY]
    O --> P[GĐ6: Escort PRE_TRIP_CHECK<br/>Biên bản PICKUP]
    N -.không chặn BE.-> P
    P --> Q[Transport IN_TRANSIT]
    Q --> R[GĐ7: GPS, nhật ký sức khỏe,<br/>TRANSFER, BCP, hải quan]
    R --> S{Sự cố?}
    S -- có --> T[Nhánh sự cố: Flow 5]
    T --> R
    R --> U[GĐ8: POST_TRIP_CHECK<br/>Biên bản DELIVERY]
    U --> V[Transport COMPLETED<br/>FinancialReport được tạo]
    V --> W[GĐ9: FINAL, claim 24h, báo cáo, kiểm toán]
```

---

## 2. Vai trò

| Viết tắt | Vai trò | Việc chính trong flow này |
| -------- | ------- | ------------------------- |
| **CUS** | Customer | Đăng ký, tạo ngựa, tạo Booking, upload giấy tờ, thanh toán, nhận ngựa, khiếu nại |
| **LM** | Logistics Manager | Duyệt Booking, lập hóa đơn, tạo TransportPlan, phân công 2 đợt, quyết định sự cố và chi phí khẩn cấp, cấp tài khoản nhân viên |
| **TS** | Transport Specialist | Mẫu hồ sơ, tạo hồ sơ chuyến (CDos), thẩm định giấy tờ, nộp cơ quan, chốt kết quả kiểm dịch và hải quan, xác nhận khả thi pháp lý của lộ trình |
| **RC** | Fleet & Route Coordinator | Địa điểm, tuyến, xe, lập RoutePlan, đề xuất đổi lộ trình khi sự cố |
| **DRV** | Driver | Chạy từng chặng, gửi GPS, ký biên bản bàn giao, báo sự cố xe |
| **ESC** | Escort | Ghi nhật ký sức khỏe từng ngựa, ký biên bản bàn giao, báo sự cố y tế |

Ngoài hệ thống: bác sĩ thú y, hải quan, kiểm dịch **không có tài khoản**; mọi kết quả do TS/LM/Escort nhập thay.

Mọi thông báo đi qua hai kênh: **Web (SignalR + inbox)** và **Email**. Không có SMS, không có app mobile (web responsive).

---

## Giai đoạn 0: chuẩn bị dữ liệu nền (trước khi test)

Không có bước này thì các giai đoạn sau sẽ kẹt ở lỗi thiếu dữ liệu.

| Ai | Việc | Ghi chú |
| -- | ---- | ------- |
| CUS | Tự đăng ký (A1) và xác thực email bằng OTP 6 số (A2) | OTP hết hạn 5 phút, gửi lại cách 60 giây, nhập sai quá 5 lần thì hủy |
| LM | Cấp tài khoản nhân viên (A14) | Cần ít nhất: **1 TS, 1 RC, 1 Driver, 1 Escort**. Muốn test bàn giao giữa chặng (`TRANSFER`) cần **2 Driver** |
| CUS | Tạo ngựa (H2) | `microchipNumber` và `passportNumber` không trùng toàn hệ thống |
| RC | Địa điểm (LOC3), tuyến (ROT3) | Chuyến quốc tế cần ít nhất 1 điểm loại `BORDER_GATE` / `AIRPORT` / `SEAPORT`. Chuyến dài cần `REST_STOP` |
| RC | Xe (VH3), trạng thái `AVAILABLE` | Đăng kiểm/bảo hiểm chưa hết hạn, tổng `capacityHorses` ≥ số ngựa, cùng `transportMode` với chặng |
| TS | Danh mục yêu cầu pháp lý `ComplianceRequirement` (C3) và mẫu hồ sơ `DossierTemplate` đang `ACTIVE` (T3) | Mẫu phải khớp cặp nước của chuyến, nếu không bước tạo CDos không có mẫu để chọn |
| LM | Provider thuê ngoài (PV3) | Chỉ khi có chặng thuê ngoài (hãng bay, vận tải ngoài) |

---

## Giai đoạn 1: Booking (Flow 1)

**Ai:** CUS tạo, LM duyệt. **Kết quả:** `Booking = APPROVED`, hệ thống tự sinh `Transport = CREATED`.

### 1.1 Customer tạo Booking

| Bước | API | Ghi chú |
| ---- | --- | ------- |
| Tạo | `POST /bookings` (B1) | Booking vào thẳng `PENDING`. Ghi lịch sử. LM nhận thông báo "New booking to review" |
| Thêm/sửa/gỡ ngựa | B2, B3, B4 | Chỉ chọn ngựa của chính mình, mỗi ngựa 1 lần |
| Cập nhật Booking | `PATCH /bookings/{id}` (B5) | Xem lưu ý **[BE thực tế]** bên dưới |
| Hủy | `POST /bookings/{id}/cancel` (B6) | Chỉ khi `PENDING`, bắt buộc lý do |

**Quy tắc khi tạo:**

- Điểm đi và điểm đến phải thuộc **Liên minh châu Âu hoặc Vương quốc Anh**. Đi và đến cùng nước thì nước đó phải là **UK**.
- `requestedDepartureDate` phải cách hôm nay **từ 3 tuần đến 2 tháng**. `requestedArrivalDate` (nếu có) không trước ngày đi.
- Phải gửi đủ 4 tọa độ (điểm đi/đến, chọn trên bản đồ).
- Tối thiểu 1 ngựa. Quy tắc nghiệp vụ **tối đa 9 ngựa/Booking** (BR-BOOKING-02): 10 ngựa phải tách 2 Booking. Tôi chưa thấy BE chặn ở bước tạo Booking; chỉ báo giá tự động mới giới hạn 1–9 ngựa.

> **[BE thực tế] Sửa Booking phải đi qua `DRAFT`.** Contract ghi "sửa khi `PENDING`", nhưng code BE chỉ cho sửa Booking và danh sách ngựa khi Booking ở `DRAFT`. Luồng đúng khi test:
> `PENDING` → `PATCH /bookings/{id}/status` với `DRAFT` → sửa → `PATCH /bookings/{id}/status` với `PENDING` (nộp lại, LM nhận thông báo lần nữa).

### 1.2 LM duyệt hoặc từ chối

| Quyết định | API | Điều kiện | Kết quả |
| ---------- | --- | --------- | ------- |
| Duyệt | `POST /bookings/{id}/approve` (B9) | `PENDING`, có ≥ 1 ngựa | `APPROVED`; tạo `Transport` (`CREATED`); email + thông báo Customer |
| Từ chối | `POST /bookings/{id}/reject` (B10) | `PENDING`, bắt buộc lý do | `REJECTED`; email báo Customer. **Kết thúc** |

Lịch sử mọi thay đổi xem ở `GET /bookings/{id}/histories` (B11).

---

## Giai đoạn 2: Báo giá, kế hoạch tổng thể, đặt cọc (Flow 6 + Flow 3)

**Ai:** LM lập, CUS thanh toán. **Kết quả:** `DEPOSIT` `PAID` → `TransportPlan` tự `APPROVED`.

Thứ tự **bắt buộc**:

```text
LM: QUOTATION (tạo → phát hành)
  → LM: TransportPlan (TP1, DRAFT, Transport → PLANNING)
  → LM: DEPOSIT (tạo → phát hành)
  → CUS thanh toán (SePay) hoặc LM ghi nhận tay
  → DEPOSIT PAID → TransportPlan APPROVED (hệ thống tự làm)
```

### 2.1 Báo giá (`QUOTATION`)

| Bước | API | Ghi chú |
| ---- | --- | ------- |
| Xem trước dòng phí | IV1 | Server dựng sẵn 9 dòng theo bảng giá |
| Tạo nháp | IV2 | **Không gửi `items`** (gửi thì `422 INVOICE_ITEMS_GENERATED`). Gửi `transitDays` (1–60). Booking từ 10 ngựa thì LM nhập tay và bắt buộc có `note` |
| Phát hành | IV7 | Customer thấy hóa đơn từ lúc này |

`QUOTATION` không thanh toán, không bao giờ `OVERDUE`, chỉ có thể bị hủy. **Không có API "Customer đồng ý báo giá"**: việc đồng ý được hiểu là Customer chịu trả cọc.

### 2.2 Kế hoạch tổng thể (`TransportPlan`)

`POST /bookings/{bookingId}/transport-plans` (TP1), do LM. `TransportPlan = DRAFT`, `Transport = PLANNING`. Mỗi Booking chỉ có 1 TransportPlan chưa hủy.

> **Phải tạo TransportPlan trước khi cọc được thanh toán.** Nếu cọc `PAID` mà chưa có plan, hệ thống bỏ qua việc duyệt plan (không báo lỗi), và về sau không có cơ chế tự duyệt lại.

### 2.3 Đặt cọc (`DEPOSIT`)

- Điều kiện: có `QUOTATION` đã phát hành (không thì `409 QUOTATION_REQUIRED`), `Transport` ở `CREATED`/`PLANNING`/`READY`.
- Dòng phí: **một dòng** bằng **40% subtotal của báo giá**, cộng VAT 20%.
- `dueDate` là ngày giờ ISO 8601 kèm múi giờ, không được ở quá khứ.
- Phát hành: IV7. Server tính lại và so với bản nháp; lệch thì `409 INVOICE_SOURCE_CHANGED`.

### 2.4 Thanh toán

Chỉ **thanh toán toàn phần**, chỉ VND số nguyên.

| Đường | API | Ai |
| ----- | --- | -- |
| Online (SePay) | IV11 "Pay now" → trình duyệt chuyển sang SePay → SePay gọi IPN `POST /payments/webhook` (IV12) | Customer |
| Thủ công | IV8 ghi nhận | LM |

Khi thanh toán thành công: `Receipt = CONFIRMED`, `Invoice = PAID`, `TransportPlan` `DRAFT/PENDING` → `APPROVED`. Chi tiết luồng SePay: `SEPAY_IPN_FLOW.md`.

Hóa đơn quá hạn: job nền chạy **mỗi giờ**, chuyển `ISSUED` → `OVERDUE` (trừ `QUOTATION`), báo Customer và LM.

---

## Giai đoạn 3: Phân công đợt 1, lộ trình và thẩm định pháp lý (Flow 3 + Flow 2)

**Điều kiện vào:** `TransportPlan = APPROVED`. Chưa có thì RC lập lộ trình sẽ gặp `422 DEPOSIT_REQUIRED`.

### 3.1 LM phân công đợt 1

`PUT /bookings/{bookingId}/assignments`: gán **1 TS** và **1 RC** vào chuyến. Chỉ làm được khi plan đã `APPROVED`.

### 3.2 Hai việc chạy song song

| Ai | Việc | API | Kết quả |
| -- | ---- | --- | ------- |
| TS | Chọn `DossierTemplate`, tạo hồ sơ chuyến | D1 kiểm tra, D2 tạo | `ComplianceDossier` loại `MAIN`, trạng thái `DRAFT`. **Customer chưa thấy, chưa upload được.** Mẫu có cờ "mỗi ngựa" sẽ nhân thành yêu cầu riêng cho từng ngựa (5 ngựa × 5 mục = 25 yêu cầu) |
| RC | Lập `RoutePlan` loại `PRIMARY` (và `BACKUP` nếu cần) | RP1 | `RoutePlan = DRAFT` |

**Quy tắc lập lộ trình** (nếu sai thì RP1/RP4 trả lỗi):

- Chặng liên tục: chặng sau bắt đầu đúng nơi chặng trước kết thúc, giờ đi chặng sau ≥ giờ đến chặng trước.
- Từ 06/11/2026 BE không còn kiểm luật nghỉ khi lập Route Plan (chặng đường bộ tối đa 24 giờ, điểm dừng 45 phút, điểm dừng 24 giờ cho hành trình dài) và không còn bắt chuyến quốc tế có điểm `BORDER_GATE` / `AIRPORT` / `SEAPORT` (`REST_RULE_VIOLATION`, `BCP_REQUIRED` không còn trả ở RP1/RP4).
- Xe: chặng `SEA`/`AIR` không nhận xe nội bộ, phải thuê ngoài (`SEGMENT_REQUIRES_OUTSOURCING`); không chồng lịch với plan khác, đủ sức chứa ngựa.
- `BACKUP` phải cùng điểm đầu/cuối với `PRIMARY` và khác chuỗi tuyến (`BACKUP_NOT_ANCHORED`, `IDENTICAL_CONTINGENCY_ROUTE`).
- Chặng thuê ngoài (OS1) không nhận xe và không nhận Driver/Escort.

### 3.3 TS thẩm định khả thi pháp lý (RP7)

Cổng quan trọng nhất của giai đoạn này. **Phải có CDos (D2) trước**, nếu không `409 DOSSIER_NOT_INITIALIZED`.

| Kết quả TS chọn | Hệ quả |
| --------------- | ------ |
| **Khả thi** | `RoutePlan = CONFIRMED`; `CDos MAIN`: `DRAFT` → `IN_PREPARATION` (**Customer từ đây mới thấy và upload được**); mọi `BACKUP` đang `DRAFT` của plan cũng → `CONFIRMED`; xe `AVAILABLE` → `ASSIGNED`; thông báo LM |
| **Không khả thi** | RoutePlan và CDos giữ `DRAFT`; thông báo RC kèm lý do; RC sửa lộ trình (RP4) rồi nộp thẩm định lại |

LM **không** duyệt RoutePlan (đã bỏ bước này). Sau `CONFIRMED` không còn API sửa chặng, provider hay xe của RoutePlan đó (đổi giữa đường là nhánh sự cố).

---

## Giai đoạn 4: Hồ sơ pháp lý (Flow 2)

**Ai:** CUS và TS. **Điều kiện vào:** `CDos = IN_PREPARATION`. Giai đoạn này chạy **song song** với GĐ 5.

### 4.1 Vòng giấy tờ

```text
CUS upload giấy tờ cho từng yêu cầu (U1)
  → TS thẩm định (V1 Đạt / V2 Từ chối + tạo DocumentRequest kèm lý do)
      ├─ Đạt: giấy tờ SATISFIED, bị khóa (DOCUMENT_ALREADY_VERIFIED)
      └─ Từ chối: CUS nộp lại bản mới (U3, version + 1) → TS duyệt lại
  → TS có thể nhắc nộp thiếu (UC-25), hoặc miễn trừ một yêu cầu (D6 Waive)
```

- Giấy tờ có ngày hết hạn: bị từ chối ngay nếu hết hạn, hoặc hết hạn sớm hơn ngày khởi hành.
- **TS không upload thay Customer** (đã chốt).
- Tiến độ % = số yêu cầu bắt buộc `SATISFIED`/`WAIVED` ÷ tổng yêu cầu bắt buộc.

### 4.2 Nộp cơ quan chức năng

| Bước | API | Điều kiện | Kết quả |
| ---- | --- | --------- | ------- |
| Chuyển sẵn sàng | V4 | 100% yêu cầu bắt buộc `SATISFIED`/`WAIVED` | `CDos = READY_FOR_SUBMISSION` |
| Ghi nhận nộp | S1 | `READY_FOR_SUBMISSION` | `CDos = SUBMITTED` (mã lần nộp tăng nếu nộp lại) |
| Cập nhật kết quả | S3 | | Xem bảng dưới |

| Kết quả S3 | Hệ quả |
| ---------- | ------ |
| Chấp thuận | `CDos = APPROVED` (hoàn tất bình thường) |
| **Trả về để sửa** (`RETURNED`) | `CDos` → `IN_PREPARATION`; Customer bổ sung; TS V4 rồi S1 nộp lại; **không giới hạn số lần** |
| **Từ chối hẳn** (`REJECTED`) | `CDos = CLOSED`, không mở lại. Chuyến coi như không đi được |

Khi `CDos` đã `SUBMITTED`/`APPROVED`, không thêm/sửa/xóa được yêu cầu nữa.

> Kết quả kiểm dịch BCP và hải quan **không** ghi đè trạng thái `CDos`. Chúng nằm ở hai bảng riêng (xem GĐ 7).

---

## Giai đoạn 5: Phân công đợt 2 (Flow 3)

**Ai:** LM. **Điều kiện vào:** RoutePlan `PRIMARY` đã `CONFIRMED`.

| Bước | API | Ghi chú |
| ---- | --- | ------- |
| Danh sách nhân sự có thể gán | PS6 (`employees/assignable`) | Hiển thị `country` hiện tại để RC/LM thấy ai đang ở gần chặng |
| Gán Driver + Escort cho từng chặng nội bộ | PS3 `POST /route-plans/{id}/personnel` | Chặng thuê ngoài **không** nhận người |
| Đổi người một chặng | PS4 | Bắt buộc có lý do |

- Một Driver/Escort không được trùng lịch giữa các chặng của plan khác. `PRIMARY` và `BACKUP` của cùng plan không kiểm trùng nhau.
- Khác nước chỉ là cảnh báo UX, BE không chặn.
- **Khi mọi chặng nội bộ của `PRIMARY` đủ Driver + Escort: `Transport` tự chuyển `READY`.** Không có nút "sẵn sàng".

Từ lúc này Driver/Escort thấy chuyến ở "Chuyến của tôi" (OT2), nhận thông báo kèm lịch.

---

## Giai đoạn 6: Chuẩn bị và khởi hành (Flow 4)

**Điều kiện vào:** `Transport = READY`.

### 6.1 Khám trước chuyến

Escort ghi `PRE_TRIP_CHECK` cho **từng ngựa** (HL1) hoặc "tất cả bình thường" (HL2). Nhật ký **bất biến**, không sửa/xóa. Sinh hiệu ngoài khoảng cho phép bị chặn (`VITAL_SIGNS_OUT_OF_RANGE`). Nếu `healthStatus = CRITICAL` hoặc cần thú y: thông báo `URGENT` cho LM và RC, response trả `canReportIncident = true` để chuyển sang báo sự cố.

### 6.2 Biên bản `PICKUP` (Customer → nhân viên)

```text
HO3 tạo (PLANNED hoặc startNow) → HO4 bắt đầu (IN_PROGRESS) → HO5 hoàn tất (COMPLETED)
```

- Người tạo: Driver/Escort được phân công, LM, RC (TS chỉ được lên lịch, không `startNow`).
- Bên giao = Customer của Booking, bên nhận = Driver chặng 1 (BE tự suy ra, client không gửi).
- HO5 bắt buộc: ghi chú tình trạng ngựa, ghi chú giấy tờ, ghi chú thiết bị, **hai ảnh chữ ký** (giao và nhận). `discrepancyNote` để trống nếu không có sai lệch.
- HO5 phải thực hiện **trong vòng 500 m** quanh điểm bàn giao, theo tọa độ gửi kèm (`NOT_IN_HANDOVER_RADIUS`). Trên môi trường dev có thể tắt bằng `Tracking__EnforceHandoverRadius=false`.
- Biên bản `COMPLETED`/`CANCELLED` là bất biến. Hủy chỉ LM/RC (HO6), lý do ≥ 10 ký tự.

### 6.3 Hiệu ứng của `PICKUP` hoàn tất (một transaction)

| Thực thể | Từ → Sang |
| -------- | --------- |
| `Transport` | `READY` → `IN_TRANSIT`, ghi giờ khởi hành thực tế |
| Chặng 1 | `IN_TRANSIT` |
| `RoutePlan` chính | `CONFIRMED` → `ACTIVE` |
| `TransportPlan` | `APPROVED` → `IN_PROGRESS` |
| Xe các chặng | `ASSIGNED` → `IN_USE` |

Thông báo cho Customer, LM, RC.

> **Không có chốt chặn BE theo trạng thái hồ sơ:** code tạo/hoàn tất biên bản `PICKUP` không kiểm `CDos = APPROVED`. Khi test, tự đảm bảo hồ sơ xong trước khi khởi hành nếu muốn đúng nghiệp vụ.

---

## Giai đoạn 7: Trên đường (Flow 4, một phần Flow 2)

**Điều kiện:** `Transport = IN_TRANSIT`. Các việc sau chạy song song, lặp lại.

| Việc | Ai | API | Ghi chú |
| ---- | -- | --- | ------- |
| Gửi vị trí GPS | DRV | GP2 | 15 giây/lần; Driver từ chối quyền vị trí thì GP3 |
| Xem hành trình | LM, RC, TS, CUS (DRV/ESC xem bản gọn) | OT3, OT4, HH1–HH3, GP1 | Tab 4 bản đồ chỉ LM, RC, TS, CUS. Customer **không thấy sự cố nội bộ** |
| Nhật ký sức khỏe định kỳ | ESC | HL1/HL2 | Loại `ROUTINE_CHECK`, `REST_STOP_CHECK`, `BORDER_CHECK`... mỗi 4–6 giờ ở trạm dừng |
| Xác nhận đến cuối chặng (cùng Driver) | DRV | HO7 | Chỉ khi ranh giới **không cần biên bản** và còn trong 500 m |
| Bàn giao giữa chặng | DRV chặng n → DRV chặng n+1 | HO3 → HO4 → HO5 (`TRANSFER`/`BORDER_HANDOVER`) | Cùng một Driver hai chặng liền kề thì **không tạo được** (`HANDOVER_NOT_REQUIRED`) |
| Kiểm dịch BCP | ESC/DRV nộp proof (Q1); TS chốt (Q3) | | Cần `CDos = APPROVED` |
| Hải quan | DRV nộp proof (X1); TS chốt (X3) | | Cần kiểm dịch mới nhất `PASSED`/`PASSED_WITH_CONDITIONS` |

Hiệu ứng của biên bản giữa chặng (HO5): chặng gửi thành `COMPLETED` (ghi giờ đến theo giờ ký), chặng nhận thành `IN_TRANSIT` (ghi giờ đi). Giờ ký là giờ chuẩn, GPS chỉ ghi giờ tạm ở ranh giới miễn biên bản.

**Kết quả kiểm dịch/hải quan:** mỗi proof có `PENDING_VERIFICATION` → TS chốt `FINALIZE` (kèm đối chiếu microchip **100% ngựa** với kiểm dịch, MRN với hải quan) hoặc `REJECT_PROOF`. Kết quả xấu đã chốt (`FAILED` kiểm dịch, `REJECTED` hải quan) tạo thông báo `URGENT` cho LM nhưng **không** đổi `CDos`; LM tự quyết bước tiếp (thường qua nhánh sự cố).

---

## Giai đoạn 8: Bàn giao cuối (Flow 4 + Flow 6)

**Điều kiện:** chặng cuối, `Transport = IN_TRANSIT`.

1. Escort ghi `POST_TRIP_CHECK` cho từng ngựa.
2. Biên bản `DELIVERY` (nhân viên → Customer): HO3 → HO4 → HO5, cùng quy tắc ghi chú, chữ ký, bán kính 500 m như `PICKUP`. Bên giao là Driver chặng cuối, bên nhận là Customer.
3. HO5 thành công, một transaction:

| Thực thể | Hiệu ứng |
| -------- | -------- |
| `Transport` | `IN_TRANSIT` → `COMPLETED`, ghi `completed_at` |
| Chặng cuối | `COMPLETED`, ghi giờ đến |
| `RoutePlan` | `ACTIVE` → `COMPLETED` |
| `TransportPlan` | `IN_PROGRESS` → `COMPLETED` |
| Xe | `IN_USE` → `AVAILABLE`, hoặc `MAINTENANCE` nếu cần |
| Thông báo | Customer (email có link e-POD PDF), LM, RC, TS; nếu có `discrepancyNote` thì nội dung nêu rõ sai lệch |
| Hồ sơ tài chính | Hệ thống tạo `FinancialReport` ngay sau khi commit (best-effort; lỗi chỉ ghi log, mở trang báo thu chi sẽ tự tạo bù) |

Customer tải biên bản e-POD qua EP1. **Đây là điểm kết thúc của chuyến đi.** Từ đây mở: lập hóa đơn `FINAL`, và cửa sổ khiếu nại **24 giờ**.

---

## Nhánh phụ

### Nhánh A: Sự cố trên đường (Flow 5)

**Chỉ tạo được khi `Transport = IN_TRANSIT`.**

```text
DRV/ESC báo: IN1 sự cố xe/giao thông, IN2 sự cố y tế ngựa (BOTH: IN1 rồi ESC IN3)
  → incident REPORTED (rồi tự PENDING). Thông báo LM, RC, TS (mọi mức, kể cả LOW)
  → Customer chỉ nhận 1 thông báo đã lược nội dung, và chỉ khi HIGH/CRITICAL
```

Hướng xử lý (LM/RC chọn):

| Tình huống | Đường đi |
| ---------- | -------- |
| Xử lý tại chỗ | Tiếp tục chuyến |
| Đổi sang tuyến dự phòng | RC: EC1 đề xuất → LM: EC2 quyết định → `BACKUP` `ACTIVE`. Các chặng primary chưa đi bị thay thế |
| PRIMARY và BACKUP đều hỏng | RC: RT2 leo thang → LM: **chờ** (RT3 Hold & Wait, 15–240 phút) hoặc **quay đầu** |
| Quay đầu (`RETURN`) | RC lập RoutePlan `RETURN` (RP1) → LM duyệt EC2 (BE tạo `CDos EXTRA`) → TS xác nhận RP7 → Customer upload giấy tờ bổ sung → `EXTRA APPROVED` → LM kích hoạt EC3 → RC báo Driver EC4 |
| Cần tiền | Crew/RC đề xuất chi phí CO1 (nhiều lần) → LM duyệt/từ chối CO5 |

Kết thúc sự cố:

- Crew tự đóng nếu không tốn chi phí và còn `REPORTED` (IN11).
- LM đóng (IN9) khi không còn chi phí `PENDING`; hủy nếu báo nhầm (IN10).
- Mức độ nghiêm trọng **chỉ tăng, không giảm** (IN12).

Chi phí khẩn cấp đã duyệt sẽ tự vào hóa đơn `FINAL` ở GĐ 9.

### Nhánh B: Hồ sơ pháp lý bị trả hoặc từ chối (Flow 2)

Đã mô tả ở GĐ 4: `RETURNED` → vòng sửa và nộp lại không giới hạn; `REJECTED` → `CDos = CLOSED`, dừng.

### Nhánh C: Customer gọi hotline đổi/hủy sau khi đã duyệt

Customer **không tự hủy** Booking `APPROVED`. Nếu LM đồng ý qua hotline thì dùng `PATCH /bookings/{id}/negotiated-status`:

| Chọn | Hệ quả |
| ---- | ------ |
| `DRAFT` | Booking `APPROVED` → `DRAFT`; `CDos MAIN` về `DRAFT` và các yêu cầu bị xóa mềm; TS và Customer nhận thông báo; công việc hồ sơ bị treo |
| `CANCELLED` | Booking và `Transport` đều `CANCELLED`; `CDos` → `CLOSED` |

---

## Bảng trạng thái

| Thực thể | Các trạng thái và đường đi |
| -------- | -------------------------- |
| **Booking** | `PENDING` ⇄ `DRAFT` (Customer) → `APPROVED` (LM) / `REJECTED` (LM) / `CANCELLED` (Customer, khi `PENDING`). `APPROVED` → `DRAFT`/`CANCELLED` qua hotline |
| **Transport** | `CREATED` → `PLANNING` (tạo TransportPlan) → `READY` (đủ Driver + Escort) → `IN_TRANSIT` (PICKUP) → `COMPLETED` (DELIVERY). `CANCELLED` |
| **TransportPlan** | `DRAFT` → `APPROVED` (cọc `PAID`) → `IN_PROGRESS` (PICKUP) → `COMPLETED` (DELIVERY). `CANCELLED` |
| **RoutePlan** | `DRAFT` → `CONFIRMED` (TS khả thi) → `ACTIVE` (PICKUP) → `COMPLETED` (DELIVERY). Hủy chỉ từ `DRAFT` |
| **ComplianceDossier** | `DRAFT` → `IN_PREPARATION` (TS khả thi) → `READY_FOR_SUBMISSION` → `SUBMITTED` → `APPROVED`. Nhánh: `RETURNED` → `IN_PREPARATION`; `REJECTED`/hủy Booking → `CLOSED` |
| **Invoice** | `DRAFT` → `ISSUED` → `PAID`; `ISSUED` → `OVERDUE` (job mỗi giờ) → `PAID`; `DRAFT`/`ISSUED`/`OVERDUE` → `CANCELLED` |
| **Receipt** | `PENDING` (IV11) → `CONFIRMED` (IPN hoặc LM ghi nhận) / `FAILED` |
| **HandoverRecord** | `PLANNED` → `IN_PROGRESS` → `COMPLETED`. `PLANNED`/`IN_PROGRESS` → `CANCELLED`. Hai trạng thái cuối bất biến |
| **Incident** | `REPORTED` → `PENDING` (tự động) → `RESOLVED`; hoặc `CANCELLED` |
| **Vehicle** | `AVAILABLE` → `ASSIGNED` (RoutePlan `CONFIRMED`) → `IN_USE` (PICKUP) → `AVAILABLE`/`MAINTENANCE` (DELIVERY) |

---

## Cổng chặn

Bước nào chưa xong thì bước sau trả lỗi gì.

| Muốn làm | Phải xong trước | Lỗi nếu chưa |
| -------- | --------------- | ------------ |
| Duyệt Booking | Booking `PENDING`, có ngựa | `INVALID_BOOKING_STATUS`, `BOOKING_HAS_NO_HORSE` |
| Lập `DEPOSIT` / `FINAL` | `QUOTATION` đã phát hành | `QUOTATION_REQUIRED` |
| Lập `FINAL` | `Transport = COMPLETED` | `INVALID_TRANSPORT_STATUS` |
| Gán TS/RC (đợt 1), lập RoutePlan | `TransportPlan = APPROVED` (cọc `PAID`) | `INVALID_TRANSPORT_PLAN_STATUS`, `DEPOSIT_REQUIRED` |
| Tạo CDos (D2) | Booking `APPROVED`, `TransportPlan = APPROVED` | `INVALID_BOOKING_STATUS` và nhóm lỗi plan |
| TS thẩm định (RP7) | Có CDos `MAIN` ở `DRAFT` | `DOSSIER_NOT_INITIALIZED`, `INVALID_DOSSIER_STATUS` |
| Customer upload giấy tờ | `CDos = IN_PREPARATION` (tức RP7 khả thi) | Customer chưa thấy CDos |
| Gán Driver/Escort (đợt 2) | RoutePlan `PRIMARY` = `CONFIRMED` | Lỗi trạng thái RoutePlan |
| `Transport = READY` | Mọi chặng nội bộ của `PRIMARY` đủ Driver + Escort | (tự động) |
| Ghi nhật ký sức khỏe, tạo biên bản `PICKUP` | `Transport = READY` | `INVALID_TRANSPORT_STATUS` |
| Chuyển CDos sang `READY_FOR_SUBMISSION` | 100% yêu cầu bắt buộc `SATISFIED`/`WAIVED` | Lỗi trạng thái yêu cầu |
| Nộp proof BCP | `CDos = APPROVED` | Lỗi trạng thái CDos |
| Nộp proof hải quan | Kiểm dịch mới nhất `PASSED`/`PASSED_WITH_CONDITIONS` | Lỗi điều kiện tiên quyết |
| Báo sự cố, đề xuất chi phí | `Transport = IN_TRANSIT` | `INVALID_TRANSPORT_STATUS` |
| Hoàn tất biên bản (HO5) | Biên bản `IN_PROGRESS`, còn trong 500 m, đủ ghi chú + 2 chữ ký | `INVALID_HANDOVER_STATUS`, `NOT_IN_HANDOVER_RADIUS`, `SIGNATURE_REQUIRED` |
| Gửi khiếu nại | Biên bản `DELIVERY` `COMPLETED`, trong 24 giờ | `HANDOVER_NOT_COMPLETED`, `CLAIM_WINDOW_EXPIRED` |

---

## Checklist test theo thứ tự (happy path)

Đi một lượt từ trên xuống. Mỗi dòng ghi **tài khoản đăng nhập** và **kết quả cần thấy**.

| # | Tài khoản | Việc | Kết quả cần thấy |
| - | --------- | ---- | ---------------- |
| 1 | LM | Cấp TS, RC, 2 Driver, 1 Escort | 5 tài khoản đăng nhập được |
| 2 | RC | Tạo địa điểm (có `BORDER_GATE`/`REST_STOP`), xe `AVAILABLE` | Xe hiện trong danh sách |
| 3 | TS | Tạo yêu cầu pháp lý + mẫu hồ sơ `ACTIVE` | Mẫu hiện đúng cặp nước |
| 4 | CUS | Đăng ký + OTP, tạo 2–3 ngựa | Đăng nhập được |
| 5 | CUS | Tạo Booking (ngày đi 3 tuần–2 tháng, nước EU/UK) | `PENDING`; LM có thông báo |
| 6 | LM | Duyệt Booking | `APPROVED`; có `Transport = CREATED`; Customer nhận email |
| 7 | LM | Lập + phát hành `QUOTATION` | Customer thấy báo giá |
| 8 | LM | Tạo `TransportPlan` | `Transport = PLANNING` |
| 9 | LM | Lập + phát hành `DEPOSIT` | Customer thấy hóa đơn cọc |
| 10 | CUS | Pay now (SePay) hoặc LM ghi nhận tay | `DEPOSIT = PAID`; `TransportPlan = APPROVED` |
| 11 | LM | Gán TS + RC | TS, RC thấy chuyến |
| 12 | TS | Tạo CDos từ mẫu | `CDos = DRAFT`; Customer chưa thấy |
| 13 | RC | Lập `RoutePlan` PRIMARY (+ BACKUP) | `RoutePlan = DRAFT` |
| 14 | TS | Thẩm định khả thi (RP7) | `RoutePlan = CONFIRMED`; `CDos = IN_PREPARATION`; xe `ASSIGNED` |
| 15 | CUS | Upload giấy tờ | Yêu cầu `PROVIDED` |
| 16 | TS | Duyệt giấy tờ (thử 1 lần từ chối để test nộp lại) | Yêu cầu `SATISFIED` |
| 17 | TS | `READY_FOR_SUBMISSION` → ghi nhận nộp → kết quả chấp thuận | `CDos = APPROVED` |
| 18 | LM | Gán Driver + Escort từng chặng | `Transport = READY` |
| 19 | ESC | `PRE_TRIP_CHECK` từng ngựa | Nhật ký hiện ở Tab 3 |
| 20 | DRV/ESC | Biên bản `PICKUP`: tạo → bắt đầu → hoàn tất (2 chữ ký) | `Transport = IN_TRANSIT`; RoutePlan `ACTIVE`; xe `IN_USE` |
| 21 | DRV | Gửi GPS | Bản đồ Tab 4 hiện vị trí |
| 22 | ESC | Nhật ký định kỳ; thử 1 ca `CRITICAL` | LM, RC có thông báo `URGENT` |
| 23 | DRV | Nếu có 2 Driver: biên bản `TRANSFER` giữa chặng | Chặng cũ `COMPLETED`, chặng mới `IN_TRANSIT` |
| 24 | ESC/DRV, TS | Proof BCP, proof hải quan, TS chốt | Kết quả ghi, `CDos` không đổi |
| 25 | (tùy chọn) DRV/ESC, LM | Báo một sự cố, đề xuất chi phí, LM duyệt, đóng sự cố | Customer chỉ thấy bản rút gọn nếu `HIGH`/`CRITICAL` |
| 26 | ESC | `POST_TRIP_CHECK` | Nhật ký cuối chuyến |
| 27 | DRV/ESC | Biên bản `DELIVERY`: tạo → bắt đầu → hoàn tất | `Transport = COMPLETED`; RoutePlan, TransportPlan `COMPLETED`; xe `AVAILABLE`; Customer nhận email e-POD |

---

## 9. Sau bàn giao (liền kề, ngoài phạm vi chính)

Tóm tắt để biết chuyến "kết thúc" rồi thì còn gì:

| Việc | Ai | API | Ghi chú |
| ---- | -- | --- | ------- |
| Tải e-POD PDF | CUS, LM | EP1 | Từ email hoặc trang chuyến |
| Khiếu nại | CUS gửi (CL1, CL2) trong **24 giờ** sau `DELIVERY`; LM chốt (CL5) | CL1–CL7 | `PENDING` → `APPROVED` → `RESOLVED`, hoặc `REJECTED`/`CANCELLED` |
| Xem thu chi chuyến | LM | FS1–FS3 | `FinancialReport`; gợi ý dòng phí, đối soát |
| Quyết toán | LM lập, CUS trả | IV1 → IV2 → IV7 → IV11/IV8 | `FINAL` = báo giá + chi phí khẩn cấp đã duyệt − cọc đã thu |
| Phát sinh sau quyết toán | LM | | `SUPPLEMENTARY` |
| Bồi thường | LM | | `CREDIT_NOTE`, chỉ khi `FINAL` đã `PAID` |
| Báo cáo quản trị | LM | RA1–RA4 | Đúng giờ, sự cố + khiếu nại, thời gian vận chuyển; xuất XLSX/PDF |
| Kho lưu trữ + gói kiểm toán | LM (xem bản đầy đủ), CUS (bản rút gọn) | AU1–AU4 | Xuất ZIP/PDF chạy nền, link tải hết hạn sau 24 giờ |

---

## Những chỗ dễ vướng khi test

1. **Ngày khởi hành phải cách hôm nay 3 tuần–2 tháng.** Không thể tạo Booking đi "ngày mai". Các mốc thực tế (khởi hành, đến, ký biên bản) là giờ hệ thống lúc bấm, không phụ thuộc ngày dự kiến.
2. **Sửa Booking phải chuyển `DRAFT` trước** [BE thực tế].
3. **Tạo `TransportPlan` trước khi cọc được trả.** Nếu quên, plan không bao giờ `APPROVED` và toàn bộ GĐ 3 bị chặn.
4. **Customer chưa thấy hồ sơ cho tới khi TS thẩm định khả thi (RP7).** Nếu Customer báo không thấy chỗ upload, kiểm `CDos` đã `IN_PREPARATION` chưa.
5. **Tạo CDos (D2) phải trước RP7.**
6. **Quy tắc lộ trình hay gây lỗi:** chặng dài thiếu điểm dừng 45 phút; hành trình trên 24 giờ thiếu điểm nghỉ 24 giờ; chuyến quốc tế thiếu điểm biên giới/sân bay/cảng; xe không đủ sức chứa.
7. **`Transport = READY` tự động** khi đủ người, nên nếu gán thiếu một chặng thì chuyến vẫn ở `PLANNING` và không tạo được biên bản `PICKUP`.
8. **Hai Driver trên hai chặng liền kề mới tạo được `TRANSFER`.** Cùng một Driver thì BE từ chối; dùng HO7 hoặc GPS thay.
9. **Bán kính 500 m** khi hoàn tất biên bản. Test trên máy tính không có GPS thật thì cần cấu hình dev tắt kiểm tra (`Tracking__EnforceHandoverRadius=false`) hoặc gửi đúng tọa độ điểm bàn giao.
10. **Biên bản và nhật ký sức khỏe bất biến.** Sai thì không sửa được; với biên bản chỉ hủy được khi chưa `COMPLETED` (và chỉ LM/RC).
11. **Hóa đơn nháp `QUOTATION` (1–9 ngựa) / `DEPOSIT` / `FINAL`: không gửi `items`.** FE gửi lại `items` khi sửa nháp sẽ nhận `422 INVOICE_ITEMS_GENERATED` (lỗi phía FE đang ghi nhận).
12. **Thanh toán online chỉ ghi nhận khi SePay gọi IPN về đúng môi trường.** IPN URL trên SePay phải trỏ cùng host với `VITE_API_URL` của FE; xem `SEPAY_IPN_FLOW.md`. Thanh toán thử nhanh có thể dùng IV8 (LM ghi nhận tay).
13. **Customer không thấy dữ liệu nội bộ:** chi phí thuê ngoài, nhân sự, biển số, ghi chú thú y, sự cố mức `LOW`/`MEDIUM`. Test góc nhìn Customer bằng tài khoản Customer thật.
14. **Hồ sơ `REJECTED` hẳn là đường cụt** (`CDos = CLOSED`). Nếu cần test lại thì phải tạo Booking mới.
15. **Hạn chế đã biết của các tính năng mới (Mục 10–14 Flow 6):** job xuất gói kiểm toán nằm trong Redis nên mất khi server khởi động lại (báo `FAILED` sau 15 phút); file xuất cần chính sách xóa tự động trên S3 (`exports/`).
