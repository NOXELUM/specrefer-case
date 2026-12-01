# Edge case hệ thống Pegaxus

> **Phần A**: luồng đổi lộ trình khẩn cấp (UC-48). **Phần B**: rà soát toàn hệ thống (BE + FE). **Phần C**: thương lượng booking, hóa đơn, kế hoạch vận chuyển, hồ sơ pháp lý. **Phần D**: xe, nhà cung cấp, địa điểm, tuyến, xác minh bằng chứng, lưu trữ file, form FE, múi giờ. Kết quả kiểm thử thực tế: xem `E2E_TestResults.md`.

# Phần A. Thay đổi lộ trình khẩn cấp (UC-48): các trường hợp biên cần lưu ý

> Tài liệu này tổng hợp các điểm "cấn" của luồng đổi lộ trình khi xe đang chạy (`Transport.status = IN_TRANSIT`), gồm BACKUP và RETURN.
> Mỗi trường hợp ghi: chuyện gì xảy ra, ví dụ, vì sao đáng lo, hướng xử lý đề xuất.
> Chưa có mục nào trong đây được sửa vào code hay contract. Đây là danh sách để team quyết định.

**Nguồn:** API contract Flow 3 mục 12 (EC1 đến EC4) và code `Pegaxus.Service/RouteChangeService`.

**Chú thích mức độ tin cậy:**
- **Xác nhận từ code**: đã đọc trực tiếp trong code BE.
- **Theo contract**: dựa vào mô tả trong API contract, chưa đối chiếu code.
- **Suy luận**: hợp lý nhưng chưa kiểm chứng.

---

## 0. Nhắc nhanh luồng hiện tại

Primary, BACKUP và RETURN **không nối tiếp nhau**. Primary là lộ trình chính. BACKUP và RETURN là hai phương án thay thế một phần primary.

| | BACKUP | RETURN |
|---|---|---|
| Chuẩn bị | Trước khi khởi hành, TS thẩm định cùng primary | Giữa đường, khi có sự cố |
| Ai gửi yêu cầu | RC gọi **EC1** | RC tạo RoutePlan `RETURN` (RP1) |
| Ai duyệt | LM gọi **EC2** | LM gọi **EC2**, hồ sơ `APPROVED → DRAFT` |
| Hồ sơ giấy tờ | Soạn sẵn từ đầu | TS bổ sung, RP7 tự chạy hồ sơ về `APPROVED` |
| Kích hoạt | Ngay khi EC2 duyệt | LM gọi **EC3** |
| Báo tài xế | Hệ thống tự báo | RC tự bấm **EC4** |

Vai trò: RC = điều phối viên, LM = quản lý logistics, TS = chuyên viên pháp lý/hồ sơ.

Khi kích hoạt, các chặng của primary bị thay được đánh dấu `SupersededAt` (bỏ, không xóa). Lộ trình hiệu lực là bản ghép: các chặng đã đi, cộng các chặng của backup hoặc return.

---

## 1. Mức nặng

### Case 1. Chỉ đổi được lộ trình khi xe đang đỗ ở trạm

- **Chuyện gì xảy ra:** chặng nào đã có `ActualDepartureAt` thì bị khóa. BACKUP và RETURN đều kiểm tra "chỉ thay chặng chưa đi" (`SEGMENT_LOCKED`). Riêng RETURN còn bắt đường quay về xuất phát từ **điểm đầu của chặng đang đi dở**.
- **Ví dụ:** xe rời Lạng Sơn đi Cửa khẩu A, đi được 40 km thì đường bị tuyết chặn. Chặng Lạng Sơn → Cửa khẩu A đã có giờ khởi hành nên bị khóa, không thay được. RETURN cũng không neo được vì xe đã cách xa điểm đầu chặng.
- **Vì sao đáng lo:** sự cố thật hầu hết xảy ra giữa đường. Khi giờ khởi hành do GPS tự điền (xe rời điểm đầu là có ngay), cửa sổ để đổi lộ trình chỉ còn là lúc xe đỗ ở trạm.
- **Mức tin cậy:** xác nhận từ code (`Service.cs`: `EnsureUntravelled`, điều kiện `RETURN_NOT_ANCHORED`).
- **Hướng xử lý:** chọn một trong hai và ghi rõ vào contract.
  - A. Cho phép đổi từ **vị trí hiện tại** của xe (cần điểm neo động lấy từ GPS).
  - B. Chấp nhận chỉ đổi được khi xe đang ở trạm, và ghi rõ giới hạn này.

### Case 2. Hồ sơ `APPROVED → DRAFT` rồi tự "duyệt" lại

- **Chuyện gì xảy ra:** khi LM duyệt RETURN, hồ sơ pháp lý (`ComplianceDossier`) bị đưa từ `APPROVED` về `DRAFT`, `ApprovedAt` bị xóa. Sau đó TS xác nhận (RP7) thì hồ sơ tự chạy `READY_FOR_SUBMISSION → SUBMITTED → APPROVED` trong một transaction, không có cơ quan nào duyệt thật.
- **Vì sao không tạo hồ sơ mới:** `ComplianceDossier.transport_id` là `unique`, mỗi Transport chỉ có một hồ sơ. Mở lại hồ sơ cũ là hệ quả của ràng buộc đó.
- **Vì sao đáng lo:**
  - **Mất dấu "đã duyệt":** giá trị cũ chỉ còn trong `AuditDossier.Details` (JSON).
  - **Duyệt giả:** `approved_at` ghi như có cơ quan duyệt, trong khi thực tế do hệ thống tự chạy.
  - **Khoảng trống pháp lý:** từ lúc LM duyệt đến lúc TS xác nhận, hồ sơ ở `DRAFT` trong khi xe vẫn chạy, có thể đang qua biên giới. Nơi nào kiểm tra "hồ sơ phải `APPROVED`" sẽ fail.
- **Mức tin cậy:** theo contract (mục 12.2, quy ước BE số 4, 5) và code `DecideAsync`. Phần RP7 tự chạy chưa đối chiếu code.
- **Hướng xử lý:** thêm bản sửa đổi (revision) hoặc phụ lục gắn vào hồ sơ gốc, để hồ sơ gốc giữ `APPROVED`. Hoặc tối thiểu, ghi nhận riêng "đã duyệt nội bộ" thay vì giả như cơ quan duyệt.

---

## 2. Mức trung bình

### Case 3. RETURN cần quá nhiều bước và người

- **Chuyện gì xảy ra:** RC tạo → LM duyệt → TS soạn và xác nhận → LM kích hoạt → RC báo tài xế. Bốn vai, năm bước tuần tự.
- **Vì sao đáng lo:** giữa đường, ngựa ốm thì không chờ kịp. Trong suốt thời gian đó `Transport` vẫn `IN_TRANSIT`, không có trạng thái tạm dừng.
- **Mức tin cậy:** theo contract.
- **Hướng xử lý:** cho phép LM gộp bước duyệt và kích hoạt trong trường hợp khẩn cấp, hoặc cho phép quay về trước rồi bổ sung hồ sơ sau.

### Case 4. Tài xế không tự biết khi RETURN được kích hoạt

- **Chuyện gì xảy ra:** EC3 chỉ báo Customer và RC. Việc báo tài xế là EC4 do RC **tự bấm**, và không bắt buộc.
- **Ví dụ:** LM kích hoạt RETURN, RC bận quên bấm EC4. Hệ thống ghi nhận "đã quay về" nhưng tài xế vẫn chạy theo primary.
- **Vì sao đáng lo:** đây là tình huống khẩn cấp, mà việc quan trọng nhất (tài xế biết phải quay đầu) lại phụ thuộc vào một thao tác tay.
- **Mức tin cậy:** xác nhận từ code (`ActivateReturnAsync` không gửi thông báo cho Driver; BACKUP thì có `NotifyPrimaryDriversAsync`).
- **Hướng xử lý:** cho EC3 tự gửi thông báo `URGENT` cho tài xế trong cùng transaction. Giữ EC4 để RC nhắn thêm lời nhắn.

### Case 5. Logic GPS phải dùng lộ trình hiệu lực, không phải primary

- **Chuyện gì xảy ra:** khi dùng GPS để xác định xe đang ở chặng nào, phải lấy danh sách chặng hiệu lực (primary + backup/return đang `ACTIVE`, trừ chặng `SupersededAt`).
- **Ví dụ:** primary là P1, P2, P3. Sau khi kích hoạt BACKUP, lộ trình hiệu lực là P1, B1, B2. Nếu code GPS lấy theo primary, nó vẫn chờ xe tới điểm cuối P2 (không bao giờ tới), nên `ActualArrivalAt` không được điền và lộ trình đứng im.
- **Mức tin cậy:** xác nhận từ code. Phần gom lộ trình hiệu lực đã đúng ở `RoutePlanService/Mapping.cs:44-51` và `RouteChangeService`, nhưng nằm rải rác ở hai nơi. Code GPS chưa được viết.
- **Hướng xử lý:** gom thành **một hàm dùng chung**, ví dụ `GetEffectiveSegmentsAsync(transportPlanId)`. Phần hiển thị, đổi lộ trình và GPS cùng gọi hàm đó.

### Case 6. Xe và provider của chặng bị bỏ không được trả

