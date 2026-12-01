# BE đã sửa ngày 04/11/2026 và việc FE cần làm

> **Phạm vi:** 4 thay đổi ở BE (`pegaxus-be`) theo yêu cầu ngày 04/11/2026. Chi tiết contract đã cập nhật ở `flow3.md` (RP3, RP5, RP7, TP1, TP4) và `flow6.md` (R30). File này chỉ gom lại để FE biết **BE đổi gì** và **FE phải làm gì**.
> **Trạng thái BE:** đã code, đã có test (toàn bộ suite 2525 pass, 0 fail; test Postgres bị bỏ qua vì chưa chạy Docker). Chưa deploy; migration chạy khi API khởi động.

## 1. Tóm tắt

| # | BE đổi gì | Field / mã lỗi / sự kiện mới | FE cần làm |
| - | --------- | ---------------------------- | ---------- |
| 1 | Hủy RoutePlan thì TS được gán nhận thông báo và sự kiện realtime | Sự kiện SignalR `RoutePlanCancelled` | Lắng nghe sự kiện, tải lại chi tiết và danh sách |
| 2 | TS chỉ review được plan PRIMARY/BACKUP đã **gửi review** | Field mới `submittedForReviewAt` ở RP3; lỗi `409 ROUTE_PLAN_NOT_SUBMITTED` | Đọc thêm `submittedForReviewAt`, chỉ hiện nút "Review Legal Feasibility" khi khác `null` |
| 3 | `plannedStartAt` của Transport Plan được kiểm | `400 PLANNED_START_IN_PAST`, `400 PLANNED_START_TOO_EARLY` | Giới hạn ô chọn ngày, hiện lỗi BE |
| 4 | `dueDate` của hóa đơn phải theo thứ tự giữa các hóa đơn | `400 VALIDATION_ERROR` ở field `dueDate` (R30) | Giới hạn ô chọn ngày theo hạn hóa đơn trước, hiện lỗi BE |

## 2. Chi tiết từng thay đổi

### 2.1. `RoutePlanCancelled` (RP5 `POST /route-plans/{id}/cancel`)

**BE làm:** sau khi hủy **commit thành công**:
- Tạo thông báo web (loại `ROUTE`, ưu tiên `HIGH`) cho các TS được gán vào TransportPlan, `actionUrl` vào trang RoutePlan đã hủy. Thông báo đi qua `ReceiveNotification` như các thông báo khác.
- Phát sự kiện `RoutePlanCancelled` trên hub `/hubs/notifications` (cùng kết nối `ReceiveNotification`), **chỉ tới các TS được gán**. Không gửi Customer. Hủy thất bại thì không phát gì. Lỗi gửi realtime chỉ ghi log, việc hủy vẫn thành công. Áp dụng cho PRIMARY, BACKUP và RETURN.

**Payload** (camelCase):

```json
{
  "routePlanId": "uuid",
  "transportPlanId": "uuid",
  "routeType": "BACKUP",
  "cancelledAt": "2026-11-04T08:00:00Z"
}
```

**FE cần làm:**
1. Đăng ký handler tên **`RoutePlanCancelled`** trên kết nối `/hubs/notifications` đang dùng cho thông báo.
2. `routePlanId`: nếu người dùng đang mở chính RoutePlan đó thì tải lại chi tiết (RP3) và hiện trạng thái `CANCELLED`, ẩn nút "Review Legal Feasibility".
3. `transportPlanId`: tải lại danh sách RoutePlan (RP2) của TransportPlan để dòng BACKUP đã hủy biến mất, không cần reload trang.

Ví dụ:

```ts
connection.on("RoutePlanCancelled", (event: {
  routePlanId: string
  transportPlanId: string
  routeType: "PRIMARY" | "BACKUP" | "RETURN"
  cancelledAt: string
}) => {
  queryClient.invalidateQueries({ queryKey: ["route-plan", event.routePlanId] })
  queryClient.invalidateQueries({ queryKey: ["route-plans", event.transportPlanId] })
})
```

(Tên query key chỉ là ví dụ; dùng key thật của FE.)

### 2.2. `submittedForReviewAt` (RP3, RP7)

**Vấn đề cũ:** plan chỉ có trạng thái `DRAFT`, nên TS thấy nút "Review Legal Feasibility" và review được cả plan RC **chưa gửi** (ví dụ gửi bị lỗi).

