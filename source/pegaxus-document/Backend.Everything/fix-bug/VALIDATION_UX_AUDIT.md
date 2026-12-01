# Rà soát validate toàn hệ thống và hướng giải quyết

Ngày: 2026-10-18 · Người yêu cầu: Hank · Phạm vi: `pegaxus-be` + `pegaxus-fe`

> **Cách rà soát:** chỉ đọc code (validator, service, cấu hình EF, schema/form FE). **Chưa chạy** hệ thống hay DB thật.
> Các hậu quả ghi "theo hành vi chuẩn của PostgreSQL" là suy ra từ cấu hình cột, chưa tái hiện bằng request thật.
> **Trạng thái (2026-10-18):** các quyết định đã chốt nằm ở **mục 0**. Các con số còn lại ở mục 5 được dùng làm chuẩn cho BE; FE đồng bộ theo BE. Chưa sửa code.

---

## 0. Quyết định đã chốt

| # | Nội dung | Chốt bởi |
|---|---|---|
| D-1 | Invoice `quantity`: **số nguyên, 1 đến 5000** (scale 0). Thay trần cũ 99 999 999 | Hank |
| D-2 | Toạ độ lat/long: **4 chữ số thập phân** (khớp Geoapify và cột `numeric(10,4)`, không cần migration). Điểm **(0, 0) bị từ chối**. Toạ độ lấy từ Geoapify được FE làm tròn về 4 chữ số trước khi gửi; BE từ chối nếu vượt 4 chữ số (không tự làm tròn) | Hank |
| D-3 | Số thập phân: dấu **`.`** là dấu thập phân (`1.5`). **Không nhập dấu `,`** (nhập `1000`, không nhập `1,000`). Mọi ô nhập số thập phân có placeholder **`1000.01`** để người dùng nhìn ra định dạng | Hank |
| D-4 | Các giới hạn còn lại: **BE validate theo bảng mục 5**, FE validate theo BE (BE là nguồn sự thật) | Hank |
| D-5 | Giới hạn kích thước body JSON: **1 MB** (lưới an toàn, trả 413; giới hạn từng trường vẫn do validator quyết định) | Hank |
| D-6 | Vượt biên thì **từ chối (400/422)**, không làm tròn im lặng | Mặc định, Hank không phản đối |
| D-7 | Đồng bộ FE/BE bằng **bảng giới hạn + test đối chiếu** (4.3, phương án 1) | Mặc định |
| D-8 | **Chưa thêm CHECK constraint** ở DB | Mặc định |
| D-9 | MRN: chỉ giới hạn độ dài (≤ 100), **không** kiểm định dạng 18 ký tự | Mặc định |
| D-10 | **Múi giờ/UTC: chốt 27/10.** DB và mọi thời điểm trong API đều là UTC có `Z` (BE xong). FE hiện dòng chính UTC, dòng phụ giờ máy người xem. Chưa làm giờ địa phương theo Location. Xem `api-contract/datetime-utc-convention.md` | Hank |

Ghi chú cho D-3: placeholder `1000.01` (không có dấu phân tách nghìn) để khớp đúng thứ ô nhập chấp nhận.

---

## 1. Ví dụ gốc: nhập `0.0000000000000000000001` kg

Một giá trị đi qua 3 lớp và **không lớp nào chặn**:

| Lớp | Code hiện tại | Kết quả với `0.0000000000000000000001` |
|---|---|---|
| FE (`features/horse/pages/AddHorsePage.tsx`) | `requiredNumber`: `Number.isFinite(n) && n >= 0`; input `type="number" min="0" step="0.1"` | `Number("0.0000000000000000000001")` = `1e-22` → hợp lệ. Còn chấp nhận cả `0` (trong khi BE từ chối `0`). |
| BE (`Horse/Service.cs` → `ValidateMeasurement`) | chỉ `value <= 0` → lỗi | `1e-22 > 0` → qua. Không có cận trên, không giới hạn số chữ số thập phân. |
| DB (`HorseConfiguration`) | `weight_kg numeric(6,2)`, `height_cm numeric(5,2)` | PostgreSQL **làm tròn im lặng** về `0.00` → lưu cân nặng **0 kg**. Ngược lại, giá trị ≥ 10 000 kg (cân nặng) hoặc ≥ 1 000 cm (chiều cao) làm tràn cột → lỗi `22003` → hiện là **500**. |

Hai hậu quả đều xấu: dữ liệu rác vào DB (0 kg, 99 999 kg hợp lệ ở BE nhưng bị DB từ chối) và lỗi 500 thay vì thông báo chỉnh được ở form.

**Nguyên nhân gốc (áp dụng cho cả hệ thống):** BE kiểm tra "dương/không âm" nhưng **không** kiểm tra 3 thứ: *khoảng hợp lý theo nghiệp vụ*, *số chữ số thập phân tối đa*, và *khớp với kích thước cột DB*. FE và BE cũng tự định nghĩa luật riêng nên lệch nhau.

---

## 2. Nguyên tắc validate đề xuất (áp dụng chung)

1. **Mọi số đo có 3 ràng buộc:** `min`, `max` (theo nghiệp vụ) và `scale` (số chữ số thập phân tối đa). Từ chối thay vì làm tròn im lặng.
2. **Luật nghiệp vụ nằm trong khoảng DB cho phép.** `max` của nghiệp vụ luôn nhỏ hơn giới hạn cột. DB chỉ là lưới an toàn cuối.
3. **Một nguồn sự thật cho giới hạn.** BE định nghĩa hằng số một chỗ; FE dùng đúng số đó (xem 4.3). Cấm hard-code số trong từng form.
4. **BE là chốt chặn cuối, FE là UX.** Luật nào FE có thì BE phải có (FE bị bypass được). Luật BE có thì FE nên báo sớm, cùng câu chữ.
5. **Lỗi dữ liệu luôn là 4xx có `errorCode` và tên field**, không bao giờ 500.
6. **Văn bản:** trim, chuẩn hoá khoảng trắng, loại ký tự điều khiển, kiểm tra độ dài sau khi trim.
7. **Ngày:** luôn có cận dưới và cận trên hợp lý, không chỉ "không ở tương lai".