- **Chuyện gì xảy ra:** `SupersedeAsync` chỉ đặt `SupersededAt`. Trong các file đã đọc không thấy chỗ nào trả trạng thái xe (`ASSIGNED`/`IN_USE`) hay hủy provider thuê ngoài của chặng bị bỏ.
- **Vì sao đáng lo:** xe có thể bị coi là "đang bận" dù không còn chặng nào dùng. Provider thuê ngoài của chặng bị bỏ vẫn bị coi là đã đặt, có thể phát sinh chi phí.
- **Mức tin cậy:** suy luận (chỉ đọc `RouteChangeService`, chưa quét toàn bộ code).
- **Hướng xử lý:** khi supersede, xử lý trạng thái xe và đánh dấu hủy hoặc báo provider.

### Case 7. RETURN chỉ về được điểm xuất phát

- **Chuyện gì xảy ra:** ràng buộc `RETURN_NOT_ANCHORED` bắt đường quay về kết thúc **đúng điểm xuất phát** của cả chuyến.
- **Vì sao đáng lo:** có lúc cần về chuồng gần nhất hoặc phòng khám thú y gần nhất, không phải về origin.
- **Mức tin cậy:** xác nhận từ code (`ActivateReturnAsync`).
- **Hướng xử lý:** cho phép đích của RETURN là một `Location` hợp lệ khác (chuồng, bệnh viện thú y), có kiểm tra và duyệt.

### Case 8. RETURN qua biên giới

- **Chuyện gì xảy ra:** quay về nước gốc phải làm lại kiểm dịch và hải quan, trong khi hồ sơ lại do hệ thống tự duyệt (Case 2).
- **Mức tin cậy:** suy luận từ contract.
- **Hướng xử lý:** nếu RETURN qua biên giới, bắt buộc có bằng chứng kiểm dịch hoặc thông quan (`QuarantineProof`, `CustomsClearanceProof`) trước khi coi là hợp lệ.

---

## 3. Mức nhẹ

### Case 9. EC1 không lưu gì, và EC2 không cần EC1

- **Chuyện gì xảy ra:** EC1 chỉ tạo `Notification`, không có bản ghi yêu cầu. RC gửi trùng nhiều lần được. LM gọi EC2 duyệt được mà chưa ai gửi EC1, vì EC2 chỉ kiểm tra trạng thái plan là `CONFIRMED`.
- **Hệ quả:** yêu cầu chỉ là một thông báo, có thể bị bỏ sót, không có danh sách "yêu cầu đang chờ" toàn hệ thống.
- **Mức tin cậy:** xác nhận từ code và contract.

### Case 10. Đổi lộ trình không gắn với sự cố

- **Chuyện gì xảy ra:** không có liên kết giữa yêu cầu đổi lộ trình và `IncidentReport` của Flow 5.
- **Hệ quả:** không truy được "đổi lộ trình này là do sự cố nào".
- **Mức tin cậy:** xác nhận từ DB (bảng `RouteChangeRequest` từng có `incident_report_id` nhưng đã bị xóa vì không dùng).

### Case 11. Chi phí phát sinh chỉ nằm trong nội dung thông báo

- **Chuyện gì xảy ra:** `estimatedExtraCost` và `currency` của EC1 chỉ được ghép vào `Notification.message`.
- **Hệ quả:** không truy xuất, không tổng hợp được. Contract ghi nhận chính thức thuộc Flow 5.
- **Mức tin cậy:** theo contract (quy ước BE số 3) và code.

### Case 12. Phân công tổ lái kế thừa theo thứ tự, không kiểm tra giờ lái

- **Chuyện gì xảy ra:** `InheritPersonnel` gán tài xế/escort cho chặng mới theo thứ tự chỉ số. Backup nhiều chặng hơn đoạn bị thay thì chặng thừa dùng lại tổ lái cuối.
- **Hệ quả:** không thấy kiểm tra lại giờ lái liên tục của tổ lái sau khi đoạn đường dài ra.
- **Mức tin cậy:** suy luận (chỉ đọc `ValidateResourcesAsync`).

### Case 13. GPS và đổi lộ trình có thể đụng nhau

- **Chuyện gì xảy ra:** worker GPS ghi `ActualDepartureAt`/`ActualArrivalAt` cùng lúc LM đang duyệt (EC2/EC3 kiểm tra "chặng chưa đi").
- **Hệ quả:** nếu GPS không khóa theo cùng thứ tự `Transport → TransportPlan → RoutePlan → segments`, có thể gặp conflict serializable hoặc kết quả kiểm tra bị lệch.
- **Mức tin cậy:** suy luận, từ quy ước khóa trong `CODING_CONVENTIONS.md`.

---

## 4. Việc cần quyết định

| # | Cần quyết định | Liên quan |
|---|---|---|
| 1 | Cho đổi lộ trình từ vị trí hiện tại, hay chỉ khi xe đỗ ở trạm? | Case 1 |
| 2 | Hồ sơ khi RETURN: giữ `APPROVED` + thêm bản sửa đổi, hay vẫn mở lại như hiện tại? | Case 2, 8 |
| 3 | EC3 có tự báo tài xế không? | Case 4 |
| 4 | Có cho RETURN về điểm khác ngoài origin không? | Case 7 |
| 5 | Có gộp các bước duyệt khi khẩn cấp không? | Case 3 |

---

## 5. Ghi chú về bảng `RouteChangeRequest`

Bảng `RouteChangeRequest` từng nằm trong DB v8 nhưng **không được code dùng** (theo contract: "không ghi bảng mới", dùng `Notification` và `AuditDossier`). Bảng này đã được xóa bằng migration `20261014090000_DropRouteChangeRequest`, cùng cột `RoutePlanRoute.superseded_by_change_request_id`. Cột `superseded_at` vẫn giữ.

Hệ quả: lịch sử yêu cầu đổi lộ trình chỉ còn dấu vết ở `Notification`, `AuditDossier` và `SupersededAt` của từng chặng (liên quan Case 9, 10).

---
---

# Phần B. Edge case toàn hệ thống (BE + FE)

> Phần này là kết quả rà soát thêm toàn hệ thống ngoài luồng đổi lộ trình: thanh toán, đăng nhập, booking, nhân sự, thông báo và FE.
> Cách ghi giống Phần A: chuyện gì xảy ra, ví dụ, vì sao đáng lo, mức tin cậy, hướng xử lý. Chưa sửa gì vào code.

## B0. Phạm vi đã rà và chưa rà

**Đã đọc kỹ:**
- BE: thanh toán (webhook SePay, thanh toán online, ghi nhận thủ công), cổng thanh toán, Auth (đăng nhập, Google, refresh token, OTP, quên mật khẩu), Booking (vòng đời), phân công nhân sự, nhân viên, xóa ngựa, outbox worker, upload và nộp tài liệu hồ sơ.
- FE: axios và refresh token, kho lưu auth, nút "Pay now", router, cấu hình cache.

**Chưa đọc kỹ (nên rà tiếp nếu cần):** Vehicle và TransportProvider, TransportPlan (tạo, duyệt), Authority submission và các proof kiểm dịch/hải quan, Cloudinary, các màn hình FE về form (bấm đúp, mất dữ liệu khi rời trang), phần mock trong FE (`invoice/mocks`, `transport-plan/mock`).

## B1. Bảng tóm tắt

| # | Vấn đề | Mức | Nằm ở |
|---|---|---|---|
| G1 | Nút "Pay now" không gửi form POST đã ký | Nặng | FE |
| G2 | Khách đã trả tiền nhưng hệ thống chỉ ghi log, hóa đơn vẫn chưa thanh toán | Nặng | BE |
| G3 | Không có chỗ nào chuyển chuyến sang `IN_TRANSIT` hoặc `COMPLETED` | Nặng | BE |
| G4 | Luật "đặt trước bao lâu" mâu thuẫn giữa 3 nơi | Nặng | Tài liệu + BE |
| G5 | Đăng nhập Google có thể chiếm tài khoản đã bị đăng ký trước | Nặng | BE |
| G6 | Nhân viên bị khóa hoặc đổi vai trò vẫn nằm trong lộ trình | Trung bình | BE |
| G7 | Nhiều tab trình duyệt có thể đăng xuất lẫn nhau | Trung bình | FE + BE |
| G8 | Token (kể cả refresh token) lưu trong `localStorage` | Trung bình | FE |
| G9 | Đăng nhập và OTP cho phép dò email, hoặc khóa tài khoản người khác | Trung bình | BE |
| G10 | Tin nhắn outbox "chết" sau 8 lần lỗi mà không ai biết | Trung bình | BE |
| G11 | Nộp tài liệu nhiều file dễ quá timeout 15 giây của FE | Trung bình | FE + BE |
| G12 | FE chưa nhận thông báo realtime (không có SignalR) | Trung bình | FE |
| G13 | Quay về từ cổng thanh toán có thể thấy hóa đơn cũ | Nhẹ | FE |
| G14 | Mã tự sinh chỉ có 4 số ngẫu nhiên mỗi ngày | Nhẹ | BE |
| G15 | Xóa ngựa khi đang nằm trong booking chờ duyệt | Nhẹ | BE |
| G16 | Đổi vai trò nhân viên không thu hồi quyền của token cũ | Nhẹ | BE |
| G17 | Đặt cọc tự động duyệt kế hoạch vận chuyển | Cần xác nhận | BE |

---

## B2. Mức nặng

### G1. Nút "Pay now" không gửi form POST đã ký