**BE làm:**
- Thêm cột `RoutePlan.submitted_for_review_at` (migration `AddRoutePlanSubmittedForReviewAt`).
- Ghi giá trị khi tạo hoặc sửa với `action = SUBMIT_FOR_LEGAL_REVIEW`. Sửa với `SAVE_DRAFT` **giữ nguyên** giá trị (đổi từ 05/11/2026; trước đó xóa về `null`). Giá trị chỉ bị xóa khi TS trả kết quả (`isFeasible` true hoặc false); sau `false`, RC phải sửa rồi gửi lại. Từ 05/11/2026 BE trả thêm `legalReviewRequested` (boolean) và `legalReviewRequestedAt` ở mọi response chứa Route Plan; `submittedForReviewAt` vẫn giữ.
- RP7 (`POST /route-plans/{id}/legal-review`) trả **`409 ROUTE_PLAN_NOT_SUBMITTED`** ("The route plan has not been submitted for legal review") khi PRIMARY hoặc BACKUP chưa gửi. `RETURN` không áp dụng.
- RP3 trả thêm **`submittedForReviewAt`** (ISO 8601 UTC, `null` = chưa gửi).

**FE cần làm:**
1. Thêm `submittedForReviewAt?: string | null` vào kiểu `RoutePlan` (`src/features/route-plan/types.ts`) và vào schema nếu FE parse chặt.
2. Điều kiện hiện nút "Review Legal Feasibility" (`src/features/route-view/components/RouteManagementActions.tsx`, biến `canReview`): thêm `plan.submittedForReviewAt != null` cho PRIMARY và BACKUP. RETURN giữ nguyên điều kiện cũ.
3. Với RC: nếu `submittedForReviewAt` khác `null` thì hiện "Đã gửi review lúc …"; nếu `null` thì hiện nút "Submit for legal review".
4. Xử lý `409 ROUTE_PLAN_NOT_SUBMITTED`: hiện thông báo plan chưa được gửi và tải lại chi tiết.
5. **Dữ liệu cũ:** plan `DRAFT` tạo trước ngày này có `submittedForReviewAt = null`, nên RC phải bấm gửi lại. Báo tester biết.

### 2.3. Kiểm `plannedStartAt` của Transport Plan (TP1 tạo, TP4 sửa)

**BE làm:** `plannedStartAt`
- Không được ở quá khứ: `400 PLANNED_START_IN_PAST`.
- Không được sớm hơn ngày tạo booking cộng 3 tuần (booking nội địa, hai nước giống nhau) hoặc cộng 2 tháng (quốc tế): `400 PLANNED_START_TOO_EARLY`. Mốc tính từ **ngày tạo booking**, không phải hôm nay. Không có ngày muộn nhất.
- Khi sửa (TP4) chỉ kiểm nếu request **đổi** `plannedStartAt`.

**FE cần làm:**
1. Ô chọn `plannedStartAt` (`src/features/transport-plan/components/TransportPlanMetadataForm.tsx`, `schedule-validation.ts`): đặt ngày nhỏ nhất theo quy tắc trên. Nếu API booking chưa trả ngày tạo booking thì báo BE, trong lúc đó FE chỉ chặn quá khứ và hiện lỗi BE.
2. Map hai mã lỗi sang thông báo dễ hiểu; có thể hiện luôn `message` BE trả (đã ghi ngày sớm nhất cho `PLANNED_START_TOO_EARLY`).

### 2.4. Thứ tự hạn thanh toán hóa đơn (IV2 tạo, IV3 sửa, quy tắc R30)

**BE làm:** `dueDate` phải **sau** hạn của hóa đơn đứng trước (so theo ngày UTC, nghiêm ngặt, bỏ qua hóa đơn `CANCELLED` và hóa đơn chưa có hạn):

| Loại | Phải sau hạn của |
| ---- | ---------------- |
| `DEPOSIT` | `QUOTATION` |
| `FINAL` | `DEPOSIT`; nếu không có thì `QUOTATION` |
| `SUPPLEMENTARY` | hạn lớn nhất của `QUOTATION` và `DEPOSIT` |
| `CREDIT_NOTE` | `FINAL` |

Trong chuỗi `QUOTATION` < `DEPOSIT` < `FINAL` còn kiểm chiều ngược lại: hạn của hóa đơn đứng trước phải **trước** hạn của hóa đơn đứng sau.

Lỗi: `400 VALIDATION_ERROR`, `errors[]` có `{ "field": "dueDate", "message": "Due date must be after the DEPOSIT invoice due date (INV-…, 2026-11-15)." }` (hoặc "…must be before…").

