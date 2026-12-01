# Realtime với SignalR (Notification + Transport Tracking)

> Cập nhật theo code hiện tại của `pegaxus-be` và `pegaxus-fe` (2026-10-19).

## Mục lục

1. Tổng quan và 3 luồng
2. Xác thực, quyền, CORS
3. BE: luồng Notification (persistent)
4. BE: luồng Transport Tracking (ephemeral)
5. BE: nghiệp vụ, ai nhận notification nào
6. Hành trình một chuyến vận chuyển qua góc nhìn realtime
7. FE: kiến trúc và cách xử lý
8. Điểm lệch giữa FE và BE cần biết
9. Thêm notification mới (BE) và checklist
10. User offline, giới hạn, những việc không cần làm

---

## 1. Tổng quan và 3 luồng

BE có **3 hub**, cùng dùng một JWT:

| Hub | Endpoint | Vai trò | Trạng thái |
|-----|----------|---------|-----------|
| `NotificationHub` | `/hubs/notifications` | Đẩy notification cá nhân, có lưu inbox | Đang dùng |
| `TransportTrackingHub` | `/hubs/transport-tracking` | Stream vị trí GPS của xe theo transport | Đang dùng |
| `ComplianceDossierHub` | `/hubs/compliance-dossiers` | Hub rỗng, không có method hay event | **Dự phòng, FE không kết nối** |

Hệ thống chạy **3 luồng song song**, mỗi luồng có cơ chế và độ tin cậy khác nhau:

```text
(A) Notification  : nghiệp vụ → DB (Notification) + Outbox → worker → NotificationHub → FE
(B) Tracking      : Driver REST (15 s) → bộ nhớ API → TransportTrackingHub → FE viewer
(C) Email         : nghiệp vụ → Outbox (EMAIL) → worker → Brevo   (cùng bảng outbox với A)
```

| | (A) Notification | (B) Tracking | (C) Email |
|---|---|---|---|
| Lưu DB | Có (`Notification`, `AccountNotification`) | **Không** lưu toạ độ, chỉ lưu `ActualArrivalAt` khi vào geofence | Hàng đợi `OutboxMessage` |
| Mất kết nối | FE lấy lại qua REST | FE lấy lại qua snapshot REST | Worker thử lại |
| Đảm bảo giao | Gần như at-least-once (outbox, thử lại tối đa 8 lần) | Best-effort, mẫu bị lỡ không replay | At-least-once |
| Người nhận | Một Account (`Clients.User`) | Group theo (transport, account) | Địa chỉ email |

SignalR chỉ là transport realtime, không thay thế database. BE không dùng Redis Pub/Sub hay backplane.

---

## 2. Xác thực, quyền, CORS

### JWT

- FE truyền access token qua `accessTokenFactory`. Với WebSocket/SSE, token đi bằng query `access_token`.
- BE chỉ đọc `access_token` từ query cho 3 đường dẫn hub ở bảng trên.
- Account ID lấy từ claim `ClaimTypes.NameIdentifier` (fallback `sub`, `accountId`), dùng làm SignalR `UserIdentifier` (`AccountUserIdProvider`).
- `TransportTrackingHub` và `ComplianceDossierHub` bật `CloseOnAuthenticationExpiration`: token hết hạn thì BE đóng connection. `NotificationHub` chưa bật.
- Một Account có thể mở nhiều tab/thiết bị. `Clients.User(accountId)` gửi đến tất cả connection của Account đó.

### Quyền vào hub

| Hub | Ai được kết nối |
|-----|-----------------|
| `NotificationHub` | Mọi tài khoản đã đăng nhập |
| `TransportTrackingHub` | Customer, `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST` |
| `ComplianceDossierHub` | `TRANSPORT_SPECIALIST` |

Driver và Escort **không** vào hub tracking. Driver gửi GPS qua REST (mục 4.5).

### CORS

Origin lấy từ biến môi trường `ALLOWED_ORIGINS` (phân tách bằng `;` hoặc `,`). Mặc định:

```text
http://localhost:5173
https://pegaxus-fe.vercel.app
https://pegaxus-fe-git-dev-pegaxus.vercel.app
```

Policy có `AllowCredentials()` nên không dùng `AllowAnyOrigin()`. Domain deploy mới phải được thêm vào `ALLOWED_ORIGINS`.

---

## 3. BE: luồng Notification (persistent)

### 3.1 Phân tầng

```text
Controller (API)
   └─ Business service (Booking, ComplianceDossier, TransportPlan, RoutePlan, Handover, Invoice, ...)
        └─ INotificationService.Queue(...)          ← điểm duy nhất tạo notification
             ├─ Notification + AccountNotification (PENDING)   ┐ cùng transaction
             └─ OutboxMessage SIGNALR_ACCOUNT                  ┘ của nghiệp vụ
TransactionalOutboxWorker (BackgroundService, API layer)
   └─ INotificationRealtimeService.SendToAccountAsync
        └─ SignalRNotificationRealtimeService → NotificationHub → Clients.User(accountId)
```