- **Chuyện gì xảy ra:** BE trả về `paymentUrl` kèm `checkoutFields` (các trường đã ký HMAC). Trong code BE có chú thích rõ: SePay yêu cầu *"signed browser POST"*. Nhưng FE chỉ lấy `paymentUrl` rồi `window.location.assign(paymentUrl)`, tức là mở bằng GET, và không dùng `checkoutFields`.
- **Ví dụ:** khách bấm "Pay now", trình duyệt mở thẳng địa chỉ checkout của SePay mà không có chữ ký và số tiền, nên cổng từ chối hoặc báo lỗi.
- **Mức tin cậy:** xác nhận từ code (`PayNowButton.tsx`, `invoice/types.ts` chỉ có `paymentUrl`; không có `checkoutFields` ở đâu trong FE; `PaymentGatewayService/Service.cs`).
- **Hướng xử lý:** FE tạo form ẩn, đưa `checkoutFields` vào theo đúng thứ tự BE trả, rồi `submit()` bằng POST tới `paymentUrl`.

### G2. Khách đã trả tiền nhưng hệ thống chỉ ghi log

- **Chuyện gì xảy ra:** khi webhook SePay đến mà biên lai (receipt) không còn ở trạng thái `PENDING`, BE chỉ gọi `LogForAccounting` (ghi một dòng log) rồi trả `200`. Không có bản ghi, thông báo hay cảnh báo nào.
- **Các tình huống:**
  1. Khách bấm "Pay now" hai lần (hoặc mở hai tab). Biên lai cũ bị chuyển sang `FAILED`. Khách trả ở tab cũ, webhook đến thì biên lai là `FAILED`, hóa đơn vẫn `ISSUED`, tiền đã mất mà hệ thống không biết.
  2. LM ghi nhận thanh toán thủ công trong lúc khách đang ở cổng. Biên lai chờ bị `FAILED`, khách trả online thêm lần nữa thành trả hai lần, không có luồng hoàn tiền.
  3. Hóa đơn bị hủy (`CANCELLED`) khi khách đang ở cổng, webhook đến thì chỉ ghi log.
  4. Cổng gửi `TRANSACTION_VOID` sau khi biên lai đã `CONFIRMED`: chỉ ghi log, hóa đơn vẫn `PAID` dù tiền đã bị hủy.
  5. Số tiền hoặc tiền tệ lệch: BE trả `422 AMOUNT_MISMATCH`, không lưu gì, tiền vẫn có thể đã vào.
- **Vì sao đáng lo:** đây là dòng tiền thật, lệch là phải đối soát tay mà không có dấu vết trong DB.
- **Mức tin cậy:** xác nhận từ code (`PaymentService/Service.cs`).
- **Hướng xử lý (chọn một hoặc kết hợp):**
  - Khi tiền đã về nhưng biên lai là `FAILED` mà hóa đơn vẫn `ISSUED`, vẫn ghi nhận `PAID` (vì tiền thật đã vào).
  - Các trường hợp còn lại: tạo `Notification` mức `URGENT` cho LM và ghi `AuditLog`, thay vì chỉ ghi log máy chủ.
  - Không hủy biên lai chờ cũ khi tạo biên lai mới, hoặc cho phép nhiều biên lai `PENDING` cùng hóa đơn.

### G3. Không có chỗ nào chuyển chuyến sang `IN_TRANSIT` hoặc `COMPLETED`

- **Chuyện gì xảy ra:** tìm trong toàn bộ code BE (không tính test), không có đoạn nào gán `TransportStatus.IN_TRANSIT`, `TransportStatus.COMPLETED`, `TransportPlanStatus.IN_PROGRESS` hay `COMPLETED`. Các chỗ đó chỉ *kiểm tra* giá trị này.
- **Hệ quả:**
  - Luồng đổi lộ trình khẩn cấp (Phần A) yêu cầu `IN_TRANSIT`, nên trên dữ liệu thật hiện không dùng được.
  - Khóa nhân sự sau xuất phát (`PLAN_LOCKED`) và các kiểm tra "chặng đang đi" cũng không bao giờ kích hoạt.
  - Chuyến không bao giờ "hoàn thành": xe có thể mãi ở trạng thái đã gán, hóa đơn cuối (`FINAL`) không có mốc kích hoạt.
- **Mức tin cậy:** xác nhận từ code (tìm `IN_TRANSIT`, `IN_PROGRESS` trong `Pegaxus.Service` và `Pegaxus.API`). Có thể Flow 4 (theo dõi hành trình) chưa được viết.
- **Hướng xử lý:** khi làm GPS, chốt rõ ai chuyển trạng thái: ví dụ tín hiệu GPS đầu tiên rời điểm xuất phát → `IN_TRANSIT`, chặng cuối đến nơi → `COMPLETED`. Nếu chưa làm GPS ngay, cần ít nhất một nút "Bắt đầu chuyến" và "Hoàn thành chuyến".

### G4. Luật "đặt trước bao lâu" mâu thuẫn ở 3 nơi

| Nơi | Quy định |
|---|---|
| UC-07 (use case) | Khởi hành phải sau **tối thiểu 48 giờ** |
| BR-017 (business rules) | Nội địa **tối thiểu 21 ngày**, quốc tế **tối thiểu 60 ngày** (đều là mức tối thiểu) |
| API contract Flow 1 (R8) và code BE | Khởi hành phải nằm trong khoảng **từ 3 tuần đến 2 tháng** cho mọi booking |

- **Hệ quả (theo code hiện tại):**
  - Booking quốc tế đặt trước 25 ngày: BR-017 từ chối, code lại chấp nhận.
  - Booking đặt trước 90 ngày: BR-017 chấp nhận, code lại từ chối (vượt "2 tháng").
  - Booking quốc tế cần ≥ 60 ngày nhưng code chỉ cho ≤ ~2 tháng, nên khoảng hợp lệ gần như bằng không.
  - Nút gửi duyệt `DRAFT → PENDING` **không kiểm tra lại ngày**: bản nháp tạo từ trước có thể có ngày khởi hành chỉ còn 5 ngày vẫn gửi được.
- **Mức tin cậy:** xác nhận từ code (`BookingService/Lifecycle.cs`: `ValidateDates`; `ChangeStatusAsync` không gọi lại) và tài liệu.
- **Hướng xử lý:** chốt một quy tắc duy nhất (nhiều khả năng BR-017: nội địa ≥ 21 ngày, quốc tế ≥ 60 ngày, không có mức tối đa hoặc tối đa rộng hơn), sửa contract, code và UC-07 cho khớp; kiểm tra lại ngày khi gửi duyệt.
- **Đã xử lý (26/10/2026):** BE chốt theo FE: nội địa (cùng nước, hiện chỉ Vương quốc Anh) tối thiểu **21 ngày**, quốc tế tối thiểu **2 tháng**, **không có ngày tối đa**; kiểm khi tạo và khi sửa booking (theo tuyến sau khi sửa). Hai điểm còn mở: bản FE đang deploy dùng mốc quốc tế **3 tháng** (cần đổi về 2 tháng cho khớp), và nút gửi duyệt `DRAFT → PENDING` vẫn chưa kiểm lại ngày.

### G5. Đăng nhập Google có thể chiếm tài khoản đã bị đăng ký trước

- **Chuyện gì xảy ra:** đăng ký thường tạo tài khoản ngay, chưa cần xác thực email. Khi người đó đăng nhập bằng Google với cùng email, BE gắn vào tài khoản có sẵn và đặt `EmailVerifiedAt`, **nhưng giữ nguyên mật khẩu cũ**.
- **Ví dụ:** kẻ xấu đăng ký bằng email của nạn nhân với mật khẩu do hắn đặt (chưa xác thực). Sau này nạn nhân đăng nhập bằng Google, tài khoản được coi là đã xác thực, kẻ xấu vẫn đăng nhập được bằng mật khẩu cũ và thấy dữ liệu của nạn nhân.
- **Mức tin cậy:** xác nhận từ code (`Auth/Login.cs` `GoogleLoginAsync`, `Auth/Registration.cs`). Ngoài ra BE không lưu mã Google (`subject`) để đối chiếu lần sau.
- **Hướng xử lý:** khi gắn Google vào tài khoản chưa xác thực email, đặt lại mật khẩu ngẫu nhiên và thu hồi mọi refresh token. Cân nhắc lưu `subject` của Google.

---

## B3. Mức trung bình

### G6. Nhân viên bị khóa hoặc đổi vai trò vẫn nằm trong lộ trình

- **Chuyện gì xảy ra:** dịch vụ nhân viên (`Employee/Service.cs`) khi đổi vai trò, tắt hoạt động hoặc khóa (suspend) không kiểm tra, không báo gì về các `RoutePlanRoute` hay `EmployeeTransportPlan` mà người đó đang được gán.
- **Ví dụ:** tài xế bị khóa tuần trước, chặng ngày mai vẫn ghi tên anh ta. Hoặc một Driver được đổi thành Escort, vi phạm quy tắc "chặng nội bộ phải có Driver vai trò `DRIVER`".
- **Thêm:** khi chuyến đã xuất phát, thay người bị chặn (`PLAN_LOCKED`); luồng đổi lộ trình chỉ kế thừa người cũ chứ không thay.
- **Mức tin cậy:** xác nhận từ code.
- **Hướng xử lý:** trước khi khóa hoặc đổi vai trò, báo hoặc chặn nếu còn chặng chưa hoàn thành; mở đường thay tài xế/escort khi đang đi (cần LM duyệt).

### G7. Nhiều tab trình duyệt có thể đăng xuất lẫn nhau

