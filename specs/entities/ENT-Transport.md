---
id: ENT-Transport
links:
  required_by:
    - ref: UC-12
      why: "Trạng thái chuyến sau duyệt Booking"
    - ref: UC-15
      why: "Trạng thái chuyến sau duyệt Booking"
    - ref: UC-18
      why: "Trạng thái chuyến sau duyệt Booking"
    - ref: UC-24
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: UC-34
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: UC-35
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: UC-36
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: UC-37
      why: "Trạng thái và phân công chuyến vận chuyển"
    - ref: UC-38
      why: "Trạng thái và phân công chuyến vận chuyển"
---
# ENT-Transport: Transport
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:204-221
# 9. `Transport`

**Ý nghĩa bảng:** Chuyến vận chuyển thực tế được tạo từ một Booking đã được chấp nhận.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `transport_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Transport`. |
| `transport_code` | `varchar(50)` |  | Yes | Mã nghiệp vụ duy nhất của `Transport`. |
| `booking_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Booking.booking_id`. |
| `status` | `transport_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `transport_status`: CREATED, PLANNING, READY, IN_TRANSIT, COMPLETED, CANCELLED. |
| `actual_departure_at` | `timestamp` |  | No | Thời điểm khởi hành thực tế. |
| `actual_arrival_at` | `timestamp` |  | No | Thời điểm đến thực tế. |
| `completed_at` | `timestamp` |  | No | Thời điểm hoàn thành. |
| `cancelled_at` | `timestamp` |  | No | Thời điểm nghiệp vụ/bản ghi bị hủy. |
| `cancellation_reason` | `text` |  | No | Lý do hủy. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

