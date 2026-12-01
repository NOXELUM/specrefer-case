# Áp dụng bảng báo giá và công thức vào flow hóa đơn

> **Trạng thái:** phần BE đã code xong, chưa commit (23/10/2026). Phần FE và sửa các tài liệu nghiệp vụ chưa làm (mục 10).
> **Hướng đã chốt:** flow hóa đơn **giữ nguyên**. Công ty đã có bảng báo giá và công thức (`business/quotation.md`). Khi LM lập báo giá, hóa đơn đặt cọc và hóa đơn quyết toán, hệ thống **tự điền dòng phí theo bảng và công thức**, LM không tự gõ đơn giá nữa.
> **Đơn vị tiền:** **VND**, chỉ số nguyên (cổng SePay chỉ hỗ trợ VND).
> **Cách đọc file:** mục 1 tóm tắt cho người bận. Mục 2–4 là nghiệp vụ (flow, hai bảng, công thức). Mục 5–8 là cách làm trong hệ thống và code. Mục 12 là **bài thuyết trình** trước hội đồng.

---

## 1. Tóm tắt một trang

- **Trước:** LM tự nhập từng dòng phí và từng đơn giá cho báo giá, hóa đơn cọc, hóa đơn cuối. Mỗi LM báo một kiểu, cọc không có tỷ lệ cố định, hóa đơn cuối chỉ "trừ cọc" chứ không có công thức.
- **Sau:** hệ thống có **một bảng đơn giá** (9 dòng phí) và **một công thức**. LM chỉ chọn booking và (tùy chọn) số ngày hành trình. Hệ thống tự tính:
  1. `QUOTATION` (báo giá): 9 dòng phí theo số ngựa và số ngày, cộng VAT 20%, kèm ghi chú "có thể phát sinh chi phí trong chuyến đi".
  2. `DEPOSIT` (đặt cọc): **40%** subtotal của báo giá, cộng VAT.
  3. `FINAL` (quyết toán): báo giá + các chi phí phát sinh đã được duyệt − tiền cọc đã thu.
- **Flow không đổi:** booking được duyệt → báo giá → cọc → khách trả → chuyến đi → quyết toán.
- **Công thức một dòng:** `số tiền còn lại = (báo giá + phát sinh đã duyệt) × 1,2 − cọc đã thu`.
- **Việc của LM giảm còn:** bấm tạo, xem số, (nếu cần) đổi số ngày hoặc ghi chú, phát hành.

---

## 2. Flow chốt, từ đầu đến cuối

### 2.1. Sơ đồ

```
Khách tạo booking → gửi duyệt → Booking APPROVED
   │
   ▼
(1) LM lập QUOTATION ◄── hệ thống điền 9 dòng phí theo số ngựa và số ngày
   │                      ghi chú: "Additional costs may arise during the trip and will
   │                      be added to the final invoice."
   │   LM phát hành → khách xem báo giá (báo giá không cần thanh toán)
   ▼
(2) LM lập DEPOSIT ◄── hệ thống: 1 dòng = 40% × subtotal báo giá, cộng VAT
   │   LM phát hành → khách nhận hóa đơn cọc
   ▼
(3) Khách trả cọc qua SePay → DEPOSIT = PAID → TransportPlan = APPROVED
   │   → gán xe, nhân sự (Phase 1) → khởi hành → chuyến đi
   ▼
(4) Dọc đường có sự cố tốn tiền (Flow 5): tạo yêu cầu chi phí khẩn cấp
   │   → LM duyệt (APPROVED + số tiền duyệt) hoặc từ chối
   ▼
(5) Transport COMPLETED
   ▼
(6) LM lập FINAL ◄── hệ thống: dòng báo giá + dòng phát sinh ĐÃ DUYỆT + dòng trừ cọc
       LM phát hành → khách trả số còn lại qua SePay → FINAL = PAID
```

### 2.2. Ai làm gì ở từng bước

| Bước | Điều kiện để làm | Người làm | Hệ thống tự làm | LM còn được nhập |
| ---- | ---------------- | --------- | --------------- | ---------------- |
| 1. `QUOTATION` | Booking `APPROVED`, transport chưa `CANCELLED`, chưa có báo giá đang mở | LM | Đếm ngựa của booking, chọn dòng xe S/M/L, tính 9 dòng, VAT | Hạn thanh toán, ghi chú, số ngày (tùy chọn) |
| 2. `DEPOSIT` | Có **báo giá đã phát hành** (chưa hủy); transport `CREATED/PLANNING/READY` | LM | 1 dòng cọc, VAT | Hạn thanh toán, ghi chú |
| 3. Khách trả cọc | Cọc đã phát hành | Khách | Cọc `PAID` → `TransportPlan` `APPROVED` | — |
| 4. Phát sinh | Chuyến đang chạy, có sự cố | Tài xế/Escort báo, LM duyệt | Lưu yêu cầu chi phí và số tiền duyệt | — |
| 5. `FINAL` | Transport `COMPLETED`, có báo giá, **không còn yêu cầu chi phí đang chờ duyệt** | LM | Lấy dòng báo giá, dòng phát sinh đã duyệt, dòng trừ cọc; VAT | Hạn thanh toán, ghi chú |

### 2.3. Hai loại hóa đơn không đổi

`SUPPLEMENTARY` (bổ sung) và `CREDIT_NOTE` (hoàn trả) vẫn **LM nhập tay** như cũ. Chúng thuộc Flow 6 và nằm ngoài phạm vi.