---

## 3. Danh sách phát hiện

Mức độ: **P0** = sai dữ liệu hoặc lỗi 500 người dùng chạm được ngay · **P1** = lệch FE/BE, thiếu cận hợp lý · **P2** = tinh chỉnh UX.

### 3.1 Số đo và tiền tệ

| ID | Mức | Nơi | Hiện trạng | Hậu quả | Hướng sửa |
|---|---|---|---|---|---|
| V-01 | P0 | Horse `weightKg`, `heightCm` (FE + BE + DB) | Xem mục 1. FE cho `>= 0`, BE `> 0`, không cận trên, không giới hạn scale | `1e-22` → lưu `0.00`; giá trị lớn → 500 | Khoảng và scale ở mục 5; thêm validator BE; FE dùng `NumberField` (4.2) |
| V-02 | P0 | Invoice `quantity` | Validator: `0 < qty < 10 000 000 000`, nhưng cột `invoice_item.quantity` là `numeric(10,2)` (tối đa 99 999 999,99) | `qty` từ 100 000 000 trở lên qua validator rồi **tràn cột → 500** | **Đã chốt D-1:** số nguyên 1 đến 5000; BE từ chối số lẻ; FE đồng bộ |
| V-03 | P0 | TransportPlan `estimatedDistanceKm`, `estimatedDurationMinutes` (BE `Plans.cs`) | BE chỉ chặn `< 0` (cho phép `0`), không cận trên, không scale. Cột `numeric(10,2)`. FE có `max 99 999 999,99` nhưng không giới hạn số thập phân | `1e-22` → `0.00`; ≥ 100 000 000 → 500 nếu bypass FE. Thời lượng không có cận trên nghiệp vụ | Distance `> 0` và ≤ cận nghiệp vụ, scale 2; duration nguyên, cận nghiệp vụ |
| V-04 | P1 | Employee create (`Employee/Service.cs`) | `Email` chỉ trim + lower; **không thấy validator kiểm tra định dạng/độ dài** (các module Auth/Provider đều có `.EmailAddress()`) | Email sai định dạng lọt vào DB; `MailService` dùng `new MailAddress(...)` có thể ném `FormatException` sau commit | Thêm `EmailAddress().MaximumLength(255)` như Auth |
| V-05 | P1 | LocationTracking `speedKmh`, `accuracyMeters`, `headingDegrees` | Speed/accuracy chỉ `>= 0`, không cận trên; heading `0..359` làm `359.5` bị từ chối trong khi `[0, 360)` hợp lệ | Speed `1e9` km/h lọt vào DB; heading 359.5 báo lỗi oan | Cận trên theo mode (ROAD/SEA/AIR) hoặc cận chung; heading `[0, 360)` |
| V-06 | P1 | Toạ độ (Booking, Location, Tracking) | Chỉ kiểm tra `-90..90` / `-180..180`. Cột `numeric(10,4)` | Nhập 10 chữ số thập phân bị làm tròn im lặng; `(0, 0)` ("Null Island") được chấp nhận | **Đã chốt D-2:** scale ≤ 4 (giữ cột `numeric(10,4)`), từ chối `(0,0)`; FE làm tròn toạ độ Geoapify về 4 chữ số trước khi gửi |
| V-07 | P1 | ComplianceRequirement `validityPeriodDays` | Chỉ `> 0`, không cận trên | `int.MaxValue` ngày có thể làm tràn phép cộng ngày ở nơi dùng giá trị này (chưa kiểm tra chỗ dùng) | Cận trên, ví dụ ≤ 3650 (cùng mức `LeadTimeDays` đã có) |
| V-08 | P2 | RouteChange `estimatedExtraCost`, Invoice `price` | Cận trên `9 999 999 999 999 999` VND (~10 triệu tỷ) | Không lỗi nhưng không có ý nghĩa nghiệp vụ; dễ nhập thừa số 0 | Cận nghiệp vụ thực tế (mục 5) + FE hiển thị định dạng nghìn khi gõ |
| V-09 | P2 | HorseHealthLog (tham chiếu tốt) | Nhiệt độ 1 chữ số thập phân, dải sinh học ở service trả 422 `VITAL_SIGNS_OUT_OF_RANGE` | Đúng hướng | Giữ làm mẫu; chuyển dải vào validator nếu muốn lỗi theo field |

### 3.2 Văn bản và định dạng

| ID | Mức | Nơi | Hiện trạng | Hướng sửa |
|---|---|---|---|---|
| V-10 | P1 | Phone (Account, Employee, Provider, Handover) | BE chỉ `MaximumLength(30)`. Chỉ FE (`features/accounts/schemas.ts`) có regex 8–15 chữ số | Thêm regex/`PhoneNumber` helper ở BE, dùng chung mọi module |
| V-11 | P1 | Họ tên (`FullName`, `HorseName`, `ContactName`...) | BE chỉ độ dài; FE account có regex ký tự. Horse/Handover không có | Helper `Text.NormalizeName`: trim, gộp khoảng trắng, chặn ký tự điều khiển; regex theo ngữ cảnh |
| V-12 | P2 | Ký tự điều khiển / khoảng trắng thừa | `NotEmpty()` của FluentValidation đã từ chối chuỗi toàn khoảng trắng, nhưng `MaximumLength` đếm **trước** khi trim và không có chỗ nào loại ký tự điều khiển (tab, xuống dòng trong tên, ký tự zero-width) | Chuẩn hoá trước khi validate; kiểm tra độ dài **sau** trim |
| V-13 | P2 | `Country` | Booking bắt buộc nằm trong danh sách EU/UK; Account/Handover là text tự do tối đa 100 ký tự | Dùng một danh sách quốc gia chung cho chỗ nào cần nhất quán |