- Business service **không** gọi `IHubContext`. Chỉ gọi `Queue`. Hub không chứa nghiệp vụ.
- Service layer không tham chiếu `Pegaxus.API`. Realtime đi qua abstraction `INotificationRealtimeService`, SignalR chỉ được cài đặt ở API layer.
- Mỗi lần `Queue` tạo **một** `Notification` cho **một** recipient. Gửi cho nhiều người thì gọi `Queue` nhiều lần.

### 3.2 Luồng một notification

```text
Business event trong transaction
    ↓
Queue(...)  → thêm Notification + AccountNotification(PENDING) + OutboxMessage
    ↓
SaveChanges + Commit               (lỗi thì tất cả rollback, không đẩy gì)
    ↓
FlushAsync                         (no-op trên PostgreSQL)
    ↓  ≤ 1 giây
TransactionalOutboxWorker nhận message, gọi hub
    ↓
FE nhận ReceiveNotification
    ↓
FE gọi AcknowledgeDelivered(id)
    ↓
PENDING → DELIVERED
    ↓
User mở thông báo → PATCH /read → READ
```

Nhờ outbox, `SaveChanges` thành công thì push chắc chắn được xếp hàng, `SaveChanges` thất bại thì không có push "ma". Trên provider không quan hệ (InMemory, trong test), `FlushAsync` đẩy trực tiếp thay cho worker.

### 3.3 Outbox worker (độ tin cậy)

| Thuộc tính | Giá trị |
|-----------|---------|
| Chu kỳ quét | 1 giây, tối đa 20 message mỗi lượt |
| Loại message | `EMAIL`, `SIGNALR_ACCOUNT` |
| Vòng đời | `PENDING` → `PROCESSING` → `PROCESSED`; lỗi thì `FAILED`, hết 8 lần thì `DEAD` |
| Backoff | `min(300, 2^attempt × 5)` giây |
| Message `PROCESSING` bị kẹt | Quá 10 phút thì được nhận lại |
| Nhiều instance | Nhận message bằng cập nhật có điều kiện, hai worker không nhận trùng |

Hệ quả cho FE:
- Notification có thể trễ khoảng 1 giây, hoặc lâu hơn khi hub lỗi tạm thời.
- Push có thể bị gửi lặp khi worker thử lại, FE phải dedupe theo `notification.id`.
- Hub không đẩy được sau 8 lần thì bản ghi DB vẫn `PENDING`. FE vẫn thấy khi gọi REST.

### 3.4 Payload `ReceiveNotification`

```json
{
  "id": "notification-guid",
  "type": "COMPLIANCE",
  "title": "Customs clearance held",
  "message": "Customs at ... is holding the transport ...",
  "priority": "HIGH",
  "status": "PENDING",
  "createdAt": "2026-10-01T10:00:00Z",
  "referenceType": "ComplianceDossier",
  "referenceId": "dossier-guid",
  "actionUrl": "/admin/compliance-dossiers/dossier-guid"
}
```

- `priority`: `LOW | NORMAL | HIGH | URGENT`.
- `type`: `BOOKING | TRANSPORT | ROUTE | HANDOVER | HORSE_HEALTH | INCIDENT | EMERGENCY_COST | PAYMENT | CLAIM | COMPLIANCE | DOCUMENT | SYSTEM`. Ba loại `INCIDENT`, `EMERGENCY_COST`, `CLAIM` đã có trong enum nhưng chưa tính năng nào phát ra.
- `status`: `PENDING | DELIVERED | READ`. Enum còn `FAILED` nhưng không dùng; offline không bị coi là `FAILED`.
- `actionUrl` là route của FE, tính **theo vai trò người nhận** (`NotificationLinks`), có thể `null` khi người nhận không có trang tương ứng.
- Payload realtime **không** có `transportId` (chỉ lưu ở DB). Dùng `referenceType`/`referenceId`/`actionUrl` để điều hướng.
- `createdAt` luôn là UTC (`Z`).

Bảng `actionUrl` theo vai trò (`NotificationLinks`):

| Đối tượng | Customer | Logistics Manager | Specialist | Coordinator |
|-----------|----------|-------------------|-----------|-------------|
| Booking | `/bookings/{id}` | `/admin/transport-requests/{id}` | `/admin/approved-bookings/{id}` | `/admin/approved-bookings/{id}` |
| Dossier | `/compliance-dossiers/{id}` | `/admin/compliance-dossiers/{id}` | `/compliance-dossiers/{id}/details` | `null` |
| Invoice | `/bookings/{bookingId}/invoices/{id}` | `/admin/invoices/{id}` | `null` | `null` |
| Route plan | `null` | `/admin/route-plans/{id}` (+ `/change-decision`, `/return-activation`) | `/admin/route-plans/{id}` | `/admin/route-plans/{id}` |
| Transport plan | `null` | `/admin/transport-plans/{id}` | idem | idem |
| Vehicle | `null` | `/vehicles/{id}` | `null` | `/vehicles/{id}` |
| Provider | `null` | `/transport-providers` | `null` | `null` |