### 2.4. Kết quả dễ thấy

Vì `FINAL` luôn chứa trọn báo giá, số còn lại = 60% báo giá + phát sinh, **không bao giờ âm**. Tình huống "thực chi nhỏ hơn cọc" không còn.

---

## 3. Hai bảng

Hai bảng này lấy từ `business/quotation.md`. Mô tả dòng đổi sang **tiếng Anh** (hệ thống chỉ có giao diện tiếng Anh). Số tiền là VND.

### 3.1. Bảng 1: bảng đơn giá chuẩn (9 dòng phí)

`n` = số ngựa của booking, `d` = số ngày hành trình.

| STT | `item_type` | Mô tả (hiển thị trên hóa đơn) | Số lượng | Đơn giá (VND) | Ý nghĩa |
| :-: | ----------- | ----------------------------- | -------- | ------------: | ------- |
| 1 | `TRANSPORT_FEE` | Base vehicle fare, Tier S / M / L | 1 | 1,600 / 2,400 / 3,400 | Cước xe cơ bản, tính một lần cho cả chuyến, theo dòng xe |
| 2 | `TRANSPORT_FEE` | Load and compartment surcharge | `n` | 120 | Phụ phí khoang và tải trọng, mỗi ngựa |
| 3 | `HORSE_SERVICE_FEE` | Feed and electrolyte water | `n × d` | 35 | Cỏ, cám, nước điện giải, mỗi ngựa mỗi ngày |
| 4 | `HORSE_SERVICE_FEE` | Veterinary care and sterile bedding | `n` | 110 | Chăm sóc y tế, đệm rơm vô trùng, mỗi ngựa |
| 5 | `HANDLING_FEE` | Hydraulic lift handling and e-POD | `n` | 50 | Dắt ngựa lên xuống cầu nâng, lập biên bản hai đầu |
| 6 | `HANDLING_FEE` | Vehicle biosecurity disinfection | 1 | 150 | Khử trùng xe, một lần cho cả chuyến |
| 7 | `COMPLIANCE_FEE` | TRACES-NT and customs filing | 1 | 250 | Hồ sơ kiểm dịch và hải quan, một bộ |
| 8 | `COMPLIANCE_FEE` | Clinical exam and microchip check at BCP | `n` | 90 | Khám lâm sàng và kiểm tra vi mạch tại trạm biên giới |
| 9 | `OTHER` | Equine transit liability insurance | `n` | 80 | Bảo hiểm trách nhiệm vận chuyển, mỗi ngựa |

Dòng xe theo số ngựa:

| Dòng xe | Số ngựa | Cước cơ bản |
| ------- | :-----: | ----------: |
| **S** | 1–3 | 1,600 |
| **M** | 4–6 | 2,400 |
| **L** | 7–9 | 3,400 |

Ghi chú:

- **Không có dòng `EMERGENCY_COST` trong báo giá.** `quotation.md` để đơn giá 0, nhưng hệ thống không cho dòng đơn giá 0. Phát sinh chỉ xuất hiện ở `FINAL`, và chỉ khi có yêu cầu chi phí được duyệt.
- Mô tả không ghi "Eurotunnel" như bản gốc, vì chuyến nội địa không dùng hầm. Mọi tuyến dùng cùng một bảng.
- 1 ngựa tính theo dòng S với số ngựa thật. Booking cho phép đặt từ 1 ngựa nhưng bảng gốc bắt đầu từ 2.

### 3.2. Bảng 2: bảng tra nhanh 2–9 ngựa (hành trình mẫu 2 ngày)

Đây là bảng kết quả của công thức, để kiểm tra bằng mắt. Cột cọc và còn lại đã **làm tròn số nguyên VND** (file gốc ghi số lẻ như 2,342.40, không dùng được với VND).

| Số ngựa | Dòng xe | `TRANSPORT_FEE` | `HORSE_SERVICE_FEE` | `HANDLING_FEE` | `COMPLIANCE_FEE` + `OTHER` | Subtotal | VAT 20% | Grand Total | `DEPOSIT` 40% | Còn lại ở `FINAL` |
| :-----: | :-----: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2 | S | 1,840 | 360 | 250 | 590 | **3,040** | 608 | **3,648** | **1,459** | 2,189 |
| 3 | S | 1,960 | 540 | 300 | 760 | **3,560** | 712 | **4,272** | **1,709** | 2,563 |
| 4 | M | 2,880 | 720 | 350 | 930 | **4,880** | 976 | **5,856** | **2,342** | 3,514 |
| 5 | M | 3,000 | 900 | 400 | 1,100 | **5,400** | 1,080 | **6,480** | **2,592** | 3,888 |
| 6 | M | 3,120 | 1,080 | 450 | 1,270 | **5,920** | 1,184 | **7,104** | **2,842** | 4,262 |
| 7 | L | 4,240 | 1,260 | 500 | 1,440 | **7,440** | 1,488 | **8,928** | **3,571** | 5,357 |
| 8 | L | 4,360 | 1,440 | 550 | 1,610 | **7,960** | 1,592 | **9,552** | **3,821** | 5,731 |
| 9 | L | 4,480 | 1,620 | 600 | 1,780 | **8,480** | 1,696 | **10,176** | **4,070** | 6,106 |

Quy mô càng lớn thì bình quân mỗi con càng rẻ (2 ngựa: 1,824/con; 9 ngựa: 1,131/con), vì cước xe và các khoản "một lần" được chia đều.