### 3.3 Ngày giờ

| ID | Mức | Nơi | Hiện trạng | Hướng sửa |
|---|---|---|---|---|
| V-14 | P1 | Horse `dateOfBirth` | Chỉ chặn tương lai → `1900-01-01` hợp lệ | Cận dưới (ngựa tối đa ~40 năm), ví dụ `>= hôm nay − 40 năm` |
| V-15 | P1 | Account `dateOfBirth` | Chỉ chặn tương lai | Tuổi tối thiểu/tối đa hợp lý (ví dụ 16–120) |
| V-16 | P2 | Invoice `dueDate`, Vehicle `registrationExpiryDate`/`insuranceExpiryDate` | Chỉ chặn quá khứ, không cận trên (năm 9999 hợp lệ) | Cận trên, ví dụ ≤ hôm nay + 10 năm |
| V-17 | tốt | Booking `requestedDepartureDate` | Nội địa tối thiểu 3 tuần, quốc tế tối thiểu 2 tháng, không có ngày tối đa (cập nhật 26/10/2026) | Giữ làm mẫu |

### 3.4 Lỗi hệ thống và lệch FE/BE

| ID | Mức | Nơi | Hiện trạng | Hướng sửa |
|---|---|---|---|---|
| V-18 | P0 | `GlobalExceptionHandlerMiddleware` | Chỉ ánh xạ `SerializationFailure`/`DeadlockDetected` (409) cho `DbUpdateException`. **Không có** ánh xạ cho `22003 numeric_value_out_of_range`, `22001 string_data_right_truncation` | Mọi lỗi tràn cột còn sót ra thành 500 `SYSTEM_ERROR`. Thêm ánh xạ lưới an toàn → 400/422 `VALUE_OUT_OF_RANGE` / `VALUE_TOO_LONG` (không thay cho validator) |
| V-19 | P1 | Lệch FE ↔ BE | Horse: FE `>=0` vs BE `>0`. Plan: FE có `max`, BE không. Phone: FE có regex, BE không. Invoice qty: FE `isSafeInteger` vs BE `<1e10` vs DB `<1e8` | Một bảng giới hạn dùng chung (4.3) + test đối chiếu |
| V-20 | P1 | Hai kiểu validate trong BE | Horse/Account/Employee/TransportPlan/Booking-lifecycle validate bằng `throw` rải trong service; các module khác dùng FluentValidation (`Validator/`). `CODING_CONVENTIONS.md` yêu cầu validator | Khi sửa V-01/V-03, chuyển luật vào `Validator/` **giữ nguyên `errorCode` và message hiện có** (quy ước cấm đổi) |

### 3.5 UX phía FE (cho các ô nhập số)

| ID | Mức | Hiện trạng | Hướng sửa |
|---|---|---|---|
| V-21 | P1 | `type="number"` chấp nhận `e`, `+`, `-`, `1e5`; cuộn chuột có thể đổi giá trị; `Number("")` = 0 ở vài chỗ; locale vi-VN hiển thị dấu phẩy | `NumberField` dùng `type="text"` + `inputMode="decimal"`, chỉ nhận chữ số và một dấu `.` (**không nhận `,`**, theo D-3); placeholder `1000.01` |
| V-22 | P1 | Form gửi `Number(value)` → mất kiểm soát số chữ số, `JSON.stringify(1e-22)` ra `1e-22` | Giữ giá trị là **chuỗi** trong form (đã làm ở Invoice), validate bằng regex scale, chỉ parse khi submit |
| V-23 | P2 | Thông báo lỗi chung ("valid non-negative number") không nói khoảng cho phép | Thông báo kèm khoảng và đơn vị: "Weight must be between 20 and 1,500 kg (up to 1 decimal)." + hint dưới ô |
| V-24 | P2 | `step="any"` ở TransportPlan; `step="0.1"` ở Horse nhưng không ép | `NumberField` tự ép scale khi gõ và khi blur |

### 3.6 Upload file (tham chiếu báo cáo trước)

Giới hạn kích thước/định dạng không đồng nhất giữa các endpoint (avatar 2 MB, proof/decision 2 MB, chữ ký 200 KB, signed upload 5 MB); chỉ chữ ký và luồng signed upload kiểm tra nội dung thật (magic bytes). Hướng sửa nằm trong báo cáo upload đã gửi, không lặp lại ở đây.

**Cập nhật 26/10/2026:** BE đã đồng bộ mọi upload về cùng một giới hạn **10 MB** (`Limits.UploadMaxBytes`, 10 MiB): avatar, proof/decision của authority, ảnh proof, giấy tờ, ảnh sự cố và sức khỏe, signed upload. Chữ ký handover vẫn ≤ 200 KB. Các số 2/5 MB ở đoạn trên là trước khi đồng bộ.

### 3.7 Vòng 2: dossier, authority, proof, template, employee, phân trang

Nguồn: rà bổ sung ngày 2026-10-18. Cũng chỉ đọc code, chưa chạy.