Một số luồng dùng đường dẫn riêng: ongoing transport `/admin/ongoing-transports/{transportId}`, crew `/crew/transports/{transportId}` và `/crew/transports/{transportId}/handovers/{handoverId}`, customer `/bookings/{bookingId}/transports/{transportId}`.

### 3.5 Acknowledge và mark read

- `AcknowledgeDelivered(notificationId)`: BE lấy Account ID từ JWT, không nhận từ FE.
  - Chỉ cho `PENDING → DELIVERED`, không bao giờ downgrade `READ → DELIVERED`.
  - Không tìm thấy thì ném `HubException("NOTIFICATION_NOT_FOUND: Notification not found")`.
- `READ` chỉ được đặt qua REST (`PATCH`). Nhận push thành công không có nghĩa là đã đọc.
- Đánh dấu đọc mà chưa có `deliveredAt` thì BE gán luôn `deliveredAt = readAt`.

### 3.6 REST cho inbox

```http
GET   /api/v1/notifications?pageIndex=1&pageSize=20&unreadOnly=true
GET   /api/v1/notifications/unread-count        → value.count
PATCH /api/v1/notifications/{notificationId}/read
PATCH /api/v1/notifications/read-all
Authorization: Bearer <accessToken>
```

- `pageSize` 1 đến 100. Sắp xếp mới nhất trước. Mỗi item có thêm `deliveredAt`, `readAt`.
- Chỉ thao tác với notification của Account hiện tại.

### 3.7 Email đi cùng

Nhiều nghiệp vụ gửi **song song** một email qua cùng outbox (`EMAIL`), ví dụ booking duyệt/từ chối, hồ sơ, hóa đơn, phân công. Email không phụ thuộc việc user có online hay không, và mẫu HTML nằm trong `MailService/EmailBodies*.cs`.

---

## 4. BE: luồng Transport Tracking (ephemeral)

### 4.1 Luồng

```text
Driver FE (mỗi 15 s)
    POST /api/v1/transports/{transportId}/locations
        ↓
RecordAsync
  1. Validate request (toạ độ 4 chữ số thập phân, không (0,0), speed/heading/accuracy)
  2. Khoá theo transport (SemaphoreSlim), transaction Serializable, khoá dòng Transport
  3. Kiểm tra driver được gán segment + transport IN_TRANSIT
  4. Bỏ qua mẫu cũ hơn hoặc trùng recordedAt của mẫu mới nhất
  5. Vào geofence (mặc định 500 m) điểm đến của segment đã khởi hành → ghi ActualArrivalAt
     Segment cuối vào geofence → ghi thêm ActualArrivalAt của Transport
  6. Commit, lưu mẫu vào TrackingState (bộ nhớ)
        ↓
Tính danh sách viewer → PublishAsync → TransportTrackingHub → LocationUpdated
```

- Tọa độ GPS **không lưu DB**. Chỉ giữ mẫu mới nhất trong `TrackingState`.
- Driver gửi GPS **không bắt đầu** segment. `ActualDepartureAt` do hoàn tất handover đặt.
- Phát stream thất bại chỉ ghi log cảnh báo. Snapshot vẫn dùng được.
- Danh sách viewer được truy vấn lại mỗi mẫu: customer sở hữu booking của transport, cùng mọi `LOGISTICS_MANAGER`, `FLEET_ROUTE_COORDINATOR`, `TRANSPORT_SPECIALIST` đang hoạt động.

### 4.2 Method của hub

| Method | Tham số | Ghi chú |
|--------|---------|---------|
| `JoinTransport(transportId)` | `Guid` | Kiểm tra quyền xem rồi thêm connection vào group `transport:{id}:account:{accountId}` |
| `LeaveTransport(transportId)` | `Guid` | Rời group |

Lỗi dạng `HubException("<ERROR_CODE>: <message>")`:
`UNAUTHORIZED`, `FORBIDDEN`, `TRANSPORT_NOT_FOUND`, `INVALID_TRANSPORT_STATUS` (transport chưa bắt đầu hoặc đã hủy).

Điều kiện xem: transport ở `READY`, `IN_TRANSIT` hoặc `COMPLETED` và có route plan ở `CONFIRMED`, `ACTIVE` hoặc `COMPLETED`. Customer chỉ xem transport thuộc booking của mình, 3 role nội bộ xem mọi transport đủ điều kiện. Group chứa Account ID nên mỗi connection chỉ nhận stream mà account đó đã được kiểm tra quyền.

### 4.3 Event `LocationUpdated`

```json
{
  "transportId": "transport-guid",
  "routePlanRouteId": "segment-guid",
  "latitude": 48.8566,
  "longitude": 2.3522,
  "headingDegrees": 90.0,
  "speedKmh": 72.5,
  "accuracyMeters": 8.0,
  "recordedAt": "2026-10-01T10:00:00Z"
}
```

