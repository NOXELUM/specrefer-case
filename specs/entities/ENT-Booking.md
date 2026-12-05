---
id: ENT-Booking
links:
  required_by:
    - ref: UC-08
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-09
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-10
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-11
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-12
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-13
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-14
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-15
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-16
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-17
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-18
      why: "Trường và trạng thái yêu cầu vận chuyển"
    - ref: UC-24
      why: "Chủ sở hữu và tuyến của yêu cầu vận chuyển"
    - ref: UC-26
      why: "Chủ sở hữu và tuyến của yêu cầu vận chuyển"
---
# ENT-Booking: Booking
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:144-175
# 6. `Booking`

**Ý nghĩa bảng:** Yêu cầu vận chuyển do Customer tạo trước khi hình thành chuyến Transport thực tế.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `booking_id` | `uuid` | PK | No | Khóa chính định danh duy nhất bản ghi `Booking`. |
| `booking_code` | `varchar(50)` |  | Yes | Mã nghiệp vụ duy nhất của `Booking`. |
| `customer_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Customer.customer_id`. |
| `assigned_employee_id` | `uuid` | FK | No | Employee đang được phân công phụ trách Booking; có thể NULL trước khi được assign. |
| `status` | `booking_status` |  | Yes | Trạng thái hiện tại của bản ghi theo enum tương ứng của bảng. Enum `booking_status`: PENDING, APPROVED, REJECTED, CANCELLED. |
| `origin_address` | `varchar(500)` |  | Yes | Địa chỉ xuất phát theo yêu cầu Booking. |
| `origin_country` | `varchar(100)` |  | Yes | Quốc gia xuất phát theo Booking. |
| `destination_address` | `varchar(500)` |  | Yes | Địa chỉ đích theo Booking. |
| `destination_country` | `varchar(100)` |  | Yes | Quốc gia đích theo Booking. |
| `origin_latitude` | `decimal(10,4)` |  | No | Vĩ độ điểm xuất phát Customer chọn trên bản đồ (V9). NULL với Booking tạo trước V9. |
| `origin_longitude` | `decimal(10,4)` |  | No | Kinh độ điểm xuất phát; luôn đi cùng `origin_latitude`. |
| `destination_latitude` | `decimal(10,4)` |  | No | Vĩ độ điểm đích Customer chọn trên bản đồ (V9). |
| `destination_longitude` | `decimal(10,4)` |  | No | Kinh độ điểm đích; luôn đi cùng `destination_latitude`. |
| `requested_departure_date` | `date` |  | Yes | Ngày Customer mong muốn khởi hành. |
| `requested_arrival_date` | `date` |  | No | Ngày Customer mong muốn đến nơi. |
| `special_requirements` | `text` |  | No | Các yêu cầu vận chuyển đặc biệt của Booking. |
| `customer_note` | `text` |  | No | Ghi chú do Customer cung cấp. |
| `submitted_at` | `timestamp` |  | No | Thời điểm Customer gửi Booking để hệ thống xử lý. |
| `approved_at` | `timestamp` |  | No | Thời điểm được phê duyệt. |
| `rejected_at` | `timestamp` |  | No | Thời điểm bị từ chối. |
| `cancelled_at` | `timestamp` |  | No | Thời điểm nghiệp vụ/bản ghi bị hủy. |
| `rejection_reason` | `text` |  | No | Lý do bị từ chối. |
| `cancellation_reason` | `text` |  | No | Lý do hủy. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |
| `updated_at` | `timestamp` |  | Yes | Thời điểm bản ghi được cập nhật gần nhất. |