| ID | Mức | Nơi | Hiện trạng | Hậu quả | Hướng sửa |
|---|---|---|---|---|---|
| V-25 | P0 | Authority submission/decision (BE `AuthoritySubmissions.cs` + FE `RecordAuthoritySubmissionDialog`) | `ValidateRequest` chỉ kiểm tra **bắt buộc**: `AuthorityName`, `SubmissionReference`. Không có giới hạn độ dài cho `AuthorityName` (cột 200), `SubmissionReference` (150), `SubmissionMethod` (100), `PermitNumber` (100). FE dialog cũng không có `maxLength` hay `max()`. `SubmittedAt` chỉ kiểm tra `!= default` (chấp nhận ngày tương lai xa). `ValidateDecisionRequest` không kiểm tra `PermitExpiryDate >= PermitIssuedDate` | Chuỗi vượt cột → `22001` → **500**; ngày giấy phép vô lý lọt vào dữ liệu | `MaximumLength` theo cột; `SubmittedAt <= now + 5 phút`; `PermitExpiryDate >= PermitIssuedDate`; FE thêm `maxLength` + zod |
| V-26 | P0 | Quarantine / Customs proof (BE `QuarantineProofs.cs`, `CustomsProofs.cs` + FE `BcpQuarantineProofPage`, `CustomsClearanceProofPage`, `*ReviewPage`) | Chỉ kiểm tra bắt buộc: `BcpName` (cột 200), `CustomsPortName` (200), `OfficialVetName` (200), `BcpReceiptNo` (100), `MrnNumber` (100). Không giới hạn độ dài. `QuickNote`, `Conditions`, `VerificationNote`, `RejectionReason` là cột `text` không giới hạn. MRN không kiểm tra định dạng. FE `z.string().min(1)` **không trim** nên chuỗi toàn khoảng trắng qua FE. `MicrochipChecklist` là chuỗi JSON trong form: JSON hỏng bị nuốt (`catch → []`) và báo `MICROCHIP_CHECK_INCOMPLETE`, sai ngữ cảnh | Tràn cột → 500; MRN rác; thông báo lỗi gây hiểu nhầm | `MaximumLength`; MRN: đề xuất regex 18 ký tự (`^\d{2}[A-Z]{2}[A-Z0-9]{13}\d$`), **cần business xác nhận**; trả `INVALID_MICROCHIP_CHECKLIST` khi JSON hỏng; FE `.trim()` |
| V-27 | P1 | Cột `text` không giới hạn, BE không kiểm tra | `ComplianceRequirement.Description`/`LegalBasis` (FE giới hạn 2000/1000, BE không); `DossierTemplate.Description` (FE 500), `DossierTemplateItem.Instruction` (FE 1000); `Vehicle.SpecialEquipment` (FE `equipmentNotes` không giới hạn); `HandoverRecord` các ghi chú `HorseConditionNote`/`DocumentHandoverNote`/`EquipmentHandoverNote`/`DiscrepancyNote` (bắt buộc nhưng không có max). Không thấy cấu hình `RequestSizeLimit` hay `MaxRequestBodySize` cho JSON | Bypass FE gửi một trường hàng MB (giới hạn thực tế là mặc định Kestrel ~30 MB) vào DB, email, notification | `MaximumLength` ở BE (số lấy theo giới hạn FE đang có); đặt `MaxRequestBodySize` thấp (ví dụ 1 MB) cho endpoint JSON, giữ giới hạn lớn cho multipart |
| V-28 | P0 | `Enum.TryParse` thiếu `Enum.IsDefined` (Employee create/update/list/status, Horse `sex`, Location `type`, Booking filters, Dossier Dashboard...) | Theo hành vi của .NET, `Enum.TryParse<T>("99", out _)` và chuỗi số/danh sách phân cách dấu phẩy **vẫn trả `true`**. Khoảng 13 điểm không chặn; chỉ `RequirementList`, `Viewing` có `IsDefined`; `AuthoritySubmissions` an toàn nhờ điều kiện phụ | `role: "99"` tạo ra giá trị enum không tồn tại; PostgreSQL enum bản địa từ chối → 500, hoặc tệ hơn nếu lưu được thì tài khoản có vai trò không xác định | Helper `EnumParser.TryParseDefined<T>`: từ chối chuỗi số, chuỗi chứa dấu phẩy, giá trị chưa định nghĩa; thay hàng loạt các điểm trên (một commit refactor riêng, giữ nguyên `errorCode` và message) |
| V-29 | P1 | Phân trang: `Skip((PageIndex - 1) * PageSize)` bằng `int` | Chỉ các module sau có chặn tràn bằng `(long)`: Vehicle, Provider, DossierTemplate, Invoice, Handover, HorseHealth, Transport, RequirementList, ComplianceRequirement, Personnel. **Không có**: Notification, Employee, Horse, Booking (list + approved), TransportPlan, Dossier Dashboard (2 danh sách), Location, Route | `pageIndex=2147483647&pageSize=100` → phép nhân tràn thành `-200` → `OFFSET` âm → PostgreSQL lỗi → **500** (tính tay, chưa chạy) | Đưa vào một validator/hàm dùng chung `Paging.Validate(pageIndex, pageSize)` có chặn `long`; thay các `ValidatePaging` cục bộ |
| V-30 | P1 | FE `AddCustomRequirementPanel` (`leadTimeDays`) | Schema chỉ `z.string().min(1)`; `type="number" min="0"` không được RHF ép. Giá trị đi qua `new Date(Date.now() + Number(x) * 86400000).toISOString()` | Từ khoảng 99,9 triệu ngày trở lên, `Date` không hợp lệ → `toISOString()` ném `RangeError` khi submit; số âm cho hạn trong quá khứ; số thập phân lọt | zod: số nguyên, `0..3650` (khớp BE `LeadTimeDays`); dùng `NumberField` |
| V-31 | P1 | Ngày ở dossier/handover/proof | `Handover.PlannedHandoverAt` không giới hạn khoảng; `CustomsClearanceProof.AtaCarnetExpiryDate` không kiểm tra; Authority `SubmittedAt` xem V-25 | Ngày vô lý (năm 1, năm 9999) | Cùng cửa sổ ngày ở mục 5 |
| V-32 | P2 | Compliance form FE (`validityPeriodDays`) | FE ép số nguyên `> 0` nhưng không cận trên (BE cũng không, xem V-07) | Số rất lớn vượt `int32` trả 400 chung chung từ model binding | Cận 3650 cả hai phía; thông báo theo trường |
| V-33 | P2 | Provider/Fleet FE | `providerFormSchema.email` dùng regex đơn giản (`^[^\s@]+@[^\s@]+\.[^\s@]+$`) trong khi BE dùng `EmailAddress()`; `futureDate` so sánh với `todayIso()` theo giờ máy người dùng còn BE dùng UTC | Lệch nhẹ giữa FE/BE ở rìa múi giờ | Dùng chung helper ngày UTC; chấp nhận lệch email nếu BE vẫn là chốt. **Phần múi giờ hoãn theo D-10** (hiện FE hiển thị lẫn UTC và giờ máy; chưa có `time_zone` trên Location; phương án đã thảo luận: A = hiển thị UTC có nhãn, B = giờ máy người xem, C = giờ địa phương của địa điểm; đề xuất làm A trước rồi C) |

