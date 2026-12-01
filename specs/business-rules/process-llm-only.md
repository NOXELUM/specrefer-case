PROCESS: Vận chuyển ngựa đua xuyên quốc gia
ROLES: CUS=Khách | MGR=Logistics Manager | TS=Transport Specialist | RC=Route Coordinator
NOTE: Driver/Escort không có lane; MGR phân công.
DEF:
- Duyệt booking = công ty nhận, xác nhận khả thi, bắt đầu thực hiện
- TransportPlan: cố định sau khi lập
- RoutePlan backup: chỉ cho điểm dễ sự cố
- Giá gồm: vận chuyển, kiểm dịch, giấy phép, nhân công, chăm ngựa, chuồng, phương tiện, dự phòng; chốt chính thức ở S12
- Incident: mọi kích hoạt dự phòng và sự cố; công ty ứng chi phí; ghi chứng từ

FLOW (X->Y = chuyển bước; G = cổng quyết định):
S1 CUS: tạo booking (ngựa, đi, đến, ngày, SL) -> S2
S2 MGR: ước tính khả thi -> G1
G1 MGR duyệt? Y->S3 | N->END(từ chối)
S3 MGR: lập TransportPlan + hóa đơn báo giá -> S4
S4 CUS: đồng ý + đặt cọc -> S5
S5 MGR: xác nhận nhận cọc -> FORK
FORK(song song): S6a RC: lập RoutePlan chính + dự phòng | S6b TS: lập sẵn giấy tờ chắc chắn cần
JOIN(chờ cả 2) -> S7
S7 TS: lập Dossier (phần chung + riêng chính + riêng dự phòng) -> S8
S8 TS: đề nghị CUS cung cấp hồ sơ -> S9
S9 CUS: cung cấp hồ sơ -> G2
G2 TS đúng ý? N->S8 | Y->S10
S10 TS: nộp hồ sơ (chính + dự phòng) -> G3
G3 xin được hết? Y->S12 | N->S11 | hết cách->S11x
S11 RC: đổi RoutePlan tại điểm bị từ chối -> S10
S11x MGR: báo CUS, hoàn tiền theo hợp đồng -> END(hủy)
S12 TS+RC: trình MGR; MGR duyệt + chốt giá chính thức -> S13
S13 CUS: thanh toán phần còn lại -> S14
S14 MGR: phân công Driver/Escort -> S15
S15 MGR: book bên vận chuyển [OUT OF SCOPE] -> G4
G4 MGR đủ book + hồ sơ + thanh toán? N->S15 | Y->S16
S16 MGR: cho xuất phát -> S17
S17 MGR: theo dõi chuyến đi -> G5
G5 sự cố? Y->SUB-INCIDENT, xong->S17 | N(đến nơi)->S18
S18 MGR: bàn giao ngựa -> S19
S19 CUS: nhận ngựa, thanh toán phần phát sinh theo chứng từ -> S20
S20 MGR: tổng hợp incident, đóng hồ sơ -> END

SUB-INCIDENT:
I1 MGR: ghi nhận incident + chứng từ
  (ngựa nguy hiểm: MGR xử lý trước, báo CUS sau; áp dụng toàn sub-process)
I1 -> G6
G6 RoutePlan dự phòng giải quyết được?
  Y: I2 MGR dùng dự phòng, chi phí chênh lệch (đi vòng, thêm ngày chăm ngựa, phí cầu đường) tính vào incident -> về S17
  N: I3 MGR báo CUS, thương lượng -> I4
I4 CUS quyết định đi tiếp? 
  N -> I7
  Y -> I5 TS+RC lập thủ công plan mới (tuyến hợp pháp, khả thi; trao đổi qua lại) -> G7
G7 tìm được tuyến? N->I7 | Y->G8
G8 CUS đồng ý plan mới? Y->về S17 | N->I7
I7 MGR: đưa ngựa về, hoàn lại CUS -> S19 (quyết toán) -> S20

Chưa định nghĩa: CUS từ chối báo giá; MGR không duyệt plan ở S12.