# Các job chạy ngầm của hệ thống Pegaxus (Backend)

> **Cập nhật:** 23/10/2026. Mô tả đúng code BE hiện tại (`pegaxus-be`). Job quá hạn hóa đơn (mục 6) nằm ở nhánh `fix/219-align-invoice-with-flow6-contract`, chưa gộp vào nhánh chính tại thời điểm viết.
>
> **Phạm vi:** mọi tác vụ BE tự chạy theo thời gian, không do người dùng bấm. Hiện có **4 job**, đều là `BackgroundService` nằm trong cùng tiến trình với API.
>
> **Không nằm trong tài liệu này:** webhook SePay (do SePay gọi vào, xem `SEPAY_IPN_FLOW.md`), cách gửi email (xem `EMAIL_SYSTEM.md`), SignalR (xem `SIGNALR_NOTIFICATION.md`). Các tài liệu đó chỉ được nhắc khi job dùng chúng.

## Mục lục

1. [Tổng quan 4 job](#1-tổng-quan-4-job)
2. [Cơ chế chung của mọi job](#2-cơ-chế-chung-của-mọi-job)
3. [Job 1: Hàng đợi gửi thư và thông báo realtime (Outbox)](#3-job-1-hàng-đợi-gửi-thư-và-thông-báo-realtime-outbox)
4. [Job 2: Hết thời gian giữ xe do sự cố (Incident hold)](#4-job-2-hết-thời-gian-giữ-xe-do-sự-cố-incident-hold)
5. [Job 3: Nhắc nộp giấy tờ còn thiếu (Missing document reminder)](#5-job-3-nhắc-nộp-giấy-tờ-còn-thiếu-missing-document-reminder)
6. [Job 4: Chuyển hóa đơn quá hạn (Invoice overdue)](#6-job-4-chuyển-hóa-đơn-quá-hạn-invoice-overdue)
7. [Các việc tự chạy nhưng không phải job](#7-các-việc-tự-chạy-nhưng-không-phải-job)
8. [Quan hệ giữa các job](#8-quan-hệ-giữa-các-job)
9. [Chẩn đoán sự cố](#9-chẩn-đoán-sự-cố)
10. [Thêm một job mới](#10-thêm-một-job-mới)
11. [Ghi chú và giới hạn hiện tại](#11-ghi-chú-và-giới-hạn-hiện-tại)

---

## 1. Tổng quan 4 job

| # | Job (class) | Chu kỳ | Làm gì | Tối đa mỗi lượt | Ghi dấu vết ở đâu |
|---|---|---|---|---|---|
| 1 | `TransactionalOutboxWorker` | **1 giây** | Gửi email và đẩy thông báo SignalR đã xếp hàng trong bảng `OutboxMessage` | 20 tin | `OutboxMessage.status`, `attempts`, `last_error` |
| 2 | `IncidentHoldExpiryWorker` | **1 phút** | Khi thời gian giữ xe do sự cố đã hết mà chưa có quyết định, báo nhân viên chọn tuyến tiếp theo | 100 lệnh giữ | Bản ghi `Notification` đánh dấu `IncidentHoldExpired` |
| 3 | `MissingDocumentReminderWorker` | **1 phút** | Tạo nhắc nộp giấy tờ thiếu mỗi ngày cho khách, và gửi email nhắc (kể cả thử lại) | 100 hồ sơ mới, 100 thư gửi | Bảng `MissingDocumentReminder` |
| 4 | `InvoiceOverdueWorker` | **1 giờ** | Chuyển hóa đơn đã phát hành mà quá hạn thanh toán sang `OVERDUE`, báo khách và LM | 100 hóa đơn | `InvoiceStatusHistory` loại `MARK_OVERDUE` |

Vị trí code:

| Job | File worker (`Pegaxus.API/Services/`) | Logic nghiệp vụ |
|---|---|---|
| 1 | `TransactionalOutboxWorker.cs` | Nằm ngay trong worker; ghi hàng đợi bằng `Pegaxus.Service/OutboxService/OutboxMessageTypes.cs` (`OutboxQueue`) |
| 2 | `IncidentHoldExpiryWorker.cs` | `Pegaxus.Service/IncidentService/Holds.cs` (`QueueExpiredHoldsAsync`) |
| 3 | `MissingDocumentReminderWorker.cs` | `Pegaxus.Service/ComplianceDossierService/MissingDocuments.cs` |
| 4 | `InvoiceOverdueWorker.cs` | `Pegaxus.Service/InvoiceService/Overdue.cs` (`MarkOverdueAsync`) |

Cách đăng ký: job 1 và 3 ở `ServiceCollectionExtensions.cs` (hai module `AddMessagingModule`, `AddComplianceModule`), job 4 ở module hóa đơn trong cùng file, job 2 ở `Program.cs` (`AddHostedService`).

---

## 2. Cơ chế chung của mọi job

Cả 4 job viết theo cùng một khuôn:

```csharp
using var timer = new PeriodicTimer(<chu kỳ>);
do
{
    try
    {
        await using var scope = scopes.CreateAsyncScope();     // mỗi lượt có một scope DI và một DbContext mới
        // gọi service làm việc
    }
    catch (OperationCanceledException) when (stoppingToken.IsCancellationRequested) { return; }   // đang tắt ứng dụng
    catch (Exception error) { logger.LogError(error, "... next cycle will retry."); }           // lỗi: ghi log, lượt sau thử lại
} while (await timer.WaitForNextTickAsync(stoppingToken));
```

| Quy tắc | Ý nghĩa |
|---|---|
| **Chạy ngay khi khởi động** | Lượt đầu chạy ngay khi ứng dụng lên, rồi mới chờ chu kỳ. Nhờ vậy sau khi deploy hoặc sau một thời gian ngừng, việc tồn đọng được xử lý ngay |
| **Một lượt lỗi không giết job** | Mọi exception (trừ khi đang tắt app) bị bắt, ghi log, và lượt kế tiếp chạy bình thường |
| **Scope riêng mỗi lượt** | `AppDbContext` được tạo mới mỗi lượt, không giữ trạng thái giữa các lượt |
| **Thời gian là UTC** | Mọi so sánh thời gian dùng giờ UTC lưu trong DB (cột `timestamp without time zone`) |
| **Có thể lặp lại an toàn (idempotent)** | Chạy hai lần liên tiếp không làm việc hai lần: mỗi job tự loại bản ghi đã xử lý (đổi trạng thái, ghi dấu đã xử lý, hoặc có cột "đã gửi lúc") |
| **An toàn khi chạy nhiều bản ứng dụng** | Mỗi bản ghi được xử lý trong transaction `Serializable` kèm khóa dòng (job 2, 3, 4) hoặc được giành quyền bằng một câu `UPDATE` nguyên tử (job 1). Hai bản không xử lý trùng cùng một bản ghi |
| **Không có công tắc tắt từng job** | Tất cả đều tự chạy khi ứng dụng khởi động. Muốn ngừng một job phải bỏ dòng đăng ký (`AddHostedService`) và deploy lại |
| **Test không chạy job** | Các test dựng dịch vụ trực tiếp và gọi hàm nghiệp vụ, không khởi động worker |

Hai điểm vận hành cần nhớ:

- Job chạy **trong tiến trình API**. Nếu môi trường tắt máy khi không có truy cập (ví dụ gói miễn phí tự ngủ), job **dừng theo**; khi máy dậy lại, lượt đầu chạy ngay và xử lý phần tồn đọng. Việc tồn đọng có thể bị trễ đúng bằng thời gian ngủ.
- Log của job là log của ứng dụng (mức lỗi: `LogError`). Muốn xem phải mở log của dịch vụ API.

---

## 3. Job 1: Hàng đợi gửi thư và thông báo realtime (Outbox)

**Tên:** `TransactionalOutboxWorker` · **Chu kỳ:** 1 giây · **Mỗi lượt:** tối đa 20 tin.

### 3.1. Vì sao có job này

Khi nghiệp vụ cần gửi email hoặc đẩy thông báo SignalR (ví dụ "đã xác nhận thanh toán"), nó **không gửi ngay** trong lúc đang xử lý. Nó ghi một dòng vào bảng `OutboxMessage` **trong cùng transaction** với thay đổi dữ liệu. Job này lấy các dòng đó ra gửi sau. Lợi ích:

- Nếu transaction bị hủy thì thư và thông báo cũng không tồn tại, không có chuyện gửi thư báo "đã thanh toán" cho giao dịch chưa lưu.
- Nếu gửi lỗi (nhà cung cấp mail chập chờn) thì thử lại được, không làm hỏng nghiệp vụ chính.

Đây là hạ tầng dùng chung: hầu hết email và thông báo realtime của hệ thống đi qua đây (hóa đơn, thanh toán, sự cố, bàn giao, …). Riêng email nhắc giấy tờ thiếu **không** đi qua outbox (xem mục 5).

### 3.2. Loại tin trong hàng đợi

| `message_type` | Việc job làm | Dịch vụ dùng |
|---|---|---|
| `EMAIL` | Gửi một email (`to`, `subject`, `body`) | `IMailService.SendMail` (Brevo qua HTTP, hết hạn 15 giây) |
| `SIGNALR_ACCOUNT` | Đẩy một thông báo realtime tới một tài khoản | `INotificationRealtimeService.SendToAccountAsync` |

Loại tin lạ làm tin đó thất bại (`Unsupported outbox message type`).

### 3.3. Vòng đời của một tin

```text
nghiệp vụ ghi vào OutboxMessage:  status = PENDING, available_at = now
        │
        ▼  job giành quyền bằng UPDATE nguyên tử
   PROCESSING (locked_at = now)
        │
   ┌────┴─────────────┐
   ▼ gửi thành công   ▼ gửi lỗi
PROCESSED          attempts + 1
(processed_at)         │
                       ├─ attempts < 8 → FAILED, available_at = now + chờ (xem bảng dưới)
                       └─ attempts ≥ 8 → DEAD (hết thử, KHÔNG tự gửi lại nữa)
```

| Trạng thái | Ý nghĩa | Job có lấy lại không |
|---|---|---|
| `PENDING` | Mới xếp hàng | Có, khi `available_at <= now` |
| `PROCESSING` | Đang có một lượt xử lý giữ | Chỉ khi **bị kẹt hơn 10 phút** (`locked_at` quá 10 phút trước, ví dụ app sập giữa chừng) |
| `FAILED` | Đã lỗi ít nhất một lần, đang chờ thử lại | Có, khi `available_at <= now` |
| `PROCESSED` | Đã gửi xong | Không |
| `DEAD` | Đã lỗi 8 lần | **Không**, cần người xử lý (mục 3.6) |

### 3.4. Chờ giữa các lần thử lại

Sau mỗi lần lỗi, `attempts` tăng 1 và `available_at = now + min(300 giây, 2^attempts × 5 giây)`:

| Lần lỗi thứ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Chờ tới lần thử sau | 10 giây | 20 giây | 40 giây | 80 giây | 160 giây | 300 giây | 300 giây | **DEAD** |

Tổng thời gian thử khoảng 15 phút, sau đó tin thành `DEAD`. Nội dung lỗi (tối đa 4000 ký tự) lưu ở `last_error`.

### 3.5. Chọn tin để xử lý mỗi lượt

1. Lấy tối đa **20** tin đủ điều kiện, sắp theo `created_at` rồi `outbox_message_id` (cũ trước).
2. Với từng tin, chạy `UPDATE ... SET status='PROCESSING', locked_at=now` **kèm điều kiện đủ điều kiện**; chỉ khi cập nhật đúng 1 dòng thì tin thuộc về lượt này. Hai bản ứng dụng chạy cùng lúc không bao giờ cùng giành được một tin.
3. Xử lý lần lượt từng tin đã giành. Mỗi tin dùng một scope và một `DbContext` riêng, nên một tin lỗi không ảnh hưởng tin khác.

Hệ quả: tối đa khoảng 20 tin mỗi giây. Nếu có hàng nghìn tin cùng lúc (ví dụ gửi hàng loạt), hết mất vài phút.

### 3.6. Xử lý tin `DEAD` hoặc kẹt

Xem tình trạng hàng đợi:

```sql
SELECT status, count(*) FROM "OutboxMessage" GROUP BY status;

SELECT outbox_message_id, message_type, attempts, last_error, created_at
FROM "OutboxMessage" WHERE status = 'DEAD' ORDER BY created_at DESC LIMIT 20;
```

Cho gửi lại một tin `DEAD` sau khi đã sửa nguyên nhân (ví dụ khóa API mail):

```sql
UPDATE "OutboxMessage"
SET status = 'PENDING', attempts = 0, available_at = (now() AT TIME ZONE 'utc'), last_error = NULL
WHERE outbox_message_id = '<id>' AND status = 'DEAD';
```

> Các câu SQL trong tài liệu này là mẫu theo tên bảng và cột trong code; hãy chạy thử trên DB dev trước khi dùng trên môi trường thật.

### 3.7. Khi chạy không có PostgreSQL (test)

`OutboxQueue.IsEnabled` chỉ bật khi DB là quan hệ (PostgreSQL). Với DB trong bộ nhớ (test), thông báo được đẩy thẳng thay vì qua hàng đợi. Chính vì vậy các test dùng InMemory không thấy dòng `SIGNALR_ACCOUNT` trong `OutboxMessage`, còn dòng `EMAIL` thì vẫn có.

---

## 4. Job 2: Hết thời gian giữ xe do sự cố (Incident hold)

**Tên:** `IncidentHoldExpiryWorker` · **Chu kỳ:** 1 phút · **Mỗi lượt:** tối đa 100 lệnh giữ.

### 4.1. Bối cảnh nghiệp vụ

Khi xảy ra sự cố giữa đường, Logistics Manager có thể ra lệnh **giữ xe** (hold) tại điểm dừng an toàn trong **15 đến 240 phút** để chờ quyết định tuyến thay thế. Lệnh giữ được lưu dưới dạng một `Notification` loại `ROUTE`, `ReferenceType = IncidentHold`, có `ExpiresAt` = lúc hết giữ. Đội xe phải theo dõi sức khỏe ngựa theo chu kỳ trong thời gian giữ.

Job này lo trường hợp **hết giờ giữ mà vẫn chưa ai quyết định**: nó nhắc nhân viên chọn tuyến.

### 4.2. Điều kiện để một lệnh giữ bị xử lý

Một lệnh giữ được chọn khi **đủ cả 5 điều kiện**:

1. `ExpiresAt <= now` (đã hết giờ giữ).
2. Sự cố gắn với lệnh giữ còn trạng thái `REPORTED` hoặc `PENDING` (chưa được giải quyết).
3. Chuyến vận chuyển còn `IN_TRANSIT`.
4. Lệnh giữ này **chưa được xử lý hết hạn** (chưa có bản ghi đánh dấu `IncidentHoldExpired` tham chiếu tới nó).
5. Không có lệnh giữ **mới hơn** cho cùng chuyến (chỉ lệnh giữ mới nhất của chuyến mới tính).

Các lệnh được sắp theo giờ hết hạn tăng dần, lấy tối đa 100 mỗi lượt.

### 4.3. Việc job làm cho mỗi lệnh giữ

Trong một transaction `Serializable`, khóa sự cố và chuyến, **kiểm tra lại 5 điều kiện** (có thể đã đổi từ lúc lọc), rồi:

| Việc | Chi tiết |
|---|---|
| Thông báo nội bộ mức `URGENT` | Tiêu đề **"Hold time is over, decide the next route"**, nội dung nêu mã sự cố và giờ hết giữ, hỏi dùng tuyến dự phòng hay tuyến quay về. Người nhận: mọi LM đang hoạt động, cùng FRC và TS được phân công vào kế hoạch của chuyến |
| Email | Riêng **LM** nhận thêm email "Urgent route decision for incident ..." (qua Outbox, mục 3) |
| Dấu đã xử lý | Ghi thêm một `Notification` "Hold expiry processed" với `ReferenceType = IncidentHoldExpired`, `ReferenceId` = lệnh giữ. Dấu này được **ghi trong cùng transaction** với thông báo để lần sau điều kiện 4 loại lệnh này ra |

Job **không** tự đổi trạng thái sự cố hay tự chọn tuyến. Nó chỉ nhắc người.

### 4.4. Lỗi và thử lại

- Xung đột ghi (serialization, deadlock): thử lại tối đa **3 lần** cho từng lệnh; hết 3 lần mới ném `INCIDENT_MODIFIED` và để lượt sau (1 phút) làm tiếp.
- Lỗi khác: lượt đó dừng, được ghi log, lượt kế tiếp tính lại từ đầu.
- Vì dấu đã xử lý chỉ ghi khi commit thành công, lệnh giữ lỗi sẽ tự xuất hiện lại ở lượt sau, không mất.

### 4.5. Kiểm tra

```sql
-- Lệnh giữ đã hết hạn nhưng chưa có dấu xử lý (job đang trễ hoặc bị chặn bởi điều kiện)
SELECT n.notification_id, n.transport_id, n.expires_at
FROM "Notification" n
WHERE n.reference_type = 'IncidentHold' AND n.expires_at < (now() AT TIME ZONE 'utc')
  AND NOT EXISTS (SELECT 1 FROM "Notification" m
                  WHERE m.reference_type = 'IncidentHoldExpired' AND m.reference_id = n.notification_id);
```

Kết quả có dòng không nhất thiết là lỗi: nếu sự cố đã giải quyết, chuyến không còn `IN_TRANSIT` hoặc có lệnh giữ mới hơn thì job cố ý bỏ qua.

---

## 5. Job 3: Nhắc nộp giấy tờ còn thiếu (Missing document reminder)

**Tên:** `MissingDocumentReminderWorker` · **Chu kỳ:** 1 phút · **Mỗi lượt:** tối đa 100 hồ sơ mới, 100 thư gửi.

### 5.1. Bối cảnh nghiệp vụ

Mỗi chuyến có **hồ sơ pháp lý** (`ComplianceDossier`) gồm các yêu cầu giấy tờ (hộ chiếu ngựa, giấy chứng nhận thú y, …). Khi ngày khởi hành đến gần mà khách còn thiếu giấy, hệ thống nhắc khách. Có hai cách tạo nhắc:

| Cách | Ai kích hoạt | Ở đâu |
|---|---|---|
| **Thủ công** | Transport Specialist bấm yêu cầu bổ sung giấy tờ | `RequestMissingDocumentsAsync` (API, không phải job) |
| **Tự động** | Job này | `QueueAutomaticMissingDocumentRemindersAsync` |

Cả hai cùng tạo một bản ghi `MissingDocumentReminder` và cùng được gửi email theo cùng một đường (bước 3 và 4 dưới đây), nên job còn đóng vai trò **thử gửi lại** cho cả nhắc thủ công nếu email gửi lần đầu bị lỗi.

### 5.2. Mỗi lượt gồm 3 bước, theo thứ tự

```text
Bước 1  Gửi các nhắc đang chờ gửi          (DeliverPendingMissingDocumentRemindersAsync)
Bước 2  Tạo nhắc tự động mới cho hôm nay   (QueueAutomaticMissingDocumentRemindersAsync)
Bước 3  Gửi lại các nhắc đang chờ gửi      (để nhắc vừa tạo ở bước 2 được gửi ngay, không phải đợi 1 phút)
```

### 5.3. Bước 2: điều kiện để tạo nhắc tự động

Một hồ sơ được chọn khi **đủ tất cả**:

| # | Điều kiện |
|---|---|
| 1 | Hồ sơ đang `IN_PREPARATION` |
| 2 | Booking của chuyến không `CANCELLED` và không `REJECTED` |
| 3 | Còn ít nhất một yêu cầu giấy tờ chưa bị xóa, trạng thái `PENDING` hoặc `REQUESTED`, và **chưa có file nào được tải lên** (không có phiên bản tài liệu nào có `FileUrl` khác rỗng) |
| 4 | Ngày khởi hành dự kiến **chưa qua** (`>= hôm nay`) |
| 5 | Ngày khởi hành nằm trong **cửa sổ nhắc**: chuyến **trong nước** (nước đi trùng nước đến, không phân biệt hoa thường) trong **21 ngày** tới; chuyến **quốc tế** trong **60 ngày** tới |
| 6 | **Chưa có nhắc nào của hồ sơ này được tạo trong hôm nay (UTC)**, và **không còn nhắc nào đang chờ gửi** (chưa gửi, chưa hủy) |

Điều kiện 6 vừa giới hạn **tối đa một nhắc mỗi hồ sơ mỗi ngày**, vừa không dồn thêm nhắc khi nhắc cũ chưa gửi được.

Mỗi lượt lấy tối đa **100** hồ sơ, ưu tiên chuyến khởi hành sớm nhất. Với từng hồ sơ, job khóa hồ sơ, kiểm tra lại điều kiện, rồi gom **toàn bộ** yêu cầu còn thiếu thành **một** nhắc.

### 5.4. Việc job ghi cho mỗi nhắc tự động

| Ghi | Chi tiết |
|---|---|
| `MissingDocumentReminder` | Người nhận là tài khoản của **khách của booking**; danh sách yêu cầu thiếu (`requirement_ids`); `due_date` và `automatic_date` đều là ngày hôm nay (UTC); chưa có `email_sent_at` |
| Thông báo web | Cho khách, tiêu đề "Missing document reminder", liệt kê từng giấy tờ thiếu (kèm tên ngựa nếu có) và hạn nộp của từng mục |

Nếu xảy ra xung đột ghi giữa chừng, job dừng lượt này và trả số nhắc đã tạo, lượt sau làm tiếp.

### 5.5. Bước 1 và 3: gửi email nhắc

Chọn các nhắc **chưa gửi, chưa hủy, và** (chưa từng thử **hoặc** lần thử cuối cách đây **≥ 5 phút**), cũ trước, tối đa 100. Với mỗi nhắc, trong một transaction có khóa dòng:

1. Nếu đã gửi, đã hủy, hoặc lần thử cuối trong vòng 5 phút: bỏ qua.
2. **Hủy nhắc** (`cancelled_at = now`, không gửi) nếu một trong các điều kiện sau xảy ra: hồ sơ không còn `IN_PREPARATION`; booking bị hủy hoặc từ chối; ngày khởi hành đã qua; không còn giấy tờ nào thiếu trong danh sách của nhắc; người nhận bị xóa hoặc không `ACTIVE`; người nhận không còn là khách của booking.
3. Ngược lại: ghi `last_attempt_at`, tăng `email_attempts`, **gửi email trực tiếp** qua `IMailService` (không qua Outbox) với **hết hạn 2 giây**. Thành công thì ghi `email_sent_at`. Lỗi thì ghi cảnh báo vào log (chỉ tên loại lỗi) và để nhắc lại ở lượt sau, sau ít nhất 5 phút.

Lưu ý: nhắc **không có giới hạn số lần thử**. Một nhắc chưa gửi được sẽ tiếp tục được thử mỗi ~5 phút cho tới khi gửi được hoặc bị hủy theo các điều kiện hủy ở bước 2 phía trên (thường là khi ngày khởi hành đã qua).

### 5.6. Kiểm tra

```sql
-- Nhắc đang chờ gửi, thử bao nhiêu lần
SELECT missing_document_reminder_id, compliance_dossier_id, created_at, email_attempts, last_attempt_at
FROM "MissingDocumentReminder"
WHERE email_sent_at IS NULL AND cancelled_at IS NULL ORDER BY created_at;

-- Nhắc tự động tạo hôm nay
SELECT count(*) FROM "MissingDocumentReminder"
WHERE automatic_date = (now() AT TIME ZONE 'utc')::date;
```

---

## 6. Job 4: Chuyển hóa đơn quá hạn (Invoice overdue)

**Tên:** `InvoiceOverdueWorker` · **Chu kỳ:** 1 giờ · **Mỗi lượt:** tối đa 100 hóa đơn · **Quy tắc nguồn:** R13 trong `api-contract/flow6.md`.

### 6.1. Bối cảnh nghiệp vụ

Hóa đơn đã phát hành (`ISSUED`) có hạn thanh toán `due_date`. Quá hạn mà chưa trả thì hóa đơn phải chuyển sang `OVERDUE` để khách và Logistics Manager biết. Trước job này, BE chỉ đọc trạng thái `OVERDUE` (thanh toán, hủy, hiển thị) mà **không có chỗ nào đặt** hóa đơn sang trạng thái đó.

`due_date` là **ngày giờ UTC** (đã đổi từ chỉ có ngày sang `timestamp without time zone`, cùng đợt thêm job này). Hóa đơn cũ được chuyển thành **23:59:59 UTC của ngày hạn cũ** để giữ nghĩa "hạn đến hết ngày đó".

### 6.2. Điều kiện để một hóa đơn bị chuyển

Hóa đơn bị chọn khi **đủ cả 3**:

1. `status = ISSUED`.
2. `type ≠ QUOTATION` (báo giá không có hạn thanh toán, không bao giờ quá hạn).
3. `due_date < now` (so sánh **nghiêm ngặt**: đúng thời điểm hạn vẫn còn đúng hạn; qua 1 giây là quá hạn).

Hóa đơn `DRAFT`, `PAID`, `CANCELLED` và `OVERDUE` không bao giờ bị chọn. Lấy tối đa 100, hạn sớm nhất trước. Nếu còn nhiều hơn 100, phần còn lại được xử lý ở lượt sau (1 giờ).

### 6.3. Việc job làm cho mỗi hóa đơn

Trong **một transaction `Serializable`** cho từng hóa đơn:

1. Khóa dòng hóa đơn, nạp lại bản mới nhất và **kiểm tra lại 3 điều kiện** (có thể trong lúc đó khách đã trả hoặc LM đã hủy, khi đó bỏ qua, không đụng).
2. Đổi `status = OVERDUE`, tăng `updated_at`.
3. Ghi `InvoiceStatusHistory`: loại `MARK_OVERDUE`, `ISSUED → OVERDUE`, `changed_by_account_id = NULL` (API hiển thị là **System**).
4. Xếp thông báo và email (bảng dưới).
5. `SaveChanges`, commit, rồi đẩy thông báo realtime.

| Người nhận | Kênh | Nội dung |
|---|---|---|
| **Khách** của booking (trừ `CREDIT_NOTE`) | Thông báo web mức `HIGH` + **email** | "Invoice overdue": mã hóa đơn, mã booking, số tiền cần trả, thời điểm hết hạn (`yyyy-MM-dd HH:mm UTC`), nhắc thanh toán sớm. Email dùng mẫu `InvoiceOverdueBody` có nút "Pay invoice" |
| **Mọi LM** đang hoạt động | Thông báo web mức `HIGH` (không email) | Cùng tiêu đề, kèm tên khách và số tiền; liên kết dẫn tới trang hóa đơn của LM |

**`CREDIT_NOTE` (hóa đơn bồi thường):** đây là khoản công ty **chi trả cho khách**, nên nhắc khách "hãy thanh toán" là sai. Hóa đơn này vẫn được chuyển `OVERDUE` theo R13, nhưng **chỉ báo LM**, không báo và không gửi email cho khách.

### 6.4. Lỗi và đồng thời

| Tình huống | Xử lý |
|---|---|
| Xung đột ghi (serialization, deadlock) vì khách đang thanh toán hoặc LM đang hủy cùng lúc | Bỏ qua hóa đơn đó, xóa trạng thái theo dõi, **lượt sau (1 giờ) xem lại** |
| Lỗi khác với một hóa đơn | Ghi log `Could not mark invoice ... overdue`, **bỏ qua hóa đơn đó và tiếp tục các hóa đơn khác**. Một hóa đơn hỏng không chặn cả lô |
| Chạy lần hai | Hóa đơn đã `OVERDUE` không còn thỏa điều kiện 1, nên **không thêm lịch sử, thông báo hay email** |

Tương tác với thanh toán: sau khi `OVERDUE`, khách vẫn trả được (IV11, IV12 nhận `ISSUED` hoặc `OVERDUE`), LM vẫn ghi nhận thanh toán thủ công hoặc hủy được, và trả xong thì thành `PAID` như thường. Job chỉ đổi cờ, không chặn thanh toán.

### 6.5. Kiểm tra

```sql
-- Sau khi job chạy, không nên còn hóa đơn quá hạn mà vẫn ISSUED (trừ vài phút lệch chu kỳ)
SELECT invoice_id, invoice_code, type, due_date
FROM "Invoice"
WHERE status = 'ISSUED' AND type <> 'QUOTATION' AND due_date < (now() AT TIME ZONE 'utc')
ORDER BY due_date;

-- Lịch sử các lần job đổi trạng thái
SELECT invoice_id, previous_status, new_status, changed_at
FROM "InvoiceStatusHistory" WHERE type = 'MARK_OVERDUE' ORDER BY changed_at DESC LIMIT 20;
```

---

## 7. Các việc tự chạy nhưng không phải job

| Việc | Ở đâu | Bản chất |
|---|---|---|
| **Migration và nạp dữ liệu mẫu khi khởi động** | `Program.cs` (`MigrateAsync`, `AppDbContextSeedData.SeedAsync`) | Chạy **một lần** lúc ứng dụng lên, trước khi nhận request. Migration mới vào môi trường nào thì được áp khi môi trường đó deploy |
| **Trạng thái "đang giữ" hay "hết giữ" của lệnh giữ xe** | `IncidentService/Holds.cs` (`HoldFrom`) | Tính **lúc đọc** từ `ExpiresAt`, không cần job đổi. Job 2 chỉ lo phần nhắc người |
| **Xác nhận thanh toán SePay** | `PaymentsController` / `PaymentService` | Do SePay gọi vào (IPN), không phải job. Xem `SEPAY_IPN_FLOW.md` |

---

## 8. Quan hệ giữa các job

```text
Job 4 (quá hạn hóa đơn) ─┐
Job 2 (hết giữ xe)     ──┼─► xếp email và thông báo realtime vào bảng OutboxMessage
Các API nghiệp vụ      ──┘            │
                                      ▼
                          Job 1 (Outbox, mỗi giây) gửi ra thật

Job 3 (nhắc giấy tờ) ──► tự gửi email của nó (không qua Outbox), có thử lại riêng
```

- Job 2 và 4 chỉ **xếp hàng**; việc gửi thật (và thử lại khi lỗi) thuộc Job 1. Nếu email "hóa đơn quá hạn" không tới, kiểm tra `OutboxMessage` (mục 3.6) trước khi nghi job 4.
- Job 3 là ngoại lệ: tự gửi và tự thử lại, nên lỗi gửi của nó hiện ở `MissingDocumentReminder.email_attempts`, không ở `OutboxMessage`.
- Không job nào gọi job khác; chúng chỉ chia sẻ dữ liệu qua DB.

---

## 9. Chẩn đoán sự cố

| Triệu chứng | Nguyên nhân thường gặp | Cách kiểm tra |
|---|---|---|
| Không có email nào tới (mọi loại) | Nhà cung cấp mail lỗi hoặc thiếu cấu hình; tin đã thành `FAILED` hoặc `DEAD` | `SELECT status, count(*) FROM "OutboxMessage" GROUP BY status;` và xem `last_error` |
| Thông báo realtime không hiện nhưng thông báo trong hộp thư vẫn có | Tin `SIGNALR_ACCOUNT` lỗi, hoặc người nhận đang offline | Xem `OutboxMessage`; thông báo offline vẫn ở trạng thái chờ cho tới khi client xác nhận đã nhận |
| Hóa đơn quá hạn mà vẫn `ISSUED` | Job 4 chưa chạy (máy đang ngủ hoặc app lỗi), hoặc hóa đơn là `QUOTATION`, hoặc quá hạn chưa tới 1 giờ | Chạy câu SQL ở mục 6.5; xem log tìm "Invoice overdue cycle failed" hoặc "Could not mark invoice" |
| Hóa đơn `OVERDUE` nhưng khách không nhận email | Là `CREDIT_NOTE` (cố ý không gửi khách), hoặc email nằm trong Outbox chưa gửi | Xem loại hóa đơn, rồi xem `OutboxMessage` |
| Không có nhắc "hết thời gian giữ xe" | Sự cố đã giải quyết, chuyến không còn `IN_TRANSIT`, hoặc có lệnh giữ mới hơn | Chạy câu SQL ở mục 4.5 và đối chiếu 5 điều kiện ở mục 4.2 |
| Khách không nhận nhắc giấy tờ | Không thỏa 6 điều kiện ở mục 5.3 (đặc biệt: đã có nhắc hôm nay, hoặc đã có file được tải lên, hoặc ngoài cửa sổ 21 hoặc 60 ngày), hoặc nhắc bị hủy | Xem bảng `MissingDocumentReminder` (mục 5.6) |
| Job dường như không chạy | Ứng dụng đang ngủ hoặc vừa khởi động lại | Xem log khởi động; job chạy ngay lượt đầu khi app lên |
| Lỗi lặp lại mỗi chu kỳ trong log | Lỗi ở logic job (mỗi lượt cùng một lỗi) | Mỗi job đều ghi `LogError` kèm câu "next cycle will retry"; tìm theo tên job |

---

## 10. Thêm một job mới

1. **Viết logic ở Service**, không viết trong worker. Đặt tên hàm theo việc, nhận `CancellationToken`, trả số bản ghi đã xử lý. Làm cho hàm **lặp lại an toàn** (loại bản ghi đã xử lý) và **giới hạn mỗi lượt** (ví dụ `Take(100)`).
2. **Mỗi bản ghi một transaction** `Serializable` kèm khóa dòng, kiểm tra lại điều kiện sau khi khóa (`BeginSerializableAsync` + `LockRowsAsync`, đúng quy ước ở `CODING_CONVENTIONS.md`). Bắt xung đột ghi để bỏ qua, các lỗi khác ghi log và đi tiếp.
3. **Thông báo và email đi qua `NotificationService.Queue` và `OutboxQueue.AddEmail`** trong cùng transaction, rồi `FlushAsync` sau commit. Không gửi thư trực tiếp trong transaction (job 3 là ngoại lệ lịch sử).
4. **Worker** ở `Pegaxus.API/Services/`, sao đúng khuôn mục 2, chọn chu kỳ phù hợp. Đăng ký `AddHostedService` ở module liên quan trong `ServiceCollectionExtensions.cs`.
5. **Test:** test nghiệp vụ trên InMemory (điều kiện chọn, đã xử lý thì không lặp lại, thông báo đúng người), và một test PostgreSQL (`[PostgresFact]`, nhóm `PostgresSharedDatabase`) nếu có khóa dòng hoặc so sánh thời gian bằng SQL.
6. **Cập nhật tài liệu này**: thêm một dòng vào bảng mục 1 và một mục riêng theo cùng cấu trúc (bối cảnh, điều kiện, việc làm, lỗi, kiểm tra).

---

## 11. Ghi chú và giới hạn hiện tại

- **Chưa có công tắc bật tắt từng job** bằng cấu hình (khác với công tắc kiểm tra bán kính bàn giao ở `GEOFENCE_RADIUS_CHECK.md`). Ngừng job cần sửa code.
- **Một tiến trình duy nhất:** thiết kế đã an toàn khi chạy nhiều bản nhờ khóa DB, nhưng bộ nhớ tracking vị trí (`TrackingState`) là cục bộ theo tiến trình, không liên quan job nhưng cần nhớ khi mở rộng.
- **Tin Outbox `DEAD` không tự phục hồi:** cần người đặt lại (mục 3.6). Chưa có cảnh báo tự động khi có tin `DEAD`.
- **Job 3 không giới hạn số lần thử email**, và gửi email trực tiếp với hết hạn 2 giây nên một nhà cung cấp mail chậm có thể làm nhắc bị đánh lỗi rồi thử lại sau 5 phút.
- **Job 4:** hóa đơn `CREDIT_NOTE` quá hạn chỉ báo LM (quyết định khi triển khai, chưa có trong contract). Hạn thanh toán lưu và so sánh theo UTC; giờ hiển thị cho người dùng Việt Nam chậm hơn giờ UTC 7 tiếng.
- **Tính theo ngày UTC:** các mốc "hôm nay" của job 3 (nhắc mỗi ngày, ngày khởi hành) dùng ngày UTC, nên ranh giới ngày lệch giờ Việt Nam 7 tiếng.
- **Job 2 và job 4** mỗi lượt chỉ xử lý tối đa 100 bản ghi, phần dư chờ lượt sau; với khối lượng hiện tại không đáng ngại.