**FE cần làm:**
1. Form tạo/sửa hóa đơn: đặt ngày nhỏ nhất của `dueDate` bằng ngày sau hạn của hóa đơn đứng trước (lấy từ danh sách hóa đơn của booking, IV4/IV5), và ngày lớn nhất bằng ngày trước hạn của hóa đơn đứng sau với chuỗi `QUOTATION`/`DEPOSIT`.
2. Hiện lỗi BE ngay dưới ô `dueDate` (field `dueDate` trong `errors[]`).

## 3. Việc FE khác tìm thấy khi kiểm tra (BE không đổi)

| Việc | Vị trí FE | Ghi chú |
| ---- | --------- | ------- |
| Edit RoutePlan BACKUP bị `Cannot read properties of undefined (reading 'flatMap')` | `route-plan/pages/EditRoutePlanPage.tsx` dòng 122 | API danh sách (RP2) không có `segments`. Cần gọi RP3 theo `primary.routePlanId` để lấy chi tiết PRIMARY. |
| Edit RoutePlan mất xe, nút luôn "Assign vehicle" | `EditRoutePlanPage.tsx` (`routeFromSegment`), `RoutePlanBuilder.tsx` dòng 272 | Dựng lại segment không mang `vehicleIds`, nhà cung cấp, giờ, note. Lưu lại sẽ ghi đè xe thành rỗng. Cần nạp từ `plan.segments`. Nhãn "Change vehicle"/"Assign vehicle" đã có ở `RoutePlanBuilderParts.tsx` dòng 576. |
| TS bấm FEASIBLE trên plan đã hủy thấy câu về "Vehicles can only be changed…" | `route-plan/constants.ts` dòng 29 | `INVALID_ROUTE_PLAN_STATUS` dùng chung nhiều API; FE nên hiện `message` của BE (ví dụ "…in CANCELLED status") thay vì câu cố định. |
| "Mark dossier ready for submission" báo `MUTATION_OUTCOME_UNKNOWN` | `dossier/schemas.ts` dòng 432 | FE bắt `value` phải là `null`, BE trả object `DossierReadinessResponse`. BE có thể đã lưu thành công. |
| "Đánh dấu tất cả bình thường" (Escort) lỗi | `horse-health/services.ts` dòng 167 | BE trả `{ transportId, logType, createdCount, logs[] }`, FE parse như một log đơn. |
| "Unable to load horse health overview" | `horse-health/schemas.ts` dòng 36 | `latestLog` BE trả không có `horse` và `hasPhoto`, FE bắt buộc cả hai. |

## 4. Không đổi trong đợt này

- Thông báo cho Customer khi TS duyệt PRIMARY/RETURN: **giữ nguyên** (đã gửi, nhắc upload giấy tờ).
- Handover chặng đầu: **giữ nguyên**. BE chỉ tạo bản ghi khi có người bấm Start/Schedule; bảng trống cho tới lúc đó.

## 5. Chi tiết BE (để review)

| Nội dung | File chính |
| -------- | ---------- |
| Kiểm `plannedStartAt`, helper `DepartureLeadTime` dùng chung với booking | `TransportPlanService/Plans.cs`, `Common/DepartureLeadTime.cs`, `BookingService/Lifecycle.cs` |
| Thứ tự hạn hóa đơn | `InvoiceService/DueDates.cs`, `InvoiceService/Commands.cs` |
| Đã gửi review: cột, set/xóa, chặn RP7, trả ở RP3 | `Repository/Entities/RoutePlan.cs`, migration `20261104071145_AddRoutePlanSubmittedForReviewAt`, `RoutePlanService/Plans.cs`, `LegalReview.cs`, `Mapping.cs`, `Response.cs` |
| Thông báo và sự kiện hủy RoutePlan | `RoutePlanService/Plans.cs` (`CancelAsync`), `IRoutePlanRealtimeService.cs`, `API/Hubs/SignalRRoutePlanRealtimeService.cs`, `API/Hubs/INotificationClient.cs` |

Test mới: `TransportPlanPlannedStartTests`, `InvoiceDueDateOrderTests`, `RoutePlanCancelAndSubmitTests`, `RoutePlanCancelledHubTests`. Các test cũ chỉ đổi dữ liệu mẫu (ngày bắt đầu plan, `submittedForReviewAt` của fixture, hạn hóa đơn).