`routePlanRouteId`, `headingDegrees`, `speedKmh`, `accuracyMeters` có thể `null`. Payload không có giờ server, FE đánh giá độ "tươi" bằng `serverTime` của snapshot.

### 4.4 Snapshot REST

```http
GET /api/v1/transports/{transportId}/tracking
```

Trả về tuyến hiệu lực (các segment kèm `PLANNED | IN_TRANSIT | COMPLETED`), điểm dừng kế tiếp, ETA dự kiến, quãng đường còn lại và mẫu GPS mới nhất (`truck`, có thể `null`). Trạng thái segment suy ra từ `ActualDepartureAt`/`ActualArrivalAt`, chưa có cột trạng thái riêng.

Quy trình viewer đúng:

```text
1. Kết nối hub transport-tracking
2. JoinTransport(transportId)
3. GET /tracking để có trạng thái ban đầu
4. Lắng nghe LocationUpdated
5. Mỗi lần reconnect: JoinTransport lại và GET /tracking lại
```

SignalR không replay mẫu cũ. Group không được giữ sau khi mất kết nối nên phải join lại.

### 4.5 Driver gửi GPS (REST)

```http
POST /api/v1/transports/{transportId}/locations
POST /api/v1/transports/{transportId}/locations/permission-denied
```

Body của `locations`: `latitude`, `longitude`, `recordedAt` bắt buộc; `speedKmh`, `headingDegrees`, `accuracyMeters`, `routePlanRouteId` tùy chọn.

- Chu kỳ 15 giây là quy ước phía FE, BE không ép chu kỳ.
- Chỉ driver được gán segment của transport (và transport `IN_TRANSIT`) mới gửi được. Segment do nhà cung cấp ngoài xử lý không tính.
- `recordedAt` không được vượt giờ server quá 5 phút. Toạ độ tối đa 4 chữ số thập phân, không nhận đúng `(0, 0)` (xem `api-contract/validation-limits.json`).
- `permission-denied`: BE tạo notification `HIGH` cho các coordinator được gán. Cùng driver và transport chỉ thông báo một lần mỗi 10 phút (`notified: false` khi bị chặn lặp).

### 4.6 Giới hạn hiện tại

- `TrackingState` và cooldown 10 phút nằm trong **bộ nhớ một tiến trình API**. Chạy nhiều instance thì mỗi instance giữ một mẫu mới nhất riêng, và SignalR chưa có backplane. Cần state dùng chung và backplane trước khi scale ngang.
- Khởi động lại API làm mất mẫu GPS mới nhất cho đến khi driver gửi mẫu kế tiếp (khoảng 15 giây).

---

## 5. BE: nghiệp vụ, ai nhận notification nào

Bảng liệt kê các sự kiện nghiệp vụ hiện đang gọi `Queue`. Cột "Ưu tiên" là giá trị `priority` của notification. Tất cả đi qua cùng event `ReceiveNotification`, FE không cần xử lý riêng từng loại.

### 5.1 Booking (`BOOKING`)

| Sự kiện | Người nhận | Ưu tiên |
|---------|-----------|---------|
| Customer gửi booking hoặc hủy booking đang chờ duyệt | Mọi `LOGISTICS_MANAGER` đang hoạt động, và nhân viên thuộc transport plan của booking đó. Có email kèm theo | NORMAL |
| Manager duyệt booking, hệ thống tạo `Transport` | Customer: `Booking approved` | NORMAL |
| Manager từ chối booking | Customer: `Booking rejected` kèm lý do | HIGH |
| Booking đã duyệt bị hủy hoặc trả về draft | Specialist thuộc transport plan (NORMAL) và Customer (HIGH). Công việc hồ sơ bị tạm dừng. Có email kèm theo | NORMAL / HIGH |

### 5.2 Compliance dossier (`COMPLIANCE`)

| Sự kiện | Người nhận | Ưu tiên |
|---------|-----------|---------|
| Mở hồ sơ, thêm/sửa/miễn/xóa yêu cầu tài liệu | Customer | NORMAL |
| Nhắc thiếu tài liệu (thủ công hoặc tự động) | Customer nhận nhắc | NORMAL |
| Customer nộp tài liệu để duyệt | Specialist | NORMAL |
| Tài liệu được duyệt, bị yêu cầu nộp lại, có bình luận mới | Chủ tài liệu / Customer / bên còn lại | NORMAL |
| Hồ sơ nộp cho cơ quan chức năng | Customer và mọi `LOGISTICS_MANAGER` | NORMAL |
| Bằng chứng hải quan được nộp | Specialist; nếu bị giữ (`IsHeld`) thì thêm Coordinator | NORMAL / URGENT |
| Kết quả hải quan: cleared / held / rejected | Specialist, Coordinator, Manager liên quan; rejected thì thêm Customer | NORMAL / HIGH / URGENT |
| Kiểm dịch (BCP): nộp và kết quả | Tương tự hải quan | Theo kết quả |

### 5.3 Transport plan và Route plan