- **Chuyện gì xảy ra:** FE đã gom nhiều yêu cầu refresh trong một tab (tốt), nhưng mỗi tab có biến riêng. Hai tab cùng gọi refresh với cùng một refresh token, BE (mức `Serializable`) chỉ cho một bên thành công, bên kia nhận `REFRESH_TOKEN_INVALID`, FE gọi `clearAuth()` xóa cả `localStorage` dùng chung, cả hai tab bị đăng xuất.
- **Thêm:** nếu một refresh token đã thu hồi bị dùng lại (có thể do bị đánh cắp), BE chỉ trả 401 chứ không thu hồi cả chuỗi token.
- **Mức tin cậy:** xác nhận từ code (`Auth/Tokens.cs`, `lib/axios.ts`, `features/auth/store.ts`).
- **Hướng xử lý:** FE dùng khóa liên tab (ví dụ `BroadcastChannel` hoặc `navigator.locks`) khi refresh; BE thu hồi cả chuỗi khi phát hiện dùng lại token cũ, hoặc cho một khoảng ân hạn ngắn.

### G8. Token lưu trong `localStorage`

- **Chuyện gì xảy ra:** `access token` và `refresh token` (7 ngày) được lưu trong `localStorage` (`pegaxus-auth`). Một lỗ hổng XSS ở bất kỳ đâu đọc được cả hai.
- **Mức tin cậy:** xác nhận từ code (`features/auth/store.ts`).
- **Hướng xử lý:** đưa refresh token vào cookie `HttpOnly`, `Secure`, `SameSite`; giữ access token trong bộ nhớ. Cần chỉnh cả BE lẫn FE.

### G9. Đăng nhập và OTP cho phép dò email, hoặc khóa tài khoản người khác

- **Dò email:** đăng nhập kiểm tra trạng thái trước khi kiểm tra mật khẩu, nên "Account suspended" (403) khác "Email or password incorrect" (401) lộ email nào tồn tại và đã bị khóa. Đăng ký trả `409` khi email có sẵn.
- **Khóa tài khoản:** bộ đếm đăng nhập sai tính theo tài khoản, không theo IP, nên ai đó cố tình gõ sai nhiều lần có thể khóa tài khoản người khác.
- **Đốt mã OTP:** nhập sai 5 lần thì xóa mã. Kẻ xấu gửi 5 mã sai liên tục làm nạn nhân không đặt lại được mật khẩu.
- **Mức tin cậy:** xác nhận từ code (`Auth/Login.cs`, `Auth/Otp.cs`).
- **Hướng xử lý:** kiểm tra mật khẩu trước rồi mới báo trạng thái; tính giới hạn theo cả IP và tài khoản; giới hạn tần suất theo IP cho OTP.

### G10. Tin nhắn outbox "chết" mà không ai biết

- **Chuyện gì xảy ra:** worker thử lại tối đa 8 lần với thời gian chờ tăng dần, sau đó đặt `DEAD`. Không có cảnh báo, không có công cụ gửi lại.
- **Hệ quả:** email xác nhận thanh toán hay mã OTP có thể mất mà không ai hay. Ngược lại, nếu gửi thành công nhưng lưu `PROCESSED` lỗi, tin nhắn bị gửi lại sau 10 phút (gửi trùng).
- **Mức tin cậy:** xác nhận từ code (`TransactionalOutboxWorker.cs`).
- **Hướng xử lý:** cảnh báo khi có tin `DEAD` (log mức lỗi, thông báo cho quản trị), có lệnh gửi lại; chấp nhận gửi trùng nhưng nội dung nên idempotent.

### G11. Nộp tài liệu nhiều file dễ quá timeout 15 giây

- **Chuyện gì xảy ra:** FE đặt `timeout` 15 giây cho mọi request. Khi nộp tài liệu (tối đa 10 file), BE lần lượt xác nhận từng file, tải nội dung về kiểm tra, tạo link ký rồi mới lưu. Dễ vượt 15 giây.
- **Hệ quả:** FE báo lỗi nhưng BE vẫn xử lý xong; khách bấm nộp lại, hoặc nhận `DOCUMENT_UPLOAD_CONFLICT`, hoặc tạo phiên bản trùng.
- **Mức tin cậy:** suy luận (thời gian thực tế chưa đo).
- **Hướng xử lý:** tăng timeout riêng cho API upload/nộp tài liệu; thêm khóa idempotency; FE hiển thị "đang xử lý" thay vì cho bấm lại.

### G12. FE chưa nhận thông báo realtime

- **Chuyện gì xảy ra:** BE có SignalR để đẩy thông báo (`INotificationRealtimeService`), nhưng FE không có thư viện SignalR (không có trong `package.json` hay mã nguồn). Chuông thông báo ở `Header` chỉ nhận số `notificationCount` từ props (mặc định là 1).
- **Hệ quả:** các thông báo `URGENT` (yêu cầu đổi lộ trình, thanh toán thành công) không đến người dùng trừ khi họ tự tải lại trang. Luồng EC1 đến EC4 ở Phần A phụ thuộc vào thông báo này.
- **Mức tin cậy:** xác nhận từ code ở mức không thấy SignalR trong FE; có thể có cách lấy thông báo khác (polling) mà tôi chưa tìm thấy.
- **Hướng xử lý:** thêm client SignalR hoặc polling có chu kỳ; số chưa đọc lấy từ API. Khi làm GPS realtime cũng cần client này.

---

## B4. Mức nhẹ

### G13. Quay về từ cổng thanh toán có thể thấy hóa đơn cũ

- **Chuyện gì xảy ra:** FE cấu hình `staleTime` 5 phút. Khách trả xong, quay về trang chi tiết hóa đơn, dữ liệu cũ vẫn là `ISSUED` trong khi webhook đến trễ vài giây.
- **Mức tin cậy:** suy luận.
- **Hướng xử lý:** trang quay về nên tự làm mới (refetch) vài lần trong khoảng 30 đến 60 giây cho tới khi thấy `PAID`.

### G14. Mã tự sinh chỉ có 4 số ngẫu nhiên mỗi ngày

- **Chuyện gì xảy ra:** `REQ-`, `TP-`, `RCP-`, `CUS-` đều dạng `PREFIX-yyyyMMdd-NNNN` với `NNNN` ngẫu nhiên từ 0000 đến 9999. Thử tối đa 10 đến 20 lần; hết thì ném lỗi `InvalidOperationException` (thành `500`). Hai request cùng lúc sinh cùng mã thì vi phạm unique, cũng ra `500`.
- **Mức độ:** thấp khi lượng nhỏ, tăng dần khi nhiều booking mỗi ngày.
- **Mức tin cậy:** xác nhận từ code.
- **Hướng xử lý:** dùng sequence của DB hoặc đuôi dài hơn; bắt lỗi unique và thử lại.

### G15. Xóa ngựa khi đang nằm trong booking chờ duyệt

- **Chuyện gì xảy ra:** chỉ chặn xóa khi ngựa nằm trong booking `APPROVED`. Ngựa trong booking `PENDING` vẫn xóa được; booking chờ duyệt sau đó có thể còn 0 ngựa và bị từ chối khi duyệt (`BOOKING_HAS_NO_HORSE`).
- **Mức tin cậy:** xác nhận từ code (`Horse/Service.cs`).
- **Hướng xử lý:** chặn hoặc cảnh báo khi ngựa nằm trong booking `PENDING` hoặc `DRAFT`.

### G16. Đổi vai trò nhân viên không thu hồi quyền của token cũ

- **Chuyện gì xảy ra:** vai trò nằm trong JWT. Đổi vai trò (ví dụ hạ LM xuống) không thu hồi token đang dùng, quyền cũ còn đến khi access token hết hạn. Nhiều service có kiểm tra lại DB nên rủi ro thấp, nhưng endpoint chỉ dựa vào policy thì vẫn theo claim cũ.
- **Mức tin cậy:** suy luận một phần.
- **Hướng xử lý:** thu hồi refresh token khi đổi vai trò (đang chỉ làm khi khóa); giữ access token ngắn.

### G17. Đặt cọc tự động duyệt kế hoạch vận chuyển (cần xác nhận)

- **Chuyện gì xảy ra:** khi biên lai của hóa đơn `DEPOSIT` được xác nhận, kế hoạch vận chuyển mới nhất ở trạng thái `DRAFT` hoặc `PENDING` chuyển thẳng sang `APPROVED`, `ApprovedByEmployeeId = null` nếu do webhook.
- **Câu hỏi:** đây là chủ ý nghiệp vụ ("cọc xong là duyệt") hay sót? Kế hoạch có thể chưa có lộ trình, chưa ai xem xét, vẫn thành `APPROVED`.
- **Mức tin cậy:** xác nhận từ code (`PaymentService/Service.cs`, `InvoiceService/Payments.cs`); ý định nghiệp vụ chưa xác nhận.

---

## B5. Việc cần quyết định (Phần B)

| # | Cần quyết định | Liên quan |
|---|---|---|
| 1 | Ai chuyển chuyến sang `IN_TRANSIT` và `COMPLETED` (GPS hay nút bấm)? | G3, Case 1 và Case 13 ở Phần A |
| 2 | Luật đặt trước: chốt theo BR-017, hay theo contract hiện tại? | G4 |
| 3 | Khi tiền về mà biên lai đã `FAILED` hoặc hóa đơn đã đóng: tự ghi nhận hay báo LM đối soát? | G2 |
| 4 | Cọc xong có thật sự tự duyệt kế hoạch vận chuyển? | G17 |
| 5 | Có chuyển refresh token sang cookie `HttpOnly` không? | G7, G8 |
| 6 | Cho phép thay tài xế/escort khi chuyến đang đi không, và ai duyệt? | G6 |

