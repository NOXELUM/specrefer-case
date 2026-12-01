# ENT-BookingHorse: BookingHorse
Nguồn: archive/split-sources/entities/dictionaryDB-Pegaxus/racehorse_transport_data_dictionary_v10.md:176-186
# 7. `BookingHorse`

**Ý nghĩa bảng:** Bảng trung gian N-N gắn các Horse vào Booking.

| Field | Type | Key | Required | Ý nghĩa |
|---|---|---|---|---|
| `booking_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Booking.booking_id`. |
| `horse_id` | `uuid` | FK | Yes | Khóa ngoại tham chiếu `Horse.horse_id`. |
| `special_handling_notes` | `text` |  | No | Hướng dẫn xử lý/chăm sóc đặc biệt cho Horse trong Booking. |
| `created_at` | `timestamp` |  | Yes | Thời điểm bản ghi được tạo. |