Bảng này **chính là bộ test của code**: test chạy lại cả 8 dòng và so từng số.

---

## 4. Công thức tính

### 4.1. Đầu vào và bốn bước

**Đầu vào:** số ngựa `n` (đếm từ booking), số ngày hành trình `d`.

**Số ngày `d`** lấy theo thứ tự:
1. LM nhập (1–60 ngày) nếu có;
2. không có thì lấy **ngày đến − ngày đi + 1** từ booking, nếu booking có ngày đến (giới hạn 1–60);
3. không có nữa thì dùng mặc định **2 ngày**.

Số ngày **chỉ ảnh hưởng một dòng**: tiền ăn và nước điện giải (`n × d × 35`).

**Bước 1. Chọn dòng xe:** `n ≤ 3` → S, `4–6` → M, `7–9` → L. Từ 10 ngựa trở lên không có dòng xe (xem 4.4).

**Bước 2. Dựng 9 dòng:** theo bảng 3.1. Mỗi dòng: `thành tiền = số lượng × đơn giá`.

**Bước 3. Tính tổng:**

```
subtotal   = Σ thành tiền các dòng
VAT        = làm tròn nửa lên (subtotal × 20%)
grandTotal = subtotal + VAT
```

**Bước 4. Cọc và quyết toán:**

```
DEPOSIT:   dòng cọc  = làm tròn nửa lên (subtotal báo giá × 40%)   ← trước thuế
           VAT       = làm tròn nửa lên (dòng cọc × 20%)
           tổng cọc  = dòng cọc + VAT

FINAL:     subtotal  = subtotal báo giá + Σ phát sinh đã duyệt
           VAT       = làm tròn nửa lên (subtotal × 20%)
           còn lại   = subtotal + VAT − Σ tổng các hóa đơn cọc đã thu
```

### 4.2. Vì sao tính cọc trên subtotal (trước thuế)

Hóa đơn cọc là một hóa đơn thật nên hệ thống tự cộng VAT lên nó. Nếu ghi dòng cọc bằng 40% của **grand total** (đã có VAT) thì VAT bị cộng **hai lần**. Tính trên subtotal rồi để hóa đơn cọc tự cộng VAT thì ra đúng bằng 40% grand total (đã kiểm cả 8 dòng bảng 3.2, không lệch đồng nào).

`FINAL` trừ **đúng số tiền của hóa đơn cọc đã thu** (không tính lại 40%), nên dù làm tròn thế nào cũng không lệch.

### 4.3. Ví dụ từng bước

**Ví dụ A. 4 ngựa, 2 ngày (dòng M)**

| STT | Dòng | Số lượng | Đơn giá | Thành tiền |
| :-: | ---- | -------: | ------: | ---------: |
| 1 | Base vehicle fare, Tier M | 1 | 2,400 | 2,400 |
| 2 | Load and compartment surcharge | 4 | 120 | 480 |
| 3 | Feed and electrolyte water | 8 (= 4 × 2) | 35 | 280 |
| 4 | Veterinary care and sterile bedding | 4 | 110 | 440 |
| 5 | Hydraulic lift handling and e-POD | 4 | 50 | 200 |
| 6 | Vehicle biosecurity disinfection | 1 | 150 | 150 |
| 7 | TRACES-NT and customs filing | 1 | 250 | 250 |
| 8 | Clinical exam and microchip check at BCP | 4 | 90 | 360 |
| 9 | Equine transit liability insurance | 4 | 80 | 320 |
| | **Subtotal** | | | **4,880** |

- Báo giá: subtotal 4,880 + VAT 976 = **5,856**.
- Cọc: dòng cọc = 4,880 × 40% = **1,952**; VAT = 390,4 → **390**; **khách trả cọc 2,342**.
- Nếu không phát sinh: `FINAL` subtotal 4,880, VAT 976, tổng 5,856, trừ cọc 2,342 → **còn lại 3,514**.

**Ví dụ B. Cùng booking, có một khoản phát sinh đã duyệt 500**

- `FINAL` subtotal = 4,880 + 500 = **5,380**; VAT = **1,076**; tổng = **6,456**.
- Trừ cọc 2,342 → **còn lại 4,114**.
- Các dòng của `FINAL`: 9 dòng báo giá, 1 dòng `EMERGENCY_COST` (500, gắn mã yêu cầu chi phí), 1 dòng "Deposit deduction (INV-…)" = −2,342.

**Ví dụ C. Số ngày khác 2.** 4 ngựa, 5 ngày: dòng ăn = 4 × 5 × 35 = 700 (thay vì 280), subtotal = 4,880 + 420 = **5,300**.

**Ví dụ D. 1 ngựa, 2 ngày (dòng S):** subtotal 2,520; VAT 504; tổng 3,024; dòng cọc 1,008, VAT 202 (201,6 làm tròn lên), tổng cọc 1,210; còn lại 1,814.

### 4.4. Trường hợp đặc biệt