**Đã rà và không thấy lỗi validate đáng kể:**

- **SignalR** (`NotificationHub`, `TransportTrackingHub`, `ComplianceDossierHub`): phương thức hub chỉ nhận `Guid` (`AcknowledgeDelivered`, `JoinTransport`, `LeaveTransport`); `ComplianceDossierHub` rỗng; payload do server dựng. `AddSignalR()` dùng mặc định (đầu vào tối đa 32 KB).
- **Notification:** `Title` (cột 200) do BE đặt, trong các mẫu đã đọc không thấy nội suy văn bản người dùng; `ActionUrl` sinh từ GUID; `Message` là `text`. Phân trang có chặn `pageSize` nhưng dính V-29.
- **Dossier tài liệu (UC21/UC22):** BE kiểm tra khá đủ độ dài (`DocumentNumber` 150, `IssuingAuthority` 200, các ghi chú 2000, lý do 500, `LeadTimeDays` 0–3650, `IssuedDate` không ở tương lai, `ExpiryDate` đối chiếu `IssuedDate` và ngày khởi hành). FE `dossier/schemas.ts` đồng bộ tốt. **Giữ làm mẫu.**
- **Entity có cột tiền nhưng chưa có đường ghi:** `Claim`, `ClaimResolution`, `EmergencyCostRequest`, `CostApprovalDecision`, `FinancialReport`, `VehicleIncidentDetail`, `HorseHealthIncidentDetail` có `DbSet` trong `AppDbContext` nhưng không được `Pegaxus.Service` hay `Pegaxus.API` truy cập (đã grep theo tên). `IncidentReport` chỉ được **đọc** (`TransportService` đếm và liệt kê sự cố đang mở), không có chỗ ghi. Nên **hiện không có đường nhập** cho nhóm này. Khi Bảo triển khai các flow tương ứng, bắt buộc dùng `Limits`/`Measurement` (cột `numeric(18,2)`, tiền VND là số nguyên).
- **Employee update:** chỉ nhận `Role` và `WorkingStatus` (không có văn bản tự do); lỗi duy nhất là V-28.

---

## 4. Giải pháp kỹ thuật

### 4.1 BE

**a. Hằng số giới hạn tập trung** (`Pegaxus.Service/Common/Limits.cs`, đặt theo quy ước "helper thuần logic vào `Common/`"):

```csharp
public static class Limits
{
    public static readonly Range<decimal> HorseWeightKg = new(20m, 1500m, scale: 1);
    public static readonly Range<decimal> HorseHeightCm = new(50m, 220m, scale: 1);
    public static readonly Range<decimal> PlanDistanceKm = new(0.1m, 30000m, scale: 2);
    public const int PlanDurationMinutesMax = 60 * 24 * 60; // 60 ngày
    public const int InvoiceQuantityMax = 5000;             // D-1: số nguyên 1..5000
    public const int CoordinateScale = 4;                   // D-2: khớp numeric(10,4)
    public const int ValidityPeriodDaysMax = 3650;
}
```

**b. Extension FluentValidation dùng lại ở mọi nơi:**

```csharp
RuleFor(x => x.WeightKg).Measurement(Limits.HorseWeightKg);
// Measurement(): NotNull -> InclusiveBetween(min,max) -> MaxScale(scale)
// MaxScale dùng decimal.GetBits (giống Vnd.IsWhole) để đếm số chữ số thập phân.
```

`Vnd.IsWhole` đã có kỹ thuật đếm scale bằng `decimal.GetBits`; tổng quát hoá thành `Decimals.ScaleOf(value)` thay vì viết mới.

**c. Lưới an toàn ở middleware:** ánh xạ `PostgresException` với `SqlState` `22003` → 422 `VALUE_OUT_OF_RANGE`, `22001` → 400 `VALUE_TOO_LONG`, kèm log. Đây chỉ là chặn cuối, không thay validator.

**d. Chuẩn hoá văn bản:** thêm vào `Common/Text.cs` các hàm `NormalizeName`, `NormalizeNote` (trim, gộp khoảng trắng, loại `char.IsControl`), gọi trước khi validate độ dài.

**e. (Tuỳ chọn) CHECK constraint trong DB** qua migration mới (ví dụ `weight_kg BETWEEN 20 AND 1500`). Chỉ làm sau khi chốt số và đã dọn dữ liệu cũ; tuân thủ quy ước không sửa migration đã áp dụng.