## B6. Gợi ý thứ tự xử lý

1. **Chặn mất tiền và tính năng không chạy:** G1, G2, G3.
2. **Đóng lỗ hổng tài khoản:** G5, G9.
3. **Thống nhất luật nghiệp vụ:** G4, G17.
4. **Độ tin cậy vận hành:** G6, G10, G11, G12.
5. **Hoàn thiện:** G7, G8, G13 đến G16.

---
---

# Phần C. Rà soát bổ sung: thương lượng booking, hóa đơn, kế hoạch vận chuyển, hồ sơ pháp lý

> Phần này nối tiếp Phần B. Các mã `H1`, `H2`, ... để không trùng với `G` ở Phần B và `Case` ở Phần A.
> Chưa sửa gì vào code.

## C0. Phạm vi

**Đã đọc thêm:** `BookingService/Negotiation.cs`, `InvoiceService` (tạo, sửa, phát hành, hủy, danh sách hành động), `TransportPlanService/Plans.cs`, `ComplianceDossierService` (ghi nhận hồ sơ nộp cơ quan, quyết định của cơ quan, nộp bằng chứng kiểm dịch và thông quan).

**Vẫn chưa đọc kỹ:** `VehicleService`, `TransportProviderService`, `RouteService`, `LocationService`, `Assignments.cs` của TransportPlan (phần gán nhân viên giai đoạn 1), phần xác minh bằng chứng kiểm dịch và thông quan của TS, `CloudinaryService`, các form FE.

**Đã kiểm tra và không phải lỗi (để khỏi rà lại):**
- Duyệt và hủy booking đồng thời: cột `Status` của `Booking` là concurrency token, nên người sau nhận `409`, không bị ghi đè.
- Điều kiện hiện nút "Pay now" (`... is DEPOSIT or FINAL or SUPPLEMENTARY && !confirmed`): đúng thứ tự ưu tiên toán tử.
- Tài xế và escort có được đồng bộ vào `EmployeeTransportPlan` khi phân công, nên kiểm tra "được gán vào chuyến" ở bằng chứng kiểm dịch/thông quan hoạt động đúng.

## C1. Bảng tóm tắt

| # | Vấn đề | Mức | Nằm ở |
|---|---|---|---|
| H1 | Booking đã duyệt rồi chuyển về nháp thì không bao giờ duyệt lại được | Nặng | BE |
| H2 | Hủy booking không dọn kế hoạch, xe, nhân sự, hóa đơn; không có hoàn tiền | Nặng | BE |
| H3 | Hóa đơn cuối (`FINAL`) và hóa đơn bồi thường không bao giờ tạo được | Nặng | BE |
| H4 | Từ chối của cơ quan bắt buộc làm hồ sơ `CLOSED` và không có đường nộp lại | Nặng | BE |
| H5 | Hồ sơ có thể thành `APPROVED` dù không có cơ quan bắt buộc nào duyệt, hoặc bị "sống lại" sau khi đã `CLOSED` | Nặng | BE |
| H6 | Tài xế ở cửa khẩu không nộp được bằng chứng khi hồ sơ đang được mở lại (RETURN) | Trung bình | BE |
| H7 | Biên lai chờ không hết hạn, chặn LM hủy hóa đơn | Trung bình | BE |
| H8 | Hóa đơn không bao giờ chuyển sang quá hạn (`OVERDUE`) | Trung bình | BE |
| H9 | Nút "Pay now" hiện cho hóa đơn không phải VND, bấm ra lỗi | Trung bình | BE + FE |
| H10 | Không có cách hủy kế hoạch vận chuyển, và ngày kế hoạch không so với ngày khách yêu cầu | Trung bình | BE |
| H11 | Thuế VAT 20% viết cứng cho mọi hóa đơn | Cần xác nhận | BE |
| H12 | Tải file lên Cloudinary trong lúc giữ khóa, file mồ côi nếu lưu DB lỗi | Nhẹ | BE |

---

## C2. Mức nặng

### H1. Booking đã duyệt rồi chuyển về nháp thì không bao giờ duyệt lại được

- **Chuyện gì xảy ra:** LM có thể đưa booking đã `APPROVED` về `DRAFT` qua thương lượng (`NegotiateAsync`). Hàm này **giữ nguyên `Transport`**. Sau khi khách sửa và gửi lại (`PENDING`), LM bấm duyệt thì `ApproveAsync` gặp `booking.Transport is not null` và trả `409 "The booking already has a transport"`. Bấm từ chối (`RejectAsync`) cũng bị chặn đúng điều kiện đó.
- **Hệ quả:** booking kẹt vĩnh viễn ở `PENDING`: không duyệt, không từ chối được. Khách chỉ còn cách tự hủy.
- **Mức tin cậy:** xác nhận từ code (`BookingService/Negotiation.cs`, `BookingService/Lifecycle.cs`).
- **Hướng xử lý:** khi đưa về `DRAFT`, hoặc xóa `Transport` cũ, hoặc cho phép `ApproveAsync` dùng lại `Transport` đã có (đặt lại trạng thái, kế hoạch, hồ sơ cho đúng).

### H2. Hủy booking không dọn dẹp và không có hoàn tiền

- **Chuyện gì xảy ra:** thương lượng với trạng thái `CANCELLED` chỉ đổi: booking, transport (`CANCELLED`), hồ sơ (`CLOSED`, xóa mềm các yêu cầu giấy tờ). Không đụng tới:
  - `TransportPlan` và `RoutePlan` (vẫn `DRAFT`/`APPROVED`...).
  - Xe đã gán: truy vấn lịch bỏ qua chuyến đã hủy nên xe vẫn chọn được, nhưng `Vehicle.Status` vẫn là `ASSIGNED` và bị khóa không đổi được (xem D3 ở Phần D). Nhân sự: kiểm tra trùng lịch của luồng đổi lộ trình không xét trạng thái chuyến, nên vẫn tính là bận.
  - Hóa đơn chưa thanh toán (vẫn thanh toán được: `InitiateOnlinePayment` không kiểm tra trạng thái booking).
  - Hóa đơn cọc đã thanh toán: không có luồng hoàn tiền, `CREDIT_NOTE` chỉ tạo được khi `FINAL` đã `PAID` (xem H3).
- **Thêm:** không chặn hủy khi chuyến đang `IN_TRANSIT` (booking vẫn `APPROVED` trong lúc xe chạy). Thông báo chỉ gửi TS và khách, không gửi FC, tài xế, escort đã được gán.
- **Mức tin cậy:** xác nhận từ code.
- **Hướng xử lý:** khi hủy: hủy kế hoạch và lộ trình, trả xe và nhân sự, hủy hóa đơn chưa trả, chặn nếu đang `IN_TRANSIT`, và có luồng hoàn cọc rõ ràng.

### H3. Hóa đơn cuối (`FINAL`) và hóa đơn bồi thường không bao giờ tạo được

- **Chuyện gì xảy ra:** tạo hóa đơn `FINAL` yêu cầu `Transport.Status == COMPLETED`; hóa đơn `CREDIT_NOTE` yêu cầu đã có `FINAL` ở trạng thái `PAID`. Mà không có chỗ nào đặt `Transport` sang `COMPLETED` (xem G3).
- **Hệ quả:** khách đặt cọc xong thì chuỗi tính tiền dừng ở đó: không có hóa đơn cuối, không có khấu trừ cọc, không có bồi thường.
- **Mức tin cậy:** xác nhận từ code (`InvoiceService/Commands.cs`: `CreateAsync`).
- **Hướng xử lý:** giải quyết cùng G3 (chốt ai đặt `COMPLETED`). Nếu chưa có luồng hành trình, cho LM đóng chuyến thủ công.

### H4. Từ chối của cơ quan bắt buộc làm hồ sơ `CLOSED` và không có đường nộp lại

- **Chuyện gì xảy ra:** khi cơ quan **từ chối** một hồ sơ nộp có `IsRequired = true`, hồ sơ chuyển `CLOSED` (có `RejectedAt`, `ClosedAt`). Ghi nhận hồ sơ nộp mới chỉ nhận khi hồ sơ là `READY_FOR_SUBMISSION`, `SUBMITTED` hoặc `PENDING`, nên không nộp lại được.
- **Hệ quả:** chuyến kẹt. Lối thoát duy nhất là LM thương lượng (hủy, hoặc về nháp rồi rơi vào H1).
- **Mức tin cậy:** xác nhận từ code (`ComplianceDossierService/AuthoritySubmissions.cs`: `RecordAuthorityDecisionAsync`, `RecordAuthoritySubmissionAsync`).
- **Hướng xử lý:** cho phép nộp lại sau khi bị từ chối (hồ sơ về `IN_PREPARATION`), hoặc có thao tác "mở lại hồ sơ" có kiểm soát và ghi audit.

### H5. Hồ sơ có thể thành `APPROVED` sai, hoặc "sống lại" sau khi đã đóng