| Trường hợp | Xử lý |
| ---------- | ----- |
| Từ **10 ngựa** trở lên (hoặc 0 ngựa) | Công thức từ chối (`HORSE_COUNT_UNSUPPORTED`). LM **nhập tay các dòng báo giá**, bắt buộc ghi lý do vào ghi chú. Cọc và hóa đơn cuối vẫn tự tính từ báo giá đó |
| Còn yêu cầu chi phí khẩn cấp **đang chờ duyệt** | Không lập được `FINAL` (`PENDING_EMERGENCY_COSTS`). LM duyệt hoặc từ chối hết rồi lập |
| Yêu cầu chi phí bị từ chối/hủy | Không đưa vào `FINAL` |
| Chưa có báo giá đã phát hành | Không lập được `DEPOSIT` và `FINAL` (`QUOTATION_REQUIRED`) |
| Hủy `FINAL` rồi lập lại | Các khoản phát sinh được nhả ra và tính lại vào hóa đơn mới |
| Đổi giá trong cấu hình | Chỉ ảnh hưởng báo giá lập **sau đó**. Hóa đơn đã lập giữ đơn giá đã lưu |

---

## 5. Quy tắc đã chốt

| Mã | Nội dung | Ghi chú |
| -- | -------- | ------- |
| A | Tiền tệ **VND**, số nguyên | Hank chốt (SePay) |
| B | Số ngày: LM nhập → từ ngày đi/đến của booking → mặc định 2; giới hạn 1–60; cuối chuyến **không tính lại** | Khi code, **ưu tiên giá trị LM nhập** hơn ngày của booking |
| C | 1 ngựa tính dòng S; từ 10 ngựa nhập tay (mục 4.4) | |
| D | Mô tả dòng dùng chữ chung, tiếng Anh, không ghi Eurotunnel | BA xác nhận có chuyến nội địa không dùng hầm |
| E | VAT 20% tính trên **toàn bộ** subtotal của `FINAL`, gồm cả phát sinh | BR-058 |
| F | Chính sách hủy sau cọc (khấu trừ 50% hoặc 100%) **ngoài phạm vi** | Hiểu theo nghĩa hoàn một phần sẽ trái BR-056 (cọc không hoàn bằng tiền mặt). Chờ BA |
| G | Tỷ lệ cọc **40%**, cấu hình trong khoảng 30–50% | `quotation.md` |
| H | `DEPOSIT` và `FINAL` **bắt buộc có báo giá đã phát hành** | Đổi hành vi cũ (trước đây lập cọc được khi chưa có báo giá) |
| I | `QUOTATION`, `DEPOSIT`, `FINAL` **khóa dòng phí**: gửi `items` thì bị `422 INVOICE_ITEMS_GENERATED` | Ngoại lệ: báo giá ≥ 10 ngựa |
| J | `FINAL` bị chặn khi còn yêu cầu chi phí `PENDING` | |
| K | Giá và tỷ lệ cọc nằm trong **cấu hình**, kiểm khi khởi động | Mặc định đúng bảng |
| L | Mô tả dòng viết tiếng Anh | |
| M | Số ngày 1–60 | |
| N | Khi phát hành `DEPOSIT`/`FINAL`, hệ thống **tính lại** từ báo giá và phát sinh hiện tại; lệch với bản nháp thì từ chối (`INVOICE_SOURCE_CHANGED`) | Mới thêm khi code |
| O | Hủy `FINAL` thì nhả liên kết yêu cầu chi phí | Mới thêm khi code (liên kết là duy nhất, không nhả thì không lập lại được) |

Điểm **cần BA hoặc Hank xác nhận** (đang dùng mặc định): D, F, H, I, J, N. Và một điểm lớn: các con số trong `quotation.md` (ví dụ cước xe 1,600) khi hiểu là **VND** thì rất nhỏ (khoảng 0,06 USD). Nếu thực tế là nghìn hay triệu đồng, chỉ cần **đổi giá trong cấu hình** (mục 6.4), công thức và code không đổi.

---

## 6. Áp dụng trong hệ thống (API và hành vi)

Không đổi route, chỉ **mở rộng**.

### 6.1. Các API

| API | Hành vi mới |
| --- | ----------- |
| `GET /api/v1/bookings/{id}/invoices/suggestion?type=&transitDays=` (chỉ LM) | Với `QUOTATION`, `DEPOSIT`, `FINAL`: trả **dòng phí đầy đủ**. Thêm `pricing { version, horseCount, transitDays, vehicleTier, depositRatePercent, taxRatePercent }` và cờ `isLocked`. Dòng phát sinh có `emergencyCostRequestId`. Ca ≥ 10 ngựa: `items` rỗng, `isLocked = false` (báo cho FE mở form nhập tay) |
| `POST /api/v1/bookings/{id}/invoices` | Với 3 loại trên **server tự dựng dòng**, không nhận `items`; nhận thêm `transitDays` (chỉ báo giá). `SUPPLEMENTARY`, `CREDIT_NOTE` như cũ |
| `PUT /api/v1/invoices/{id}` | Bản nháp 3 loại trên: chỉ đổi hạn thanh toán, ghi chú, `transitDays`. Mỗi lần lưu **dựng lại dòng** từ dữ liệu hiện tại (làm mới khi có phát sinh mới). Không gửi `transitDays` thì quay về số ngày theo booking hoặc mặc định |
| `POST /api/v1/invoices/{id}/issue` | `DEPOSIT`, `FINAL`: tính lại và so với bản nháp (mục 6.3) |
| `POST /api/v1/invoices/{id}/cancel` | Hủy `FINAL`: nhả liên kết yêu cầu chi phí |

Ghi chú báo giá: hệ thống đặt câu *"Additional costs may arise during the trip and will be added to the final invoice."* ở đầu ghi chú, rồi đến ghi chú của LM. Nếu FE gửi lại nguyên ghi chú đã có câu này thì không bị thêm lần hai.

### 6.2. Mã lỗi mới