| Sự kiện | Loại | Người nhận | Ưu tiên |
|---------|------|-----------|---------|
| Gán Specialist và Coordinator vào transport plan | `TRANSPORT` | Hai nhân viên được gán | HIGH |
| Đổi nhân sự của transport plan | `TRANSPORT` | Người cũ và người mới (trừ người thực hiện) | HIGH cho người mới, NORMAL cho người cũ |
| Transport plan cập nhật | `TRANSPORT` | Mọi nhân viên của plan và Customer | NORMAL |
| Gửi route plan PRIMARY/BACKUP đi thẩm định pháp lý | `COMPLIANCE` | Specialist của plan | NORMAL |
| Route plan RETURN cần duyệt | `ROUTE` | Mọi `LOGISTICS_MANAGER` | URGENT |
| Route plan sửa, cần thẩm định lại | `COMPLIANCE` | Specialist | HIGH |
| Kết quả thẩm định: khả thi / cần sửa | `ROUTE` / `COMPLIANCE` | Nhân sự liên quan của plan | NORMAL / HIGH |
| Gán hoặc thay nhân sự cho segment | `ROUTE` | Driver/Escort của route plan | HIGH cho người mới, NORMAL cho người còn lại |
| Outsource hoặc gỡ outsource segment | `ROUTE` | Coordinator của plan | NORMAL |
| Đổi tuyến (route change) | `ROUTE` | Driver của tuyến chính hiện tại, v.v. | URGENT |

Khi gán nhân sự đủ cho mọi segment, transport có thể chuyển sang `READY`. Từ đó mới đủ điều kiện để xem tracking.

### 5.4 Handover (`HANDOVER`, `ROUTE`, `TRANSPORT`)

| Sự kiện | Người nhận | Loại / Ưu tiên |
|---------|-----------|----------------|
| Lên lịch handover (không chạy ngay) | Người giao và người nhận (employee) | HANDOVER / NORMAL |
| Hủy handover | Coordinator của transport, người giao, người nhận | HANDOVER / HIGH |
| Hoàn tất `TRANSFER` hoặc `BORDER_HANDOVER` | Driver và Escort của segment kế tiếp: `You can start your segment` | ROUTE / HIGH |
| Hoàn tất `PICKUP` | Customer: `Your horses have been picked up`. Transport chuyển sang đang chạy | TRANSPORT / HIGH |
| Hoàn tất `DELIVERY` | Customer: `Your horses have been delivered`, kèm email | HANDOVER / HIGH |

### 5.5 Sức khỏe ngựa, tracking, thanh toán, danh mục

| Sự kiện | Loại | Người nhận | Ưu tiên |
|---------|------|-----------|---------|
| Cảnh báo sức khỏe ngựa nghiêm trọng | `HORSE_HEALTH` | Mọi Manager và Coordinator của transport | URGENT |
| Driver từ chối chia sẻ GPS | `TRANSPORT` | Coordinator của transport | HIGH |
| Phát hành quotation / credit note | `PAYMENT` | Customer | NORMAL |
| Phát hành hóa đơn | `PAYMENT` | Customer, kèm hạn thanh toán | HIGH |
| Hủy hóa đơn, xác nhận thanh toán | `PAYMENT` | Customer | NORMAL |
| Thanh toán cần đối soát thủ công | `PAYMENT` | Mọi Manager, kèm email | URGENT |
| Provider đổi trạng thái | `SYSTEM` | Manager và Coordinator (trừ người thực hiện) | NORMAL |
| Xe thêm mới / cập nhật / đổi trạng thái | `SYSTEM` | Manager và Coordinator | NORMAL |

Class `TransportNotifications` có sẵn các hàm dựng notification cho handover, health alert và GPS, được đăng ký DI và có test, nhưng các service production đang tự dựng request tại chỗ. Khi sửa nội dung notification phải sửa ở service tương ứng, không phải ở class này.

---

## 6. Hành trình một chuyến vận chuyển qua góc nhìn realtime

```text
1. Customer gửi booking
   → Manager nhận notification (inbox + email)

2. Manager duyệt
   → Customer nhận "Booking approved". Hệ thống tạo Transport.
   → Mở compliance dossier: Customer nhận "Compliance dossier opened"

3. Manager gán Specialist + Coordinator
   → Hai người nhận "You have been assigned to a Transport Plan" (HIGH)

4. Hồ sơ giấy tờ
   → Customer upload, Specialist nhận để duyệt, duyệt hoặc yêu cầu nộp lại
   → Nộp cho cơ quan, kiểm dịch, hải quan: Manager, Specialist, Coordinator được báo,
     held/rejected là URGENT và Customer cũng được báo khi bị rejected

5. Lập route plan
   → Gửi thẩm định pháp lý: Specialist nhận
   → Có kết quả: nhân sự liên quan nhận
   → Gán Driver/Escort cho từng segment: nhân sự được gán nhận (HIGH)
   → Đủ nhân sự: Transport sang READY (đủ điều kiện xem tracking)

6. Handover PICKUP hoàn tất
   → Transport IN_TRANSIT, Customer nhận "picked up"
   → Driver bắt đầu gửi GPS 15 s/lần (REST)
   → Customer, Manager, Coordinator, Specialist mở màn hình tracking:
     JoinTransport + snapshot + LocationUpdated

7. Xe vào bán kính 500 m điểm đến của segment
   → BE ghi ActualArrivalAt (không có notification riêng)

8. Handover TRANSFER / BORDER_HANDOVER hoàn tất
   → Crew segment kế tiếp nhận "You can start your segment" (HIGH)
   → Driver segment kế tiếp tiếp tục gửi GPS

9. Có sự cố: ngựa nguy kịch, driver tắt GPS, đổi tuyến
   → Manager/Coordinator nhận notification URGENT/HIGH

10. Handover DELIVERY hoàn tất
    → Customer nhận "Your horses have been delivered" (kèm email)
    → Transport COMPLETED, tracking vẫn xem được snapshot cuối
```