- **Chuyện gì xảy ra:** khi ghi nhận quyết định, BE tính trạng thái hồ sơ bằng `requiredSubmissions.All(đã APPROVED)`.
  - Nếu **không có** hồ sơ bắt buộc nào khác thì `All()` trên danh sách rỗng là `true`, hồ sơ thành `APPROVED`. Vì `IsRequired` do TS tự chọn lúc ghi nhận, một hồ sơ nộp đặt `IsRequired = false` được duyệt là đủ để hồ sơ `APPROVED`, dù không cơ quan bắt buộc nào duyệt.
  - Hàm **không kiểm tra trạng thái hiện tại** của hồ sơ. Booking đã hủy (hồ sơ `CLOSED`) mà còn một hồ sơ nộp đang `SUBMITTED`, khi cơ quan trả lời muộn thì hồ sơ bị đặt lại thành `PENDING` hoặc `APPROVED`.
  - Không có transaction hay khóa dòng. Hai quyết định đồng thời cho cùng hồ sơ đều qua được kiểm tra "chưa quyết định".
- **Mức tin cậy:** xác nhận từ code (`AuthoritySubmissions.cs`, đoạn tính `requiredSubmissions`).
- **Hướng xử lý:** yêu cầu có ít nhất một hồ sơ bắt buộc đã duyệt trước khi `APPROVED`; không đổi trạng thái khi hồ sơ đã `CLOSED`; bọc trong transaction và khóa dòng như các hàm khác.

---

## C3. Mức trung bình

### H6. Tài xế ở cửa khẩu không nộp được bằng chứng khi hồ sơ đang được mở lại

- **Chuyện gì xảy ra:** nộp bằng chứng kiểm dịch (`SubmitQuarantineProofAsync`) và thông quan (`SubmitCustomsProofAsync`) đều yêu cầu hồ sơ đang `APPROVED`, nếu không trả `409 DOSSIER_NOT_APPROVED`. Đúng cửa sổ RETURN (Phần A, Case 2) hồ sơ bị đưa về `DRAFT`.
- **Hệ quả:** kể cả báo "bị giữ lại" (`holdback`, ưu tiên khẩn cấp) cũng bị chặn, đúng lúc xe cần báo nhất.
- **Mức tin cậy:** xác nhận từ code (`QuarantineProofs.cs`, `CustomsProofs.cs`).
- **Hướng xử lý:** cho phép nộp bằng chứng khi hồ sơ đã từng `APPROVED`, hoặc luôn cho báo `holdback`.

### H7. Biên lai chờ không hết hạn, chặn LM hủy hóa đơn

- **Chuyện gì xảy ra:** khi khách bấm "Pay now" thì tạo biên lai `PENDING`. Hủy hóa đơn bị chặn nếu còn biên lai `PENDING` (`409 PAYMENT_IN_PROGRESS`). Biên lai `PENDING` chỉ chuyển `FAILED` khi khách tạo thanh toán mới hoặc LM ghi nhận thanh toán tay. Hệ thống chỉ có hai tác vụ nền (outbox và nhắc giấy tờ), không có tác vụ nào làm hết hạn biên lai.
- **Ví dụ:** khách mở cổng thanh toán rồi đóng tab. LM muốn hủy hóa đơn nhập sai thì bị `PAYMENT_IN_PROGRESS` mãi.
- **Mức tin cậy:** xác nhận từ code (`InvoiceService/Commands.cs`, `Payments.cs`).
- **Hướng xử lý:** làm hết hạn biên lai `PENDING` sau một khoảng thời gian (ví dụ 30 phút), hoặc cho LM hủy kèm đánh dấu biên lai chờ là `FAILED`.

### H8. Hóa đơn không bao giờ chuyển sang quá hạn

- **Chuyện gì xảy ra:** nhiều chỗ xử lý trạng thái `OVERDUE` (cho phép thanh toán, hủy), nhưng không có đoạn nào gán `InvoiceStatus.OVERDUE`.
- **Hệ quả:** `DueDate` chỉ để hiển thị; không có nhắc nợ, không có trạng thái quá hạn trên báo cáo.
- **Mức tin cậy:** xác nhận từ code (không có phép gán trong `Pegaxus.Service`).
- **Hướng xử lý:** thêm tác vụ nền định kỳ chuyển `ISSUED → OVERDUE` khi qua `DueDate`, ghi lịch sử và gửi nhắc.

### H9. Nút "Pay now" hiện cho hóa đơn không phải VND

- **Chuyện gì xảy ra:** cổng thanh toán chỉ nhận VND và số tiền nguyên (`UNSUPPORTED_PAYMENT_CURRENCY`, `UNSUPPORTED_PAYMENT_AMOUNT`), webhook cũng yêu cầu VND. Nhưng danh sách hành động (`PAY_NOW`) không xét tiền tệ. Ví dụ trong contract dùng `EUR`.
- **Hệ quả:** khách có hóa đơn EUR thấy nút, bấm ra lỗi 422.
- **Mức tin cậy:** xác nhận từ code (`InvoiceService/Queries.cs`, `PaymentGatewayService/Service.cs`).
- **Hướng xử lý:** chỉ trả `PAY_NOW` khi tiền tệ là VND; hóa đơn tiền tệ khác thanh toán thủ công qua LM. Hoặc chốt hệ thống chỉ dùng VND.

### H10. Không có cách hủy kế hoạch vận chuyển

- **Chuyện gì xảy ra:** trong code không có chỗ nào đặt `TransportPlanStatus.CANCELLED`. Tạo kế hoạch mới bị chặn khi booking đã có bất kỳ kế hoạch nào (`TRANSPORT_PLAN_EXISTS`, đếm cả kế hoạch đã hủy nếu có). Kế hoạch chỉ sửa được ở `DRAFT`, `PENDING`, `APPROVED`.
- **Thêm:** khi tạo hoặc sửa, ngày `PlannedStartAt`/`PlannedEndAt` không được so với `RequestedDepartureDate` của khách, nên kế hoạch có thể lệch vài tháng.
- **Mức tin cậy:** xác nhận từ code (`TransportPlanService/Plans.cs` và tìm phép gán `CANCELLED`).
- **Hướng xử lý:** thêm thao tác hủy/thay kế hoạch (liên quan H2); cảnh báo hoặc chặn khi ngày kế hoạch lệch quá ngưỡng.

---

## C4. Mức nhẹ và cần xác nhận

### H11. Thuế VAT 20% viết cứng (cần xác nhận)

- **Chuyện gì xảy ra:** `TaxAmount = Subtotal * 0.20` cho mọi hóa đơn, mọi loại, mọi tiền tệ.
- **Câu hỏi:** vận chuyển quốc tế thường có mức thuế khác (hoặc 0%). Đây có phải quy định nghiệp vụ không?
- **Hướng xử lý:** đưa mức thuế vào cấu hình, hoặc cho LM chọn theo từng hóa đơn.

### H12. Tải file lên Cloudinary khi đang giữ khóa

- **Chuyện gì xảy ra:** `RecordAuthoritySubmissionAsync` gọi tải file lên bên thứ ba **bên trong transaction** đang khóa hồ sơ. Nếu lưu DB lỗi sau đó thì file đã lên Cloudinary không còn ai tham chiếu. Nộp bằng chứng kiểm dịch/thông quan tải từng file tuần tự rồi mới lưu, cũng có thể để lại file mồ côi.
- **Mức tin cậy:** xác nhận từ code.
- **Hướng xử lý:** tải file trước, giữ khóa ngắn nhất có thể; dọn file mồ côi khi lưu lỗi.

---

## C5. Việc cần quyết định (Phần C)

| # | Cần quyết định | Liên quan |
|---|---|---|
| 1 | Khi đưa booking đã duyệt về nháp: xóa `Transport` hay giữ và dùng lại? | H1 |
| 2 | Quy tắc hủy booking sau khi đã cọc: có hoàn không, hoàn bao nhiêu, ai quyết định? | H2 |
| 3 | Ai đóng chuyến (`COMPLETED`) để tạo hóa đơn cuối? | H3, G3 |
| 4 | Cơ quan từ chối: nộp lại được không, hay phải thương lượng lại booking? | H4 |
| 5 | Cho phép nộp bằng chứng khi hồ sơ đang mở lại không? | H6 |
| 6 | Hóa đơn chỉ dùng VND, hay hỗ trợ ngoại tệ (thanh toán thủ công)? | H9, H11 |

## C6. Gợi ý thứ tự xử lý (gộp A, B, C)

1. **Chuỗi trạng thái chuyến đi:** G3 (đặt `IN_TRANSIT`/`COMPLETED`), kéo theo H3 (hóa đơn cuối) và Case 1 ở Phần A.
2. **Chặn mất tiền và kẹt quy trình:** G1, G2, H1, H2, H4.
3. **Độ đúng của hồ sơ pháp lý:** H5, H6, Case 2 ở Phần A.
4. **Vận hành hóa đơn:** H7, H8, H9.
5. **Hoàn thiện:** H10, H11, H12 và các mục nhẹ ở Phần B.

---
---

# Phần D. Rà soát bổ sung: xe, nhà cung cấp, địa điểm, tuyến, xác minh bằng chứng, lưu trữ file, form FE, múi giờ

> Phần này nối tiếp Phần C. Mã `D1`, `D2`, ... để không trùng với `Case`, `G`, `H` ở các phần trước.
> Chưa sửa gì vào code.

## Phạm vi (Phần D)

**Đã đọc thêm:** `VehicleService`, `TransportProviderService`, `RouteService`, `LocationService`, `CloudinaryService`, phần TS xác minh bằng chứng kiểm dịch (`QuarantineProofs.cs`) và đầu `CustomsProofs.cs`, và ở FE: xử lý mã lỗi, cảnh báo rời trang, định dạng ngày, nút thanh toán.

