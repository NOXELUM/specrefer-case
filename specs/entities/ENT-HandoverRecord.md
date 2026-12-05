# ENT-HandoverRecord: HandoverRecord
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:437-489
# 20. `HandoverRecord`

**Ý nghĩa bảng:** HandoverRecord: Một lần bàn giao trong Transport. from_type/to_type xác định bên giao/nhận là CUSTOMER, EMPLOYEE hay PROVIDER (đối tác vận chuyển); from/to_route_plan_route_id xác định chặng vừa kết thúc và chặng tiếp theo.

**Business rule quan trọng:**

- `from_type = CUSTOMER` ⇒ `from_customer_id` có giá trị và `from_employee_id = NULL`; nếu `EMPLOYEE` thì ngược lại.
- `to_type = CUSTOMER` ⇒ `to_customer_id` có giá trị và `to_employee_id = NULL`; nếu `EMPLOYEE` thì ngược lại.
- **V9:** `from_type`/`to_type = PROVIDER` ⇒ chỉ `from_transport_provider_id`/`to_transport_provider_id` có giá trị (mỗi bên đúng một trong ba id: customer, employee, provider). Quy tắc XOR do backend kiểm tra.
- Nếu cả `from_route_plan_route_id` và `to_route_plan_route_id` đều có giá trị: hai chặng phải thuộc cùng `RoutePlan` và `to.sequence_no = from.sequence_no + 1`.
- Với bàn giao Employee → Employee, Employee bên giao/nhận phải khớp Driver của chặng from/to tương ứng.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `handover_record_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `HandoverRecord`. |
| `transport_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Transport.transport_id`. |
| `handover_code` | `varchar(50)` |  | Yes | Mã nghiệp vụ duy nhất của `HandoverRecord`. |
| `sequence_no` | `int` |  | Yes | Thứ tự lần bàn giao trong cùng Transport. |
| `handover_type` | `handover_type` |  | Yes | Loại bàn giao: pickup, transfer, border handover, carrier handover, delivery hoặc khác. Enum `handover_type`: PICKUP, TRANSFER, BORDER_HANDOVER, CARRIER_HANDOVER, DELIVERY, OTHER. |
| `status` | `handover_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `handover_status`: PLANNED, IN_PROGRESS, COMPLETED, CANCELLED. |
| `planned_handover_at` | `timestamp` |  | No | Thời điểm dự kiến thực hiện bàn giao. |
| `actual_handover_at` | `timestamp` |  | No | Thời điểm bàn giao thực tế. |
| `from_type` | `handover_party_type` |  | Yes | Loại bên giao: CUSTOMER, EMPLOYEE hoặc PROVIDER (V9). Enum `handover_party_type`: CUSTOMER, EMPLOYEE, PROVIDER. |
| `to_type` | `handover_party_type` |  | Yes | Loại bên nhận: CUSTOMER, EMPLOYEE hoặc PROVIDER (V9). Enum `handover_party_type`: CUSTOMER, EMPLOYEE, PROVIDER. |
| `from_customer_id` | `uuid` | FK | No | Customer bên giao; chỉ dùng khi from_type=CUSTOMER. |
| `from_employee_id` | `uuid` | FK | No | Employee bên giao; chỉ dùng khi from_type=EMPLOYEE. |
| `to_customer_id` | `uuid` | FK | No | Customer bên nhận; chỉ dùng khi to_type=CUSTOMER. |
| `to_employee_id` | `uuid` | FK | No | Employee bên nhận; chỉ dùng khi to_type=EMPLOYEE. |
| `from_transport_provider_id` | `uuid` | FK | No | TransportProvider bên giao; chỉ dùng khi from_type=PROVIDER (V9). |
| `to_transport_provider_id` | `uuid` | FK | No | TransportProvider bên nhận; chỉ dùng khi to_type=PROVIDER (V9). |
| `from_route_plan_route_id` | `uuid` | FK | No | Chặng vừa kết thúc trước bàn giao. NULL ở pickup đầu chuyến. |
| `to_route_plan_route_id` | `uuid` | FK | No | Chặng tiếp theo sau bàn giao. NULL ở delivery cuối chuyến. |
| `from_party_name` | `varchar(200)` |  | No | Tên hiển thị/snapshot của bên giao tại thời điểm bàn giao. |
| `from_contact_name` | `varchar(150)` |  | No | Tên người liên hệ phía giao. |
| `from_contact_phone` | `varchar(30)` |  | No | Số điện thoại liên hệ phía giao. |
| `to_party_name` | `varchar(200)` |  | No | Tên hiển thị/snapshot của bên nhận tại thời điểm bàn giao. |
| `to_contact_name` | `varchar(150)` |  | No | Tên người liên hệ phía nhận. |
| `to_contact_phone` | `varchar(30)` |  | No | Số điện thoại liên hệ phía nhận. |
| `location_name` | `varchar(200)` |  | No | Tên địa điểm. |
| `address` | `varchar(500)` |  | No | Địa chỉ chi tiết. |
| `country` | `varchar(100)` |  | No | Quốc gia. |
| `horse_condition_note` | `text` |  | No | Ghi chú tình trạng Horse tại thời điểm bàn giao. |
| `document_handover_note` | `text` |  | No | Ghi chú về giấy tờ được bàn giao. |
| `equipment_handover_note` | `text` |  | No | Ghi chú về thiết bị/vật dụng được bàn giao. |
| `discrepancy_note` | `text` |  | No | Ghi nhận sai lệch/bất thường phát hiện khi bàn giao. |
| `sender_signature_url` | `varchar(500)` |  | No | URL chữ ký/hình ảnh xác nhận của bên giao. |
| `receiver_signature_url` | `varchar(500)` |  | No | URL chữ ký/hình ảnh xác nhận của bên nhận. |
| `completed_at` | `timestamp` |  | No | Thời điểm hoàn thành. |
| `cancelled_at` | `timestamp` |  | No | Thời điểm nghiệp vụ/bản ghi bị hủy. |
| `cancellation_reason` | `text` |  | No | Lý do hủy. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