---

## 7. FE: kiến trúc và cách xử lý

Toàn bộ code realtime nằm trong `pegaxus-fe/src/shared/realtime/`. Quy tắc chính: **không nơi nào ngoài thư mục này tự tạo `HubConnection`**. Feature chỉ dùng hook hoặc hàm đã export.

| File | Vai trò |
|------|---------|
| `hub.ts` | Singleton `notificationHub`: một connection duy nhất tới `/hubs/notifications` |
| `RealtimeProvider.tsx` | Mở/đóng connection theo đăng nhập, cập nhật store, hiện toast, gọi ACK, đồng bộ REST |
| `notification-store.ts` | Zustand store: `items` (tối đa 50, mới nhất trước), `unreadCount`, `connection` |
| `notification-api.ts` | REST: `list`, `unreadCount`, `markRead`, `markAllRead` |
| `notification-routes.ts` | Registry `referenceType` → đường dẫn khi click |
| `hooks.ts` | `useNotifications`, `useUnreadCount`, `useRealtimeConnectionState`, `useRealtimeEvent` |
| `tracking-hub.ts` | `subscribeTransportTracking`: connection tạm cho **một** transport |
| `types.ts` | Kiểu `AppNotification`, `TransportLocationUpdate`, `RealtimeEventMap` |

### 7.1 Notification hub (`hub.ts`)

- URL lấy từ `VITE_API_URL` (lấy origin, thêm `/hubs/notifications`), có thể ghi đè bằng `VITE_SIGNALR_HUB_URL`.
- Token lấy qua `accessTokenFactory` mỗi lần (re)connect, luôn dùng token đã refresh.
- Tự reconnect **mãi mãi**: 0s, 2s, 5s, 10s, rồi mỗi 30s (chính sách mặc định của SignalR chỉ thử 4 lần).
- `start`/`stop` được xếp hàng tuần tự để React StrictMode (mount hai lần) không làm chồng lệnh.
- Kết nối thất bại lần đầu (BE tắt, 401) thì app vẫn dùng được qua REST. Lần đăng nhập hoặc đổi token kế tiếp sẽ thử lại.
- Có listener `onConnected` chạy sau lần connect đầu **và** sau mỗi lần reconnect. Đây là chỗ lấy lại phần đã lỡ.
- `acknowledgeDelivered(id)` không bao giờ ném lỗi, ACK hỏng không được làm hỏng UI.

### 7.2 `RealtimeProvider`

Mount **một lần** trong `app/App.tsx`, bên trong `QueryProvider`.

```text
Đăng nhập (có accessToken)  → notificationHub.start(getAccessToken)
Đăng xuất / đổi account     → notificationHub.stop() + store.reset()
sessionVersion              → tăng mỗi lần login, refresh token KHÔNG tăng, nên refresh không làm reconnect
```

Khi nhận `ReceiveNotification`:

```text
1. store.upsert([n])                    gộp theo id (push và REST có thể trùng một dòng)
2. Nếu là dòng mới và status != READ:   unreadCount + 1, và hiện toast theo priority
3. invalidateQueries(["notifications"]) để trang inbox tải lại
4. acknowledgeDelivered(n.id)           PENDING → DELIVERED
```

Khi connect hoặc reconnect (`onConnected`): `syncFromRest()` gọi song song `unread-count` và `list(pageSize 20, unreadOnly)`, gộp vào store. Đây là cách FE lấy lại notification bị lỡ lúc offline.

### 7.3 Hiển thị theo `priority`

| Priority | Hiển thị |
|----------|----------|
| `LOW`, `NORMAL` | Chỉ chuông và inbox, không toast |
| `HIGH` | Toast 8 giây, có nút Open |
| `URGENT` | Toast cảnh báo, không tự tắt (`duration: Infinity`) |

### 7.4 Điều hướng khi click (`notification-routes.ts`)

`resolveNotificationPath` thử theo thứ tự:

1. `actionUrl` nếu BE gửi, bắt đầu bằng `/` và không phải `//` (chống open redirect).
2. Resolver đã đăng ký cho `referenceType` bởi feature sở hữu loại đó (`registerNotificationRoute("RoutePlan", id => ...)`).
3. Không có gì thì chỉ mở inbox.