| HTTP | `errorCode` | Khi nào |
| ---- | ----------- | ------- |
| 422 | `HORSE_COUNT_UNSUPPORTED` | Booking có 0 hoặc từ 10 ngựa mà không gửi dòng nhập tay |
| 422 | `INVOICE_ITEMS_GENERATED` | Gửi `items` cho `QUOTATION` (1–9 ngựa), `DEPOSIT`, `FINAL` |
| 409 | `QUOTATION_REQUIRED` | Lập hoặc phát hành `DEPOSIT`/`FINAL` khi không có báo giá đã phát hành |
| 422 | `PENDING_EMERGENCY_COSTS` | Lập hoặc phát hành `FINAL` khi còn yêu cầu chi phí `PENDING` |
| 409 | `INVOICE_SOURCE_CHANGED` | Phát hành `DEPOSIT`/`FINAL` khi báo giá hoặc phát sinh đã đổi so với bản nháp (mở nháp, lưu lại, phát hành lại) |
| 400 | `VALIDATION_ERROR` (trường `transitDays`) | Số ngày ngoài 1–60; ca nhập tay báo giá thiếu ghi chú (trường `note`) |

### 6.3. Vì sao phát hành phải tính lại

Giữa lúc lưu nháp và lúc phát hành, dữ liệu có thể đổi: một yêu cầu chi phí vừa được duyệt, báo giá bị hủy. Nếu không tính lại, hóa đơn sẽ phát hành với số cũ. Hệ thống dựng lại các dòng, so tổng với bản nháp, lệch thì từ chối và bảo LM mở nháp, lưu lại (lưu sẽ dựng lại đúng).

### 6.4. Cấu hình

Mục `Quotation` trong `appsettings` (không khai báo thì dùng mặc định bên dưới). Hệ thống **kiểm khi khởi động**: giá phải là số dương, tỷ lệ cọc trong 30–50, số ngày mặc định trong 1–60; sai thì không chạy.

| Khóa | Mặc định |
| ---- | -------: |
| `BaseFareTierS` / `BaseFareTierM` / `BaseFareTierL` | 1600 / 2400 / 3400 |
| `LoadSurchargePerHorse` | 120 |
| `FeedPerHorseDay` | 35 |
| `VeterinaryPerHorse` | 110 |
| `HandlingPerHorse` | 50 |
| `BiosecurityFlat` | 150 |
| `ComplianceFilingFlat` | 250 |
| `ClinicalCheckPerHorse` | 90 |
| `InsurancePerHorse` | 80 |
| `DepositRatePercent` | 40 |
| `DefaultTransitDays` | 2 |

Không cần migration: `Invoice.BillingNote` và `InvoiceItem.EmergencyCostRequestId` (đã có và duy nhất) đã đủ.

---

## 7. Code

### 7.1. File

| File (trong `Pegaxus.Service/InvoiceService/`) | Việc |
| ---------------------------------------------- | ---- |
| `QuotationOptions.cs` | Đơn giá, tỷ lệ cọc, số ngày mặc định, hàm `IsValid()`. Đăng ký ở `ServiceCollectionExtensions` bằng `ValidateOnStart` |
| `QuotationCatalog.cs` | **Hàm thuần** (không đụng DB, không đọc giờ): `Tier(n)`, `Generate(giá, n, d)` trả 9 dòng, `Deposit(subtotal, tỷ lệ)` |
| `Quotation.cs` | `GenerateAsync`: đọc dữ liệu (số ngựa, ngày, báo giá đã phát hành, yêu cầu chi phí) rồi dựng dòng cho `QUOTATION`, `DEPOSIT`, `FINAL` |
| `Commands.cs` | `CreateAsync`, `UpdateAsync`, `IssueAsync`, `CancelAsync` dùng `GenerateAsync` |
| `Queries.cs` | `GetSuggestionAsync` dùng `GenerateAsync` (cùng một nguồn với tạo hóa đơn nên xem trước luôn khớp) |
| `Request.cs`, `Response.cs`, `Validator/*` | Thêm `transitDays`, `pricing`, `isLocked`, `emergencyCostRequestId` |

### 7.2. Hàm thuần (rút gọn)

```csharp
public static IReadOnlyList<Line> Generate(QuotationOptions prices, int horseCount, int transitDays)
{
    if (!Supports(horseCount)) throw new UnprocessableEntityException(..., "HORSE_COUNT_UNSUPPORTED");
    var baseFare = Tier(horseCount) switch { "S" => prices.BaseFareTierS, "M" => prices.BaseFareTierM, _ => prices.BaseFareTierL };
    return [
        new(TRANSPORT_FEE,     $"Base vehicle fare, Tier {Tier(horseCount)}", 1,                      baseFare),
        new(TRANSPORT_FEE,     "Load and compartment surcharge",              horseCount,             prices.LoadSurchargePerHorse),
        new(HORSE_SERVICE_FEE, "Feed and electrolyte water",                  horseCount * transitDays, prices.FeedPerHorseDay),
        // ... 6 dòng còn lại đúng bảng 3.1
    ];
}

// Cọc tính trên subtotal trước thuế để hóa đơn cọc tự cộng VAT đúng một lần.
public static long Deposit(long quotationSubtotal, int ratePercent) =>
    (long)decimal.Round(quotationSubtotal * ratePercent / 100m, 0, MidpointRounding.AwayFromZero);
```

### 7.3. Luồng dựng dòng (`GenerateAsync`)