### 4.2 FE

Tạo `shared/components/NumberField` + helper zod `decimalString`:

```ts
// shared/lib/validation.ts
export const decimalString = (o: { min: number; max: number; scale: number; label: string; unit: string }) =>
  z.string().trim().superRefine((v, ctx) => {
    const re = new RegExp(`^\\d{1,10}(\\.\\d{1,${o.scale}})?$`)
    if (!re.test(v)) return ctx.addIssue({ code: "custom", message: `${o.label}: up to ${o.scale} decimal place(s).` })
    const n = Number(v)
    if (n < o.min || n > o.max)
      ctx.addIssue({ code: "custom", message: `${o.label} must be between ${o.min} and ${o.max} ${o.unit}.` })
  })
```

Hành vi của `NumberField`:
- `type="text"`, `inputMode="decimal"`; chỉ nhận chữ số và một dấu `.`; chặn `e`, `E`, `+`, `-` và **dấu `,`** (D-3: nhập `1000.01`, không nhập `1000.01`). Dán chuỗi chứa `,` thì báo lỗi "Use . for decimals and no thousands separator (e.g. 1000.01)".
- Placeholder của mọi ô thập phân là `1000.01`; ô số nguyên (quantity, phút, tiền VND, số ngày) không dùng placeholder này.
- Giữ giá trị là chuỗi trong form; chỉ `Number()` ở bước build request.
- Hiển thị đơn vị và khoảng hợp lệ dưới ô (hint), cùng chuỗi với thông báo lỗi.
- Khi `blur`: chuẩn hoá (cắt số 0 thừa, ép đúng scale).

### 4.3 Đồng bộ FE ↔ BE (một nguồn sự thật)

Chọn **một** trong hai, theo thứ tự đề xuất:

1. **Bảng giới hạn trong api-contract** (`pegaxus-document/api-contract/`) + hai file hằng số (`Limits.cs`, `limits.ts`) cùng số liệu, kèm **test đối chiếu**: test BE đọc bảng và kiểm tra `Limits`; lint/test FE làm tương tự. Chi phí thấp, hợp quy mô nhóm.
2. Phát hành `minimum`/`maximum`/`multipleOf` trong OpenAPI từ validator (Swagger schema filter) rồi FE sinh hằng số. Chính xác hơn nhưng tốn công thiết lập; chỉ nên làm nếu nhóm đã định sinh client từ OpenAPI.

### 4.4 Test bắt buộc kèm mỗi sửa

Bảng biên cho từng trường số, chạy ở cả BE (unit + HTTP) và FE (schema):

| Trường | Giá trị test |
|---|---|
| Weight | `null`, `0`, `1e-22`, `19.9`, `20`, `520`, `520.15` (scale), `1500`, `1500.1`, `99999`, `"abc"`, `"1e5"` |
| Quantity | `0`, `1`, `5000`, `5001`, `1.5`, `"1,000"` |
| Toạ độ | `0` và `0` (từ chối), `10.12345` (scale 5), `10.1234`, `90.0001`, `-180.0001` |
| Distance | `0`, `0.001`, `0.1`, `30000`, `30000.01`, `99999999.99` |
| Text | chuỗi rỗng, toàn khoảng trắng, ký tự điều khiển, độ dài `max` và `max+1` |
| Ngày | biên dưới, biên trên, `0001-01-01`, `9999-12-31` |

Kèm test PostgreSQL (`[PostgresFact]`) xác nhận **giá trị lớn nhất hợp lệ lưu được** và **giá trị vượt biên trả 4xx, không 500**.

---

## 5. Bảng giới hạn (chuẩn cho BE; FE đồng bộ theo BE)

Theo D-4, các số này là chuẩn cho BE. Số liệu ban đầu dựa trên kích thước cột và kiến thức chung về ngựa đua/vận chuyển; chưa có tài liệu nghiệp vụ nào trong repo quy định. Các dòng đánh dấu **(chốt)** do Hank chỉ định.

| Trường | Min | Max | Scale | Ghi chú |
|---|---|---|---|---|
| Horse weight (kg) | 20 | 1 500 | 1 | Ngựa con sơ sinh ~50 kg, ngựa kéo lớn ~1 000+ kg. Cột hiện cho tới 9 999,99 |
| Horse height (cm) | 50 | 220 | 1 | Ngựa lùn ~80 cm; ngựa rất cao ~200 cm. Cột hiện cho tới 999,99 |
| Plan distance (km) | 0,1 | 30 000 | 2 | Cột `numeric(10,2)`; vận chuyển liên lục địa tối đa vài chục nghìn km |
| Plan duration (phút) | 1 | 86 400 | 0 | 60 ngày; hiện FE cho tới ~2,1 tỷ |
| Invoice quantity **(chốt)** | 1 | 5 000 | 0 | Số nguyên; thấp hơn nhiều so với giới hạn cột `numeric(10,2)` |
| Invoice price / extra cost (VND) | 1 | ví dụ 1 000 000 000 000 | 0 | Nghiệp vụ tài chính cần chốt trần thực tế |
| Validity period (ngày) | 1 | 3 650 | 0 | Khớp `LeadTimeDays` đã có |
| Tracking speed (km/h) | 0 | 1 000 | 1 | Cần phân biệt ROAD/SEA/AIR nếu muốn chặt hơn |
| Tracking accuracy (m) | 0 | 10 000 | 1 | |
| Heading (độ) | 0 | < 360 | 1 | Sửa lỗi 359.5 |
| Horse date of birth | hôm nay − 40 năm | hôm nay | – | |
| Account date of birth | hôm nay − 120 năm | hôm nay − 16 năm | – | Tuỳ có bắt buộc tuổi tối thiểu hay không |
| Due/expiry date | hôm nay | hôm nay + 10 năm | – | |
| Toạ độ **(chốt)** | −90/−180 | 90/180 | 4 | Giữ cột `numeric(10,4)`; từ chối đúng điểm `(0, 0)`; FE làm tròn toạ độ Geoapify về 4 chữ số |
| Độ dài chuỗi theo cột (vòng 2) | – | `AuthorityName` 200, `SubmissionReference` 150, `SubmissionMethod` 100, `PermitNumber` 100, `BcpName` 200, `CustomsPortName` 200, `OfficialVetName` 200, `BcpReceiptNo` 100, `MrnNumber` 100 | – | Lấy đúng `HasMaxLength` của cột |
| Ghi chú tự do (cột `text`) | – | 2 000 | – | Trùng giới hạn đang dùng ở dossier; riêng `Description`/`LegalBasis` giữ 2 000/1 000 như FE |
| MRN | 18 ký tự | 18 ký tự | – | Định dạng đề xuất, cần business xác nhận |
| `leadTimeDays` | 0 | 3 650 | 0 | Khớp BE `LeadTimeDays` |
| `pageIndex` | 1 | sao cho `(pageIndex−1)×pageSize ≤ int.MaxValue` | 0 | Dùng chung cho mọi danh sách |
| Kích thước body JSON **(chốt)** | – | 1 MB | – | Trả 413 khi vượt. Upload file đi thẳng lên Cloudinary nên không qua giới hạn này |