Vì `actionUrl` đã được BE tính theo vai trò người nhận, bước 1 gần như luôn đủ. Resolver theo `referenceType` là phương án dự phòng.

### 7.5 Đánh dấu đã đọc

Khi user **mở** một notification, FE gọi `PATCH /notifications/{id}/read` và `store.markRead(id)` (giảm `unreadCount`). `markAllRead` đặt `unreadCount = 0`. FE không tự đổi `DELIVERED` thành `READ` khi chỉ nhận push.

### 7.6 Tracking cho viewer (`tracking-hub.ts`, `features/live-tracking`)

`subscribeTransportTracking(transportId, handlers)` mở connection **riêng, ngắn hạn** cho một transport (Tab GPS) và đóng khi unmount.

```text
connect → JoinTransport(transportId) → onJoined() → màn hình tải lại snapshot (GP1)
LocationUpdated → lọc theo transportId → onLocation(update)
mất mạng → reconnect → JoinTransport lại → onJoined() → tải lại snapshot
unmount → LeaveTransport → stop()
```

- Retry vô hạn cùng chính sách 0/2/5/10/30 giây. Lần connect đầu lỗi cũng tự thử lại bằng timer.
- Lỗi join không thể sửa bằng retry (`UNAUTHORIZED`, `FORBIDDEN`, `TRANSPORT_NOT_FOUND`) thì dừng hẳn, đóng connection và báo lỗi cho màn hình. Các lỗi khác chỉ báo lỗi và vẫn giữ connection.
- Mã lỗi được tách từ chuỗi `HubException: CODE: message` mà SignalR bọc lại.
- `features/live-tracking/streams.ts` bọc hàm trên. Ở môi trường dev, `?demo=1` thay bằng xe mô phỏng.

### 7.7 Driver gửi GPS (`features/location-sharing/sender.ts`)

Driver **không** dùng SignalR, chỉ gọi REST. `LocationSender` quản lý toàn bộ vòng đời:

| Hành vi | Chi tiết |
|---------|----------|
| Bắt đầu | Chỉ sau khi driver bấm Start. Cần HTTPS, trình duyệt hỗ trợ định vị, trang đang hiển thị và online |
| Lấy vị trí | `watchPosition` độ chính xác cao, `maximumAge: 0`, chỉ nhận quan sát mới hơn lúc bắt đầu |
| Chu kỳ gửi | 15 giây (`SEND_INTERVAL_MS`); lần đầu gửi ngay khi có mẫu hợp lệ |
| Không replay | Mẫu gửi lỗi hoặc quá hạn bị bỏ, không xếp hàng, không bù |
| Tránh trùng | Một owner duy nhất toàn app, một request GP2 tại một thời điểm |
| Ẩn tab / offline | Tạm dừng, trở lại thì lấy mẫu mới |
| Lỗi 401/403/404/409 | Dừng hẳn, chặn khởi động lại cho đến khi dữ liệu hành trình đổi, và gọi tải lại hành trình |
| Lỗi 400 | Bỏ mẫu, chờ mẫu mới |
| Từ chối quyền định vị | Dừng, và nếu trang đang hiển thị thì gọi `permission-denied` (GP3) một lần để BE báo coordinator. Không xếp hàng khi offline |
| Rời trang / đăng xuất | Dừng ngay |

Thông báo "server đã nhận" chỉ xác nhận REST thành công, không xác nhận viewer đã nhận stream.

---

## 8. Điểm lệch giữa FE và BE cần biết

Đây là các điểm tôi phát hiện khi đối chiếu code hai bên (chưa sửa, chỉ ghi lại):

1. **`BookingEditingStarted` / `BookingEditingStopped`**: FE vẫn đăng ký và khai báo trong `RealtimeEventMap`, nhưng BE **không còn phát** hai event này (`INotificationClient` chỉ có `ReceiveNotification`). Hiện chưa có feature nào dùng `useRealtimeEvent` cho chúng. Nếu cần tính năng "customer đang sửa booking" thì BE phải làm mới, hoặc FE xóa khai báo.
2. **`actionUrl` trong push**: ghi chú trong `notification-routes.ts` và `types.ts` nói push realtime không mang `actionUrl`. Thực tế BE **có gửi** `actionUrl` trong payload `ReceiveNotification`. Code FE vẫn chạy đúng vì xử lý được cả hai, chỉ ghi chú đã lỗi thời.
3. **Dedupe**: BE có thể đẩy trùng khi outbox thử lại. FE đã dedupe qua `upsert` theo `id`, nhưng vẫn gọi ACK cho mọi lần nhận (không gây hại vì BE bỏ qua khi không còn `PENDING`).
4. **Hub tracking và token hết hạn**: BE đóng connection tracking khi token hết hạn. FE tracking dùng `withAutomaticReconnect` với token lấy mới mỗi lần, và `JoinTransport` lại sau reconnect nên phù hợp. Tôi chưa chạy thử kịch bản refresh token thất bại giữa chừng.
5. **`ComplianceDossierHub`**: BE map sẵn nhưng rỗng, FE không dùng. Giữ nguyên cho đến khi có yêu cầu realtime riêng cho hồ sơ.

