# Hủy Booking `APPROVED` và các thứ bị kéo theo

> Ngày: 25/10/2026 · Dành cho: BE và FE · Nguồn: `BookingService/Negotiation.cs`, `BookingService/Cancellation.cs`
> Test: `Pegaxus.Service.Test/Booking/BookingCancellationCascadeTests.cs`

## 1. Tóm tắt

Khi Logistics Manager (LM) hủy một Booking đã `APPROVED`, hệ thống **tự đóng toàn bộ những gì đã lập cho chuyến đó** trong cùng một transaction: kế hoạch vận chuyển, lộ trình, hồ sơ pháp lý, yêu cầu giấy tờ, biên bản bàn giao chưa ký, hóa đơn chưa trả, và trả xe về kho. Trước đây chỉ Transport và hồ sơ chính (MAIN) bị đóng, còn lại giữ nguyên trạng thái "sống".

**Chuyến đã lên đường thì không hủy được.** Khi Transport đang `IN_TRANSIT` hoặc đã `COMPLETED`, BE từ chối. Muốn kết thúc sớm thì tạo tuyến RETURN và cho chuyến quay về (luồng Flow 5).

**Tiền đã trả không hoàn.** Hóa đơn đã `PAID`, `PARTIALLY_PAID` hoặc đang có thanh toán giữ nguyên.

## 2. API

`PATCH /api/v1/bookings/{bookingId}/negotiated-status` · Quyền: Logistics Manager · Không đổi route, verb, body.

Request:

```json
{ "status": "CANCELLED", "reason": "Khách bỏ chuyến" }
```

| Trường | Ghi chú |
|---|---|
| `status` | `CANCELLED` (trạng thái hủy sau đàm phán B12; không còn sử dụng trạng thái `DRAFT` trên Booking) |
| `reason` | Bắt buộc (tối thiểu 10 ký tự, tối đa 2000 ký tự). Được ghi vào Booking, Transport, các bản ghi bị đóng và thông báo |

Response `200` (không đổi):

```json
{ "bookingId": "...", "status": "CANCELLED", "complianceDossierId": "...", "dossierStatus": "CLOSED", "reason": "Khách bỏ chuyến" }
```

Điều kiện: Booking đang `APPROVED`, ngoài ra báo `409 INVALID_BOOKING_STATUS`.

### Lỗi mới

| HTTP | `errorCode` | Khi nào |
|---|---|---|
| 409 | `TRANSPORT_ALREADY_DEPARTED` | Transport đang `IN_TRANSIT` hoặc `COMPLETED`. Không đổi gì trong DB. FE nên báo "Chuyến đã khởi hành, hãy tạo tuyến RETURN" |

Các lỗi cũ giữ nguyên (`BOOKING_NOT_FOUND`, `INVALID_BOOKING_STATUS`, validation `400`, `403` nếu không phải LM).

## 3. Bảng kéo theo khi `CANCELLED`

Chỉ áp dụng cho Booking `APPROVED` bị LM hủy. Customer hủy Booking `PENDING` thì chưa có Transport nên không có gì để kéo theo.

| Đối tượng | Trạng thái sau khi hủy | Ghi chú |
|---|---|---|
| Booking | `CANCELLED` | Ghi `cancelledAt`, `cancellationReason`, lịch sử |
| Transport | `CANCELLED` | Ghi `cancelledAt`, `cancellationReason` (đã có từ trước) |
| Dossier `MAIN` | `CLOSED` | Khóa ghi vĩnh viễn qua write guard của CDos/Booking (không xóa mềm `DossierRequirement`) |
| Dossier `EXTRA` | `CLOSED` | Mới. Cùng cách xử lý với MAIN |
| DocumentRequest đang `OPEN` | `CANCELLED` | Mới. Ghi lý do và giờ hủy |
| TransportPlan (chưa `COMPLETED`/`CANCELLED`) | `CANCELLED` | Mới. Trước đây không có chỗ nào đặt trạng thái này |
| RoutePlan chưa kết thúc | `CANCELLED` | Mới. Gồm `DRAFT`, `CONFIRMED`, các trạng thái chờ duyệt. Ghi chú `Cancelled: <lý do>` vào `routeNote`. Plan đã `COMPLETED`, `CANCELLED`, `REJECTED_BY_MANAGER` giữ nguyên |
| Biên bản bàn giao `PLANNED`/`IN_PROGRESS` | `CANCELLED` | Mới. Bản đã `COMPLETED` giữ nguyên |
| Hóa đơn `DRAFT`/`ISSUED`/`OVERDUE` chưa có biên lai | `CANCELLED` | Mới. Lý do `Booking cancelled: <lý do>`, có dòng lịch sử hóa đơn loại `CANCEL` |
| Xe đang `ASSIGNED` của các plan bị hủy | `AVAILABLE` | Mới. Chỉ khi không Route Plan `CONFIRMED`/`ACTIVE` của chuyến khác còn giữ xe đó |