```
QUOTATION : đếm BookingHorse → (có dòng nhập tay? ≥10 ngựa → đường nhập tay : 422)
            → tính số ngày → QuotationCatalog.Generate
DEPOSIT   : tìm báo giá phát hành gần nhất chưa hủy (không có → QUOTATION_REQUIRED)
            → 1 dòng OTHER = Deposit(subtotal báo giá, tỷ lệ)
FINAL     : tìm báo giá (như trên) → còn yêu cầu PENDING? → 422
            → copy dòng báo giá + mỗi yêu cầu APPROVED thành 1 dòng EMERGENCY_COST
              (số lượng 1, đơn giá = số tiền duyệt, gắn emergencyCostRequestId)
            (dòng trừ cọc do CreateAsync/UpdateAsync thêm như trước đây)
```

Các bảo vệ giữ nguyên từ code cũ: giao dịch serializable, khóa dòng, kiểm phiên bản (`LastUpdatedAt`), đơn giá số nguyên, thuế `Vnd.Tax`, kiểm `INVOICE_TOTAL_NOT_POSITIVE` khi phát hành.

Chi tiết dễ sai đã xử lý: mỗi yêu cầu chi phí chỉ lên **một** dòng hóa đơn (liên kết duy nhất); khi lưu lại nháp `FINAL`, dòng phát sinh được **giữ nguyên id** để không vi phạm tính duy nhất; hủy `FINAL` thì nhả liên kết.

### 7.4. Hành vi đổi so với trước

FE cũ gửi `items` cho báo giá, cọc, hóa đơn cuối sẽ nhận `422 INVOICE_ITEMS_GENERATED`. Vì vậy **BE và FE phải phát hành cùng lúc**. Lập cọc khi chưa có báo giá đã phát hành cũng không còn được.

---

## 8. Kiểm thử

| Nhóm | Nội dung |
| ---- | -------- |
| Hàm thuần (`QuotationCatalogTests`) | 8 dòng bảng 3.2 (subtotal, cọc, còn lại), 1 ngựa, số ngày khác 2, 0 và 10 ngựa, làm tròn cọc, kiểm cấu hình |
| Dịch vụ (`InvoiceQuotationTests`) | Báo giá từ booking; số ngày theo ngày booking và LM ghi đè; suggestion; từ chối `items`; ca 10 ngựa; số ngày ngoài khoảng; cọc cần báo giá; cọc = 40%; `FINAL` đúng ví dụ B (4,114); chặn khi còn yêu cầu `PENDING`; hủy `FINAL` nhả khoản phát sinh; phát hành từ chối khi nguồn đổi |
| Test cũ (khoảng 40 test) | Sửa theo hành vi mới: các test nhập tay chuyển sang `SUPPLEMENTARY`; test cọc và `FINAL` seed thêm báo giá; test `FINAL` viết lại theo dòng sinh tự động |
| PostgreSQL | Hai test `FINAL` (lập và sửa) chạy trên PostgreSQL thật |

**Kết quả chạy toàn bộ (23/10/2026, có tầng PostgreSQL): 2261 test, 2261 đạt, 0 lỗi.**

Chưa có: test PostgreSQL riêng cho ràng buộc duy nhất của yêu cầu chi phí (cần dựng Location và Employee thật vì PostgreSQL kiểm khóa ngoại), và test hai LM tạo báo giá cùng lúc (cơ chế serializable có sẵn từ trước).

---

## 9. Bằng chứng trong code (trước khi sửa)

| Nội dung | File |
| -------- | ---- |
| Endpoint suggestion có sẵn, chỉ LM | `InvoiceService/Queries.cs` (`GetSuggestionAsync`), `Pegaxus.API/Controllers/BookingController.Invoices.cs` |
| VAT 20%, VND nguyên, đơn giá nguyên và > 0 | `Common/Vnd.cs`, `InvoiceService/Validator/CreateRequestValidator.cs` |
| Cọc `PAID` đặt TransportPlan `APPROVED` (giữ nguyên) | `InvoiceService/Payments.cs`, `PaymentService/Service.cs` |
| Cổng SePay chỉ nhận VND | `PaymentService/Service.cs` (kiểm `receipt.Currency`) |
| Dòng hóa đơn nối yêu cầu chi phí, duy nhất | `Pegaxus.Repository/Configurations/InvoiceItemConfiguration.cs` |
| Booking cho phép từ 1 ngựa; xe chở 2–9 ngựa (BR-BOOKING-02) | `BookingService/Validations/CreateBookingRequestValidator.cs`, `VehicleService/Validator/RequestValidators.cs` |

---

## 10. Việc còn lại

| Việc | Ghi chú |
| ---- | ------- |
| **FE** | `features/invoice/types.ts`, `schemas.ts`: thêm `pricing`, `isLocked`, `emergencyCostRequestId`. `InvoiceFormDialog.tsx`: với 3 loại, hiện bảng dòng phí **chỉ đọc** từ suggestion, chỉ còn ô `transitDays` (báo giá), hạn thanh toán, ghi chú; ca `isLocked = false` mở form nhập tay. `InvoiceItemsTable.tsx`: chế độ chỉ đọc. `errors.ts`: thông báo cho các mã lỗi 6.2 |
| `business/quotation.md` | Sửa cột cọc và còn lại thành số nguyên; sửa mục 6 đang viết "LM duyệt đơn: tự động tạo QUOTATION và sinh DEPOSIT" thành "LM lập báo giá, hệ thống điền dòng"; ghi chú ca ≥ 10 ngựa |
| `business/business-rules.md` | Đưa bảng và công thức vào (hoặc tham chiếu); sửa điều kiện lập `QUOTATION` (bảng loại hóa đơn ghi booking `PENDING`, code đòi `APPROVED`); sửa BR-058; thêm cách `FINAL` tính phát sinh |
| `api-contract/flow6.md` | Suggestion mở rộng, hành vi `POST` và `PUT` mới, mã lỗi 6.2 |
| Chờ BA | Các điểm ở mục 5 (D, F, H, I, J, N) và đơn vị giá |