---

## 9. Thêm notification mới (BE) và checklist

### Phân loại

- **Persistent**: user cần xem lại trong inbox kể cả khi offline. Dùng `INotificationService.Queue(...)`.
- **Ephemeral**: chỉ đồng bộ UI tức thời, không lưu. Hiện chỉ có `LocationUpdated`. Làm tương tự: thêm method vào interface client của hub, gửi qua service abstraction, **không** tạo `Notification`.

### Các bước cho persistent

1. Xác định Account ID của từng recipient theo business rule (xem mục 5 để dùng lại cùng quy ước người nhận).
2. Chọn `NotificationType` và `NotificationPriority` đúng ngữ nghĩa.
3. Gọi `Queue(...)` trong **cùng transaction** với thay đổi dữ liệu.
4. Điền `Title`, `Message`, `ReferenceType`, `ReferenceId`, `ActionUrl` (dùng `NotificationLinks` để ra URL theo vai trò), `CreatedAt`. `TransportId` tùy chọn.
5. `SaveChangesAsync`, `CommitAsync`, rồi `await notifications.FlushAsync(...)`. Lệnh này no-op trên PostgreSQL nhưng cần cho InMemory/test.

```csharp
notifications.Queue(new NotificationCreateRequest
{
    AccountId = recipientAccountId,
    Type = NotificationType.DOCUMENT,
    Priority = NotificationPriority.HIGH,
    Title = "Document review required",
    Message = "A document requires your attention.",
    ReferenceType = "ComplianceDossier",
    ReferenceId = dossierId,
    ActionUrl = NotificationLinks.Dossier(recipientRole, dossierId),
    CreatedAt = now
});

await db.SaveChangesAsync(cancellationToken);
await transaction.CommitAsync(cancellationToken);
await notifications.FlushAsync(cancellationToken);
```

Nếu cần email kèm theo, thêm qua `OutboxQueue.AddEmail` hoặc `MailRecipients.QueueAsync` trong cùng transaction.

### Checklist BE

- [ ] Xác định persistent hay ephemeral.
- [ ] Xác định đúng recipient Account ID. Không dùng `Clients.All` cho notification cá nhân.
- [ ] Gọi `Queue` trong transaction, không gọi `IHubContext` trong business service.
- [ ] Dùng `NotificationLinks` cho `ActionUrl` để đúng trang theo vai trò.
- [ ] Không gửi EF Entity qua SignalR, dùng DTO.
- [ ] Không để business logic trong Hub.
- [ ] Bổ sung test cho recipient và chuyển trạng thái nếu có logic mới.

### Checklist FE

- [ ] Giữ **một** connection notification dùng chung (qua `RealtimeProvider`).
- [ ] Không tự tạo `HubConnection` ngoài `shared/realtime`.
- [ ] Notification mới không cần handler mới. Chỉ cần feature đăng ký `registerNotificationRoute` nếu `actionUrl` có thể `null`.
- [ ] Gọi REST lấy lại notification khi login và reconnect (đã có trong `RealtimeProvider`).
- [ ] Tracking: `JoinTransport` và tải lại snapshot sau mỗi lần (re)connect.
- [ ] Event ephemeral mới: thêm kiểu vào `RealtimeEventMap`, đăng ký trong `hub.ts`, dùng `useRealtimeEvent`.

---

## 10. User offline, giới hạn, những việc không cần làm

### User offline

```text
User offline
    ↓
Business event xảy ra
    ↓
Notification lưu PENDING; outbox đẩy nhưng không có connection nhận
    ↓
User đăng nhập lại / reconnect
    ↓
FE gọi GET /notifications và unread-count  (RealtimeProvider.syncFromRest)
```

Offline không bị coi là `FAILED`. Với tracking, user chỉ cần `GET /tracking` khi quay lại.

### Giới hạn đã biết

- Tracking chỉ chạy đúng với **một** instance API (mục 4.6).
- `NotificationHub` chưa đóng connection khi token hết hạn. Hub tracking thì có.
- Notification có thể đến trễ tối thiểu khoảng 1 giây do chu kỳ outbox.
- `INCIDENT`, `EMERGENCY_COST`, `CLAIM` chưa có tính năng phát.
- `ComplianceDossierHub` rỗng.

### Những việc FE không cần làm

- Không tự tạo `ConnectionId` mapping.
- Không dùng SignalR làm nguồn dữ liệu lịch sử duy nhất.
- Không đánh dấu `DELIVERED` trước khi nhận event.
- Không đánh dấu `READ` chỉ vì đã nhận event realtime.
- Không gửi Account ID trong request ACK.
- Không kết nối `/hubs/compliance-dossiers`.
- Không lưu hoặc suy ra lịch sử GPS từ `LocationUpdated`. BE không lưu toạ độ.