**Chưa đọc kỹ:** phần TS xác minh bằng chứng **thông quan** (chỉ đọc đầu file, giả định tương tự kiểm dịch), kiểm tra loại file thật của các đường tải file qua server, từng màn hình form FE (chỉ rà theo mẫu tìm kiếm, không đọc từng màn hình).

**Đính chính Phần C, mục H2:** các truy vấn lịch xe **có bỏ qua** chuyến đã hủy (`Transport.Status = CANCELLED`), nên xe không bị coi là bận khi lập lịch. Phần sai nằm ở chỗ khác: `Vehicle.Status` vẫn là `ASSIGNED` và bị khóa không đổi được (xem D3). Với nhân sự, kiểm tra trùng lịch của luồng đổi lộ trình không xét trạng thái chuyến nên vẫn tính là bận. Nội dung H2 đã được sửa theo.

## Bảng tóm tắt (Phần D)

| # | Vấn đề | Mức | Nằm ở |
|---|---|---|---|
| D1 | Bằng chứng nộp cơ quan, kiểm dịch, thông quan được lưu công khai trên Cloudinary | Nặng | BE |
| D2 | Không ghi được kết quả kiểm dịch "không đạt" khi chip không khớp | Nặng | BE |
| D3 | Xe kẹt ở `ASSIGNED`, không có chỗ nào trả về `AVAILABLE` hoặc lên `IN_USE` | Trung bình | BE |
| D4 | Sửa xe đang được gán không bị kiểm tra (sức chứa, hạn đăng kiểm) | Trung bình | BE |
| D5 | Vô hiệu hóa nhà cung cấp đang được gán không bị chặn hay báo | Trung bình | BE |
| D6 | Địa điểm và tuyến sửa được dù đang dùng, kể cả đổi toạ độ giữa chuyến | Trung bình | BE |
| D7 | Xác minh kiểm dịch: reject rồi vẫn finalize được, cổng thông quan không gắn theo cửa khẩu | Trung bình | BE |
| D8 | Quốc gia là chuỗi tự do, dễ phân loại sai quốc tế/nội địa | Trung bình | BE |
| D9 | Lỗi múi giờ và phụ thuộc múi giờ máy chủ | Trung bình | BE + FE |
| D10 | Form FE: bấm lại khi chuyển sang cổng thanh toán, mất dữ liệu khi rời trang, mã lỗi 409 không được xử lý | Trung bình | FE |
| D11 | Location và Route không có khóa lạc quan thật | Nhẹ | BE |
| D12 | File trên Cloudinary không bao giờ được xóa | Nhẹ | BE |

---

## Mức nặng (Phần D)

### D1. Bằng chứng nộp cơ quan, kiểm dịch, thông quan được lưu công khai trên Cloudinary

- **Chuyện gì xảy ra:** có hai đường tải file lên Cloudinary:
  1. **Đường mới (an toàn):** tài liệu hồ sơ chính. Ký chữ ký, `type = authenticated`, kiểm tra chủ sở hữu, `overwrite = false`, link xem có hạn 5 phút.
  2. **Đường cũ (`UploadFileAsync`):** hồ sơ nộp cơ quan, quyết định của cơ quan, bằng chứng kiểm dịch, bằng chứng thông quan. Dùng `RawUploadParams` không đặt `Type`, rồi lưu và trả nguyên `SecureUrl` ra API.
- **Hệ quả:** theo cách dùng SDK này, file được lưu ở chế độ mặc định (`upload`, công khai). Ai có link đều tải được, không cần đăng nhập, link không hết hạn. Đây là giấy kiểm dịch thú y, tờ khai hải quan, văn bản quyết định của cơ quan. Tên file có hậu tố ngẫu nhiên nên khó đoán, nhưng link bị lộ (chuyển tiếp, lịch sử trình duyệt, log) thì không thu hồi được.
- **Mức tin cậy:** xác nhận từ code (`CloudinaryService/Service.cs` `UploadFileAsync`; các nơi gọi: `AuthoritySubmissions.cs`, `QuarantineProofs.cs`, `CustomsProofs.cs`). Cài đặt phía tài khoản Cloudinary (nếu đã khóa truy cập công khai) tôi chưa kiểm tra được.
- **Hướng xử lý:** chuyển đường cũ sang cùng cơ chế `authenticated` + link ký có hạn như tài liệu hồ sơ; đổi các file đã lưu.

### D2. Không ghi được kết quả kiểm dịch "không đạt" khi chip không khớp

- **Chuyện gì xảy ra:** khi TS chốt kết quả (`FINALIZE`), BE luôn yêu cầu **toàn bộ** danh sách chip của mọi con ngựa phải khớp (`checklist.All(IsMatched)` và khớp số chip trong DB), bất kể kết quả là `PASSED`, `PASSED_WITH_CONDITIONS` hay `FAILED`. Nếu không khớp thì trả `400 MICROCHIP_CHECK_INCOMPLETE`.
- **Ví dụ:** cửa khẩu từ chối một con ngựa vì số chip không khớp hồ sơ. TS muốn ghi kết quả `FAILED`, nhưng chính vì có chip không khớp nên BE từ chối lưu.
- **Hệ quả:** TS chỉ còn `REJECT_PROOF` (bác bằng chứng của tài xế), không có cách lưu kết quả chính thức "không đạt". Hồ sơ kiểm dịch mất đúng bản ghi quan trọng nhất.
- **Mức tin cậy:** xác nhận từ code (`QuarantineProofs.cs`: `FinalizeQuarantineProofAsync`).
- **Hướng xử lý:** chỉ đòi khớp đủ chip khi kết quả là `PASSED` hoặc `PASSED_WITH_CONDITIONS`; với `FAILED` cho phép ghi nhận chip không khớp kèm lý do.

---

## Mức trung bình (Phần D)

### D3. Xe kẹt ở `ASSIGNED`

- **Chuyện gì xảy ra:** trạng thái `ASSIGNED` được gán khi lộ trình được thẩm định (`LegalReview.cs`) hoặc khi kích hoạt đổi lộ trình. Không tìm thấy chỗ nào đưa xe lên `IN_USE` hay trả về `AVAILABLE`. Trong khi đó đổi trạng thái xe (`ChangeStatusAsync`) bị khóa với `ASSIGNED` và `IN_USE` (`VEHICLE_STATUS_LOCKED`), thông báo ghi "trạng thái do hệ thống thực hiện chuyến tự quản lý", mà hệ thống đó chưa có.
- **Hệ quả:**
  - Xe hỏng sau khi đã gán không thể đặt `MAINTENANCE` hoặc `OUT_OF_SERVICE`.
  - Xe của chuyến đã hủy, hoặc chuyến đã xong, vẫn là `ASSIGNED` vĩnh viễn và không đổi trạng thái được.
- **Mức tin cậy:** xác nhận từ code (tìm phép gán `VehicleStatus` trong `Pegaxus.Service`).
- **Hướng xử lý:** giải quyết cùng G3; thêm đường đổi trạng thái khẩn cấp có lý do và yêu cầu thay xe.

### D4. Sửa xe đang được gán không bị kiểm tra

- **Chuyện gì xảy ra:** `UpdateAsync` của xe chỉ chặn đổi `TransportMode` khi có chặng chưa xong. Các trường khác sửa tự do, kể cả khi xe đang nằm trong lộ trình đã xác nhận.
- **Ví dụ:** hạ `CapacityHorses` từ 4 xuống 2 trong khi chặng chở 3 con; hoặc lùi `RegistrationExpiryDate` về trước ngày của chặng. Cảnh báo `EXPIRED`/`EXPIRING_SOON` chỉ hiện ở màn hình xe, không báo cho FC và LM của chuyến liên quan.
- **Mức tin cậy:** xác nhận từ code (`VehicleService/Service.cs`).
- **Hướng xử lý:** khi sửa sức chứa hoặc hạn giấy tờ, kiểm tra các chặng chưa xong và báo chủ chuyến.

### D5. Vô hiệu hóa nhà cung cấp đang được gán không bị chặn hay báo

- **Chuyện gì xảy ra:** `DeleteAsync` chặn khi còn chặng chưa xong (`PROVIDER_IN_USE`). Nhưng `UpdateStatusAsync` (đổi sang `INACTIVE`, `SUSPENDED`) và `UpdateAsync` (đổi `SupportedModes`) không kiểm tra gì. Thông báo chỉ gửi chung cho LM và FC, không chỉ rõ chuyến bị ảnh hưởng.
- **Thêm:** điều kiện chặn xóa tính cả chặng đã bị thay thế (`SupersededAt`) nên có provider không xóa được vì một chặng đã bỏ.
- **Mức tin cậy:** xác nhận từ code (`TransportProviderService/Service.cs`).
- **Hướng xử lý:** khi đổi trạng thái hoặc phương thức, liệt kê và báo các chặng đang dùng; bỏ qua chặng đã thay thế khi kiểm tra xóa.

### D6. Địa điểm và tuyến sửa được dù đang dùng