---

## 11. Việc lặt vặt, không ảnh hưởng flow (giữ từ bản trước)

Đã đối chiếu code ngày 22/10/2026. Sửa độc lập.

| # | Việc | Nơi | Hiện trạng đã kiểm | Hướng sửa |
| - | ---- | --- | ------------------ | --------- |
| L1 | Ô ngày dự kiến đi, đến chưa thể hiện quy tắc 3 tuần – 2 tháng | FE | Có `min/max` và báo lỗi khi gửi, **không có dòng gợi ý** | Thêm dòng gợi ý. Chốt quy tắc ngày trước (L9) |
| L2 | Hình ngựa, avatar | FE + BE | `Horse` không có cột ảnh | Thêm cột ảnh và upload |
| L3 | Lịch sử trạng thái booking phải reload mới thấy | FE | Thao tác của chính người dùng không làm mới key lịch sử | Làm mới key lịch sử sau mỗi thao tác |
| L4 | Email nhân viên seed dạng `manager@gmail.com` | BE seed | Seed dùng email Gmail cá nhân và số điện thoại thật; mật khẩu mặc định gắn cứng | Đổi sang email chung theo vai trò; đổi mật khẩu mặc định |
| L5 | Upload xong phải bấm confirm mới hiện danh sách nộp | FE | Chưa tái hiện được bằng đọc code | Tái hiện trên UI rồi sửa |
| L6 | UX booking, map, route | FE | Không kiểm được bằng đọc code | Xem trực tiếp giao diện |
| L7 | Xác định khu vực châu Âu | FE + BE | BE chỉ nhận EU-27; BR-005 chỉ ghi "khu vực Châu Âu" | Chốt phạm vi (UK, Thụy Sĩ, Na Uy) rồi sửa BE và FE |
| L8 | Một ngựa không đi tiếp được giữa đường | FE + BE | Chưa có quy tắc nghiệp vụ | BA chốt; liên quan hóa đơn vì phí theo ngựa |
| L9 | Quy tắc ngày dự kiến đi lệch tài liệu | BE + FE + BR | BR-017 (nội địa ≥ 21 ngày, quốc tế ≥ 60 ngày) khác code (21 ngày đến 2 tháng cho mọi booking) | BA chốt một quy tắc; sửa BR, code, FE |

Hướng đã bỏ: ước tính ngay lúc khách tạo booking, tự ghép RoutePlan, bảng giá có phiên bản theo quốc gia, thu cọc sau khi lập RoutePlan. Không dùng vì công ty đã có bảng báo giá cố định và giữ flow cũ.

---

## 12. Bài thuyết trình trước hội đồng

> Thời lượng khoảng 6–7 phút. Phần in nghiêng là gợi ý thao tác khi trình chiếu.

**Mở đầu**

Kính thưa hội đồng, em xin trình bày cách hệ thống của chúng em **tính báo giá, tiền đặt cọc và hóa đơn quyết toán** cho dịch vụ vận chuyển ngựa đua.

Trước hết là vấn đề. Trong vận chuyển ngựa đua, khách hàng luôn hỏi hai câu: "Chuyến này tốn bao nhiêu?" và "Nếu giữa đường phát sinh thì ai trả?". Ở phiên bản trước, nhân viên điều phối tự gõ từng dòng phí và từng đơn giá. Hai nhân viên báo cho cùng một chuyến có thể ra hai con số khác nhau. Tiền cọc không có tỷ lệ cố định. Và hóa đơn cuối cùng chỉ trừ tiền cọc chứ không có công thức. Điều đó làm khách hàng khó tin, và làm công ty khó kiểm soát.

**Giải pháp: một bảng giá, một công thức, một luồng không đổi**

Chúng em giữ nguyên luồng nghiệp vụ mà công ty đang dùng: booking được duyệt, rồi báo giá, rồi đặt cọc, khách trả cọc thì chuyến đi mới được xếp xe và nhân sự, chạy xong thì quyết toán. Điều thay đổi là **các con số không còn do người gõ nữa mà do hệ thống tính** từ một bảng đơn giá chuẩn của công ty.

*(Chiếu bảng 3.1)*

Bảng đơn giá gồm chín dòng phí, chia thành năm nhóm: cước xe, dịch vụ cho ngựa, dắt ngựa và khử trùng, thủ tục kiểm dịch, và bảo hiểm. Điều quan trọng là mỗi dòng có một **quy tắc tính số lượng** rất rõ. Cước xe tính **một lần cho cả chuyến**, và có ba hạng xe: S cho một đến ba ngựa, M cho bốn đến sáu ngựa, L cho bảy đến chín ngựa. Các khoản như phụ phí khoang, chăm sóc thú y, bảo hiểm tính **theo từng con**. Tiền ăn và nước điện giải tính **theo từng con, từng ngày**. Khử trùng xe và hồ sơ kiểm dịch tính **một lần**.