---

## 6. Lộ trình triển khai

| Bước | Nội dung | Mục tiêu | Rủi ro |
|---|---|---|---|
| 1 | Middleware 22003/22001 → 4xx (V-18) | Hết 500 do tràn cột ngay lập tức | Thấp, không đổi API |
| 2 | `Limits` + extension `Measurement` + sửa V-01, V-02 (quantity 1..5000), V-03, V-06 (toạ độ scale 4, từ chối (0,0)) | Chặn dữ liệu rác ở nguồn | Trung bình: đổi hành vi (từ chối giá trị trước đây lọt). Cần quét dữ liệu hiện có trước (mục 8) |
| 3 | FE `NumberField` + `decimalString` (không nhận `,`, placeholder `1000.01`), áp vào Horse, TransportPlan, Invoice, BackupActivation, toạ độ (V-21→V-24) | UX nhập liệu | Thấp |
| 4 | Văn bản, phone, email employee, ngày (V-04, V-10→V-16) | Đồng bộ FE/BE | Thấp–trung bình |
| 5 | Test đối chiếu bảng giới hạn FE/BE (V-19), cân nhắc CHECK constraint | Chống lệch về sau | Thấp |
| 6 (vòng 2) | `Paging.Validate` dùng chung có chặn `long` (V-29) | Hết 500 do `OFFSET` âm ở 9 module | Thấp |
| 7 (vòng 2) | `EnumParser.TryParseDefined` thay các `Enum.TryParse` (V-28) | Hết role/status "ma" | Thấp–trung bình (nhiều điểm sửa, giữ nguyên errorCode) |
| 8 (vòng 2) | `MaximumLength` cho authority/proof/handover/template/vehicle + FE `maxLength` (V-25, V-26, V-27) | Hết 500 do tràn cột, chặn trường khổng lồ | Thấp |
| 9 (vòng 2) | FE `leadTimeDays` và `trim` ở form proof (V-30, V-26) | Hết lỗi runtime `RangeError` | Thấp |

Đề xuất thứ tự thực tế: 1 → 6 → 8 → 7 → 2 → 3 → 9 → 4 → 5. Các bước 1, 6, 8 chỉ biến lỗi 500 thành 4xx nên rủi ro nhất quán thấp nhất.

D-10 (27/10): BE đã chuẩn hóa thời điểm sang UTC có `Z` (xem `api-contract/datetime-utc-convention.md`). Phần hiển thị hai dòng và helper ngày UTC là việc của FE.

Thêm bước độc lập (D-5): giới hạn body JSON 1 MB (`RequestSizeLimit` hoặc cấu hình Kestrel, trả 413).

Mỗi bước là một commit riêng, đúng quy ước "không trộn refactor và fix".

---

## 7. Trạng thái các câu hỏi đã nêu

| # | Câu hỏi | Kết quả |
|---|---|---|
| 1 | Các con số ở mục 5 có đúng nghiệp vụ? | BE dùng bảng mục 5 làm chuẩn (D-4). Riêng quantity và toạ độ đã chốt (D-1, D-2). Business có thể chỉnh số sau; đổi một chỗ trong `Limits` |
| 2 | Vượt biên: từ chối hay làm tròn? | Từ chối (D-6). Toạ độ cũng từ chối khi quá 4 chữ số; FE tự làm tròn dữ liệu Geoapify |
| 3 | Cách đồng bộ FE/BE | Bảng + test đối chiếu (D-7) |
| 4 | CHECK constraint ở DB | Chưa làm (D-8) |
| 5 | MRN kiểm định dạng 18 ký tự? | Không, chỉ giới hạn độ dài (D-9) |
| 6 | Body JSON 1 MB | Chốt (D-5). Request JSON lớn nhất hiện có là phân công nhân sự (≤ 1 000 segment, ước tính vài trăm KB) |
| 7 | Múi giờ/UTC | BE xong 27/10; phần hiển thị là việc riêng của FE (D-10) |

---

## 8. Điều cần kiểm tra trước khi áp luật mới

Chạy trên DB dev (đọc-only) để biết có dữ liệu cũ vi phạm luật mới không:

