---
id: BR-BOOKING-02
links:
  required_by:
  - ref: UC-08
    why: Giới hạn một đến chín ngựa mỗi Booking
  - ref: UC-10
    why: Giới hạn một đến chín ngựa mỗi Booking
  - ref: UC-15
    why: Giới hạn một đến chín ngựa mỗi Booking
  - ref: UC-18
    why: Báo giá giới hạn một đến chín ngựa
  - ref: UC-53
    why: Giới hạn sức chứa xe 2 đến 9 ngựa
  - ref: UC-54
    why: Giới hạn sức chứa xe 2 đến 9 ngựa
  - ref: UC-55
    why: Giới hạn sức chứa xe 2 đến 9 ngựa
  - ref: API-F3-VEHICLE
    why: Giới hạn sức chứa xe 2 đến 9 ngựa
  related:
  - ref: BR-022
    why: Giới hạn 1 đến 9 ngựa mỗi booking
---
# BR-BOOKING-02: Giới hạn Số lượng Ngựa mỗi Booking & Sức chứa Phương tiện (Capacity Constraint)
Nguồn: archive/split-sources/business-rules/business-rules.md:205-208
### BR-BOOKING-02: Giới hạn Số lượng Ngựa mỗi Booking & Sức chứa Phương tiện (Capacity Constraint)
* Mỗi yêu cầu vận chuyển (`Booking`) được phép đăng ký từ **1 đến 9 cá thể ngựa** (phê duyệt yêu cầu tối thiểu 1 ngựa, tối đa 9 ngựa để khớp với giới hạn sức chứa xe chuyên dụng cao nhất Tier L 7–9 ngựa; phân cấp báo giá Tier S: 1–3 ngựa, Tier M: 4–6 ngựa, Tier L: 7–9 ngựa). Một xe tải chuyên dụng (`Horse Truck`) có cấu hình sức chứa khai báo trong đội xe từ 2 đến 9 cá thể ngựa.
* Tuyệt đối không xếp chung ngựa đực giống (Stallions) cạnh ngựa cái (Mares) mà không có vách ngăn kiên cố cách ly tối thiểu 1 ô chuồng trống hoặc chuồng ngăn cách âm.