**Công thức**

*(Chiếu mục 4.1)*

Công thức chỉ có bốn bước. Một, đếm số ngựa trong booking và xác định số ngày hành trình. Hai, chọn hạng xe. Ba, dựng chín dòng phí theo bảng, rồi cộng lại thành subtotal và cộng thuế VAT hai mươi phần trăm. Bốn, tính tiền cọc và tiền quyết toán.

Em xin lấy ví dụ **bốn ngựa, hai ngày**. Bốn ngựa thuộc hạng xe M, cước cơ bản 2.400. Cộng các dòng còn lại, subtotal là **4.880**, thuế **976**, báo giá là **5.856**. Tiền cọc là bốn mươi phần trăm.

Ở đây có một chi tiết mà chúng em đã cân nhắc kỹ: cọc được tính trên subtotal **trước thuế**, tức 4.880 nhân bốn mươi phần trăm bằng 1.952, rồi hóa đơn cọc tự cộng VAT, thành **2.342**. Nếu lấy bốn mươi phần trăm của 5.856 để làm dòng cọc thì hệ thống sẽ cộng VAT thêm một lần nữa và khách bị tính thuế hai lần. Chúng em đã kiểm cả tám dòng của bảng hai đến chín ngựa, cách tính này luôn cho đúng số bốn mươi phần trăm tổng tiền, không lệch một đồng.

**Phát sinh dọc đường**

*(Chiếu ví dụ B)*

Điểm tinh tế nhất là khoản phát sinh. Báo giá không cố đoán trước chi phí khẩn cấp, mà **cảnh báo rõ ràng** rằng có thể phát sinh. Khi giữa đường xe hỏng cần kéo, tài xế tạo một yêu cầu chi phí, quản lý duyệt số tiền. Đến lúc quyết toán, hóa đơn cuối gồm **báo giá cộng các khoản phát sinh đã duyệt, trừ tiền cọc đã thu**. Ví dụ phát sinh 500: subtotal 5.380, thuế 1.076, tổng 6.456, trừ cọc 2.342, khách còn phải trả **4.114**. Mỗi khoản phát sinh chỉ lên hóa đơn **đúng một lần**, và nếu còn khoản đang chờ duyệt thì hệ thống **không cho lập hóa đơn cuối**, để tránh quyết toán thiếu.

**Vì sao thiết kế như vậy**

Thứ nhất, **nhất quán**: cùng một booking thì ai lập cũng ra cùng một con số. Thứ hai, **minh bạch**: khách thấy từng dòng và hiểu vì sao có số đó. Thứ ba, **an toàn tiền bạc**: tất cả là số nguyên đồng Việt Nam, vì cổng thanh toán SePay chỉ nhận VND; phần làm tròn được kiểm bằng bộ test chạy lại đúng tám dòng của bảng. Thứ tư, **linh hoạt**: giá và tỷ lệ cọc nằm trong cấu hình, đổi giá không cần sửa code, và hóa đơn đã lập không bị đổi theo.

**Các trường hợp biên**

Chúng em cũng tính đến ngoại lệ. Nếu booking có từ mười ngựa trở lên, vượt khỏi bảng, hệ thống từ chối tự tính và cho nhân viên nhập tay báo giá kèm lý do. Nếu báo giá chưa phát hành, hệ thống không cho lập cọc. Và khi phát hành hóa đơn, hệ thống **tính lại một lần nữa** để chắc chắn số liệu chưa bị thay đổi từ lúc soạn nháp.

**Kết quả**

Phần phía máy chủ đã hoàn tất, có kiểm thử tự động cho toàn bộ công thức và các luồng chính, và đã chạy cùng toàn bộ bộ kiểm thử của hệ thống. Phần giao diện sẽ chuyển các ô nhập giá thành bảng chỉ đọc, nhân viên chỉ còn chọn số ngày và ghi chú.

Điều chúng em mong hội đồng góp ý là hai điểm: chính sách hủy sau khi đã đặt cọc, và đơn vị của các đơn giá trong bảng. Chúng em xin cảm ơn hội đồng.

**Câu hỏi có thể gặp**

| Câu hỏi | Trả lời ngắn |
| ------- | ------------ |
| Nếu giá thay đổi thì hóa đơn cũ có đổi theo không? | Không. Hóa đơn lưu đơn giá tại thời điểm lập; chỉ báo giá lập sau mới dùng giá mới |
| Tại sao cọc 40%? | Theo bảng báo giá của công ty; cấu hình được từ 30% đến 50% |
| Khách hủy sau khi cọc thì sao? | Cọc không hoàn bằng tiền mặt (BR-056). Chính sách khấu trừ 50% hay 100% còn chờ bộ phận nghiệp vụ chốt, chưa nằm trong phạm vi lần này |
| Nhân viên có sửa được giá không? | Không với báo giá, cọc và hóa đơn cuối. Chỉ hai loại hóa đơn bổ sung và hoàn trả vẫn nhập tay |
| Có thể làm tròn lệch không? | Không. Cọc tính trước thuế, hóa đơn cuối trừ đúng số cọc đã thu; có test tám dòng đối chiếu |
| Phát sinh xảy ra sau khi lập hóa đơn cuối thì sao? | Hóa đơn cuối chỉ lập khi hết khoản chờ duyệt. Nếu duyệt thêm lúc đang nháp, hệ thống chặn phát hành và yêu cầu lưu lại để tính lại |