```sql
SELECT count(*) FROM "Horse" WHERE weight_kg < 20 OR weight_kg > 1500 OR height_cm < 50 OR height_cm > 220;
SELECT count(*) FROM "TransportPlan" WHERE estimated_distance_km < 0.1 OR estimated_distance_km > 30000;
SELECT count(*) FROM "Horse" WHERE date_of_birth < (current_date - interval '40 years');
SELECT count(*) FROM "InvoiceItem" WHERE quantity > 5000 OR quantity <> trunc(quantity) OR quantity < 1;
SELECT count(*) FROM "Location" WHERE latitude = 0 AND longitude = 0;
```

(Tên bảng/cột lấy từ các `*Configuration.cs`; cần đối chiếu lại tên thật trước khi chạy.) Dữ liệu seed nên thuộc khoảng mới.

---

## 9. Phạm vi đã/chưa rà

**Vòng 1 (đọc kỹ):** Horse, Booking (create/lifecycle), Invoice, Payment (phần amount), TransportPlan, RouteChange, RouteOutsourcing, Vehicle, TransportProvider, HorseHealthLog, LocationTracking, ComplianceRequirement, Handover, PersonnelAssignment, Auth (register), Account (profile), Employee (create), cấu hình `HasPrecision` của các entity, FE: horse, invoice, transport-plan, route-view, route-plan, booking, accounts, location form, vehicle form.

**Vòng 2 (đã bổ sung):** ComplianceDossier (document, requirement, authority, quarantine, customs), DossierTemplate, Employee update, Notification, SignalR hubs, các entity tiền chưa có đường ghi, phân trang toàn hệ thống (so sánh chặn `(long)`), đối chiếu độ dài cột `HasMaxLength` với validator cho nhóm dossier/handover/employee/notification, enum parsing toàn `Pegaxus.Service`. FE: dossier schemas, compliance-catalog (form, panel, template), fleet (vehicle, provider), authority, quarantine, clearance.

**Vẫn chưa rà (hạn chế còn lại):**
- Đối chiếu độ dài cột `HasMaxLength` với validator cho **tất cả** entity (vòng 2 chỉ làm cho nhóm dossier/handover/employee/notification; Booking, Vehicle, Provider, Horse, Invoice đã đối chiếu ở vòng 1).
- Các `Enum.Parse` (không `Try`) đứng sau validator ở Invoice, Handover, HorseHealthLog được coi là an toàn vì có `Enum.GetNames().Contains` trước đó; chưa đọc từng điểm.
- FE: các trang xem (read-only), `route-view` ngoài `schemas.ts`, `tracking`, `notifications`, nội dung `shared/components` ngoài form bản đồ.
- Nội suy văn bản người dùng vào `Title` của notification: chỉ xác nhận ở các mẫu đã đọc, chưa soát mọi lời gọi.
- Ngữ nghĩa `leadTimeDays` của `AddCustomRequirementPanel` (FE tính hạn từ hôm nay, BE tính lùi từ ngày khởi hành) chưa đối chiếu; đây là vấn đề logic, không nằm trong phạm vi tài liệu này.

---

## 10. Trạng thái triển khai BE (2026-10-18)

BE đã áp dụng toàn bộ mục 6 phần BE (bước 1, 2, 4, 5, 6, 7, 8 và thêm giới hạn body JSON). FE (bước 3, 9) và múi giờ (D-10) **chưa làm**. Bảng giới hạn dùng chung nằm ở `api-contract/validation-limits.json`; test BE `ValidationLimitsTests.LimitsClass_MatchesTheSharedLimitsTable` đối chiếu `Limits.cs` với file này.

| Phần | Kết quả |
|---|---|
| Middleware | PG `22003` thành 422 `VALUE_OUT_OF_RANGE`, `22001` thành 400 `VALUE_TOO_LONG`, body quá 1 MB thành 413 `PAYLOAD_TOO_LARGE` |
| Phân trang | `Paging.Offset` chặn tràn `long` ở mọi danh sách còn thiếu (V-29) |
| Enum | `EnumParser.TryParseDefined` thay mọi `Enum.TryParse` (V-28), từ chối chuỗi số và danh sách phân cách dấu phẩy |
| Số đo | Horse cân nặng/chiều cao, TransportPlan quãng đường/thời lượng, quantity 1..5000, speed/accuracy/heading, `validityPeriodDays` ≤ 3650 |
| Toạ độ | Scale 4, từ chối (0, 0) cho Booking, Location, Tracking |
| Chuỗi | `MaximumLength` cho authority, proof, handover, template, vehicle, compliance requirement (V-25, V-26, V-27) |
| Văn bản | Email Employee, phone (quy tắc giống FE), `Text.NormalizeName`/`NormalizeNote` cho tên (V-04, V-10, V-11, V-12) |
| Ngày | Ngựa ≤ 40 tuổi, ngày sinh tài khoản 16 đến 120 tuổi, hạn/expiry/due ≤ +10 năm, `SubmittedAt`, ngày giấy phép, ATA carnet, `PlannedHandoverAt` (V-14 đến V-16, V-25, V-31) |
| Checklist | JSON `microchipChecklist` hỏng trả `INVALID_MICROCHIP_CHECKLIST` |

**Chưa làm hoặc chưa phủ test:** V-20 (chuyển luật `throw` của Horse/TransportPlan sang `Validator/`, mới dùng helper dùng chung); trần tiền VND (V-08); thông báo lỗi `INVALID_MICROCHIP_CHECKLIST` chưa có test riêng; CHECK constraint DB (D-8); múi giờ (D-10).

**Cần làm trước khi deploy:** chạy các câu SQL ở mục 8 trên DB dev/prod để biết dữ liệu cũ nào vi phạm luật mới.