- **Chuyện gì xảy ra:**
  - `LocationService.UpdateAsync` đổi tên, quốc gia, loại, toạ độ mà **không kiểm tra** địa điểm có đang nằm trong tuyến hay lộ trình không. Chỉ `DeleteAsync` mới chặn.
  - `RouteService.UpdateAsync` đổi điểm đi, điểm đến, phương thức vận chuyển và tính lại khoảng cách, cũng không kiểm tra tuyến đang dùng.
  - Khi toạ độ của địa điểm đổi, khoảng cách và thời gian của các tuyến đã tạo **không được tính lại**.
- **Hệ quả:** lộ trình đã thẩm định pháp lý bị đổi nền bên dưới mà không ai biết. Đặc biệt với GPS: vùng nhận biết "vào hoặc ra chặng" dựa vào toạ độ của `Location`, nên dời toạ độ giữa chuyến làm lệch vùng đó.
- **Mức tin cậy:** xác nhận từ code.
- **Hướng xử lý:** khi địa điểm hoặc tuyến đang được lộ trình chưa xong dùng, chặn sửa các trường quan trọng (toạ độ, quốc gia, điểm đi/đến, phương thức), hoặc buộc tạo bản mới.

### D7. Xác minh kiểm dịch: reject rồi vẫn finalize được, cổng thông quan không gắn theo cửa khẩu

- **Chuyện gì xảy ra:**
  - `REJECT_PROOF` chỉ đặt `Status = Rejected`, **không** đặt `IsFinalized`. Sau đó TS vẫn có thể `FINALIZE` cùng bằng chứng đó thành `Passed`, trong khi tài xế đã được báo "nộp bằng chứng mới".
  - Không có transaction hay khóa dòng: hai TS thao tác cùng lúc đều qua kiểm tra `IsFinalized`.
  - Nộp bằng chứng thông quan yêu cầu bằng chứng kiểm dịch **mới nhất** (sắp theo thời điểm nộp) là `Passed` hoặc `PassedWithConditions`, không gắn với từng cửa khẩu. Chuyến qua nhiều cửa khẩu: bằng chứng của cửa khẩu sau đang chờ xác minh sẽ chặn thông quan của cửa khẩu trước (phần này là suy luận từ cách sắp xếp).
- **Mức tin cậy:** xác nhận từ code (`QuarantineProofs.cs`, `CustomsProofs.cs`); ảnh hưởng nhiều cửa khẩu là suy luận.
- **Hướng xử lý:** chặn `FINALIZE` trên bằng chứng đã `Rejected`; bọc trong transaction và khóa; gắn bằng chứng kiểm dịch và thông quan với cùng một cửa khẩu (`LocationId`).

### D8. Quốc gia là chuỗi tự do

- **Chuyện gì xảy ra:** `Booking.OriginCountry`/`DestinationCountry` là chuỗi nhập tay, so sánh bằng `!=` để quyết định quốc tế hay nội địa (`IsInternational`). Danh sách EU trong `CountryUtils` là tên tiếng Anh cố định. `Location.Country` thì BE đổi sang chữ hoa (`ToUpperInvariant`).
- **Ví dụ:** "Vietnam", "Viet Nam", "VN", "Việt Nam" bị coi là khác nhau, nên chuyến nội địa bị xếp là quốc tế (yêu cầu cửa khẩu, thêm giấy tờ, luật đặt trước khác). Ngược lại cũng xảy ra.
- **Mức tin cậy:** xác nhận từ code.
- **Hướng xử lý:** chuẩn hóa về mã quốc gia ISO (chọn từ danh sách ở FE, kiểm tra ở BE), dùng chung cho Booking và Location.

### D9. Lỗi múi giờ và phụ thuộc múi giờ máy chủ

- **Phụ thuộc múi giờ máy chủ:** FE có hàm `toUtcZ` kèm chú thích *"BE reads +00:00 as local time on a non-UTC server (=> false BOOKING_MODIFIED)"*. `BookingService.UpdateAsync` cũng phải so sánh cả giờ UTC lẫn giờ có offset. Đây là dấu hiệu BE chạy khác nhau tùy múi giờ máy chủ. Nên kiểm thử với máy chủ không đặt UTC.
- **Ngày "hôm nay" theo UTC:** cả FE và BE tính theo UTC nên nhất quán, nhưng lệch với ngày địa phương của người dùng (Việt Nam UTC+7: từ 00:00 đến 07:00 sáng vẫn là ngày hôm qua theo UTC). Ví dụ ô chọn hạn nộp cho phép "hôm qua" theo lịch của người dùng.
- **Giờ chặng:** giờ đi và đến lưu UTC, hiển thị theo giờ trình duyệt. Tài xế ở nước khác thấy giờ khác với điều phối ở Việt Nam và không có nhãn múi giờ.
- **Ngày hết hạn:** giấy tờ xe có `ExpiryDate` được coi là `EXPIRED` ngay **trong chính ngày đó** (`remaining <= 0`), và bị từ chối khi bằng ngày đến của chặng.
- **Mức tin cậy:** phần múi giờ máy chủ là suy ra từ chú thích FE; các ý còn lại xác nhận từ code.
- **Cập nhật 27/10:** BE đã chuẩn hóa mọi timestamp trả ra là UTC có `Z` (thêm bộ ghi JSON chung cho `DateTime`) và đã chạy bộ test với máy chủ múi giờ +07. Quy ước và việc cho FE: `api-contract/datetime-utc-convention.md`. Còn lại: FE hiển thị dòng chính UTC, dòng phụ giờ máy người xem; giờ địa phương theo Location để giai đoạn sau.
- **Hướng xử lý:** chuẩn hóa mọi timestamp có `Z`; hiển thị kèm múi giờ hoặc theo múi giờ của địa điểm; quy ước rõ ngày hết hạn là bao gồm hay không.

### D10. Form FE: bấm lại, mất dữ liệu, mã lỗi không xử lý

- **Bấm lại khi sang cổng thanh toán:** `PayNowButton` tắt trạng thái chờ (`isPending`) ngay khi API trả lời, trong lúc trình duyệt còn đang chuyển trang. Khách bấm lần nữa tạo một biên lai mới, biên lai cũ thành `FAILED` (kích hoạt G2).
- **Mất dữ liệu khi rời trang:** chỉ 2 form có cảnh báo (`InvoiceFormDialog`, `TransportPlanMetadataForm`). Các form dài như đặt booking, thêm xe, tạo lộ trình, nộp tài liệu không có.
- **Mã lỗi không xử lý:** `CONCURRENT_UPDATE` (lỗi chung của middleware và của thanh toán/hủy hóa đơn), `LOCATION_MODIFIED`, `ROUTE_MODIFIED`, `UNSUPPORTED_PAYMENT_CURRENCY` không có xử lý riêng nào ở FE (0 chỗ tham chiếu). Người dùng chỉ thấy thông báo chung, không biết phải tải lại.
- **Mức tin cậy:** xác nhận từ code và tìm kiếm mã lỗi trong `pegaxus-fe/src`.
- **Hướng xử lý:** giữ nút ở trạng thái chờ đến khi trang đã chuyển; thêm cảnh báo rời trang cho form dài; thêm bảng ánh xạ mã lỗi 409 sang hành động "tải lại".

---

## Mức nhẹ (Phần D)

### D11. Location và Route không có khóa lạc quan thật

- **Chuyện gì xảy ra:** `Location` và `Route` chỉ so `UpdatedAt` trong code, không có transaction hay concurrency token trong cấu hình (khác `Vehicle`, `RoutePlan`, `TransportProvider`). Hai người cùng sửa đều qua bước kiểm tra, người sau ghi đè người trước.
- **Mức tin cậy:** xác nhận từ code và cấu hình entity.

### D12. File trên Cloudinary không bao giờ được xóa

- **Chuyện gì xảy ra:** `DeleteFileAsync` có trong dịch vụ nhưng không được gọi ở đâu. Phiên bản tài liệu cũ, file bị bác, file của booking đã hủy đều tồn tại mãi.
- **Mức tin cậy:** xác nhận từ code.
- **Hướng xử lý:** dọn file mồ côi định kỳ; xóa khi hồ sơ đóng theo chính sách lưu trữ.

---

## Việc cần quyết định (Phần D)

| # | Cần quyết định | Liên quan |
|---|---|---|
| 1 | Chuyển bằng chứng cũ sang lưu `authenticated`; xử lý các file đã lưu công khai | D1 |
| 2 | Kết quả kiểm dịch "không đạt": có cho ghi khi chip không khớp không? | D2 |
| 3 | Ai trả xe về `AVAILABLE`, và có đường đổi trạng thái khẩn cấp không? | D3, G3 |
| 4 | Khi địa điểm hoặc tuyến đang dùng: chặn sửa hay tạo bản mới? | D6 |
| 5 | Chuẩn hóa quốc gia theo mã ISO | D8 |
| 6 | Quy ước múi giờ hiển thị và ngày hết hạn | D9 |

## Gợi ý thứ tự xử lý (gộp A, B, C, D)

1. **Chuỗi trạng thái chuyến đi:** G3 (kéo theo H3, D3 và Case 1 ở Phần A).
2. **Rò rỉ dữ liệu và mất bản ghi pháp lý:** D1, D2, H5.
3. **Chặn mất tiền và kẹt quy trình:** G1, G2, H1, H2, H4.
4. **Toàn vẹn dữ liệu danh mục khi đang dùng:** D4, D5, D6, D8.
5. **Hoàn thiện:** D7, D9, D10, D11, D12 và các mục nhẹ ở Phần B, C.

---

> Kết quả kiểm thử thực tế (chạy local) nằm ở file riêng: `E2E_TestResults.md`.
