# ENT-EmergencyCostRequest: EmergencyCostRequest
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:599-623
# 25. `EmergencyCostRequest`

**Ý nghĩa bảng:** Yêu cầu phê duyệt chi phí khẩn cấp phát sinh từ Incident.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `emergency_cost_request_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `EmergencyCostRequest`. |
| `incident_report_id` | `uuid` | FK | Yes | IncidentReport làm phát sinh khoản chi phí khẩn cấp. |
| `requested_by_employee_id` | `uuid` | FK | Yes | Employee đã đề xuất yêu cầu chi phí; dữ liệu cũ được backfill từ `IncidentReport.employee_id`. |
| `request_code` | `varchar(50)` |  | Yes | Mã yêu cầu bổ sung/sửa giấy tờ. |
| `category` | `emergency_cost_category` |  | Yes | Nhóm chi phí khẩn cấp như veterinary, medication, repair, towing, route change... Enum `emergency_cost_category`: VETERINARY, MEDICATION, VEHICLE_REPAIR, TOWING, REPLACEMENT_VEHICLE, EMERGENCY_STABLE, ROUTE_CHANGE, ACCOMMODATION, OTHER. |
| `description` | `text` |  | Yes | Mô tả chi tiết. |
| `requested_amount` | `decimal(18,2)` |  | Yes | Số tiền được yêu cầu phê duyệt. |
| `currency` | `varchar(3)` |  | Yes | Mã tiền tệ, thường theo chuẩn 3 ký tự như USD/VND. |
| `status` | `emergency_cost_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `emergency_cost_status`: PENDING, APPROVED, REJECTED, CANCELLED. |
| `invoice_required` | `boolean` |  | Yes | Có cần hóa đơn VAT hay không. Mặc định `false`. |
| `receipt_status` | `emergency_receipt_status` |  | Yes | Trạng thái chứng từ chi phí. Enum: NOT_REQUIRED, PENDING, SUBMITTED, APPROVED, REJECTED. Mặc định `NOT_REQUIRED`. |
| `justification` | `text` |  | Yes | Giải trình/lý do phát sinh yêu cầu. |
| `requested_at` | `timestamp` |  | Yes | Thời điểm yêu cầu được tạo/gửi. |
| `approved_amount` | `decimal(18,2)` |  | No | Số tiền thực tế được phê duyệt. |
| `cancelled_at` | `timestamp` |  | No | Thời điểm nghiệp vụ/bản ghi bị hủy. |
| `cancellation_reason` | `text` |  | No | Lý do hủy. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