### Giữ nguyên, không đổi

| Đối tượng | Lý do |
|---|---|
| Hóa đơn `PAID`, `PARTIALLY_PAID` | Tiền đã trả không hoàn (quyết định nghiệp vụ). Không đánh dấu "cần hoàn tiền" |
| Hóa đơn `ISSUED`/`OVERDUE`/`DRAFT` đã có biên lai `CONFIRMED` hoặc `PENDING` | Tránh hủy khi khách đã trả hoặc đang trả dở. Nếu thanh toán đang xử lý thì IPN vẫn vào được hóa đơn |
| Xe `IN_USE` | Chuyến chưa đi nên hiếm khi gặp. Không đụng |
| `EmployeeTransportPlan` (nhân sự được gán) | Giữ làm lịch sử. Người trong kế hoạch nhận thông báo hủy |
| Sự cố (`IncidentReport`) đang mở | Là hồ sơ ghi nhận, để nguyên |
| Claim, hóa đơn, biên bản đã hoàn tất | Hồ sơ lịch sử |

## 4. Thông báo

| Người nhận | Kênh | Ghi chú |
|---|---|---|
| Customer | thông báo + mail | `HIGH` (đã có từ trước) |
| Transport Specialist của kế hoạch | thông báo + mail | Đã có từ trước |
| Route Coordinator, tài xế, hộ tống, LM được gán vào kế hoạch | thông báo trong ứng dụng | Mới, `HIGH`, tiêu đề "Booking cancelled", link tới Booking |

Không gửi mail riêng cho từng hóa đơn bị hủy. Customer đã có mail "Booking cancelled".

## 5. Cách BE đảm bảo nhất quán

- Toàn bộ trong một transaction. Booking bị khóa dòng trước (như cũ), sau đó Transport, TransportPlan, RoutePlan (theo id tăng dần) và các xe (theo id tăng dần).
- Kiểm trạng thái Transport sau khi khóa dòng Transport, nên một biên bản `PICKUP` hoàn tất cùng lúc không lọt qua kiểm tra.
- Nếu kiểm tra `TRANSPORT_ALREADY_DEPARTED` thất bại, không có gì bị ghi.

## 6. Cho FE

1. **Màn hủy Booking của LM** (`negotiated-status`): bắt lỗi `409 TRANSPORT_ALREADY_DEPARTED`, hiện thông báo hướng dẫn tạo tuyến RETURN. Có thể ẩn hoặc vô hiệu nút hủy khi Transport `IN_TRANSIT`/`COMPLETED` (trạng thái Transport lấy từ chi tiết Booking hoặc Transport).
2. Nên cảnh báo trước khi xác nhận hủy: kế hoạch, lộ trình, hồ sơ, hóa đơn chưa trả sẽ bị đóng; **tiền đã trả không hoàn**.
3. Sau khi hủy, các màn danh sách và chi tiết sẽ thấy: Transport/TransportPlan/RoutePlan `CANCELLED`, dossier `CLOSED`, hóa đơn chưa trả `CANCELLED`, biên bản bàn giao chờ `CANCELLED`. Các màn cần xử lý đúng các trạng thái này (không cho thao tác tiếp, ví dụ không cho gán nhân sự hay tạo hóa đơn).
4. Trạng thái `CANCELLED` của TransportPlan là mới xuất hiện trong dữ liệu thực. Màn nào đang lọc hoặc đặt màu theo trạng thái TransportPlan cần có nhánh `CANCELLED`.

## 7. Chưa nằm trong phạm vi

- Hủy riêng lẻ một TransportPlan hay RoutePlan (RoutePlan chỉ hủy được khi `DRAFT`) và nhả xe, nhân sự khi đó.
- Khóa tài khoản nhân viên đang nằm trong kế hoạch chưa xong (hiện không bị chặn).
- Luồng hoàn tiền cọc (không làm theo quyết định nghiệp vụ — tiền cọc và hóa đơn đã thanh toán không được hoàn lại).
- Trạng thái `DRAFT` trên Booking (không tồn tại trong hệ thống; mọi chỉnh sửa khi `PENDING` giữ nguyên `PENDING`, đơn `APPROVED` chỉ xử lý hủy đàm phán sang `CANCELLED`).
