# Quy ước ngày giờ: mọi thời điểm là UTC có `Z`

Cập nhật 27/10/2026. Áp dụng cho toàn bộ API. **Không có endpoint mới, không đổi tên field, không đổi kiểu, không đổi DB.** Chỉ thêm hậu tố `Z` cho một số field thời điểm đang thiếu.

## 1. Quy ước

| Loại | Ví dụ | Quy ước |
|---|---|---|
| Thời điểm (instant) trong response | `2026-10-27T08:00:00Z` | Luôn là **UTC**, luôn kết thúc bằng `Z` |
| Thời điểm trong request | `2026-10-27T15:00:00+07:00` hoặc `2026-10-27T08:00:00Z` | Gửi kèm `Z` hoặc offset. BE quy về UTC rồi lưu. **Không gửi chuỗi trần không có `Z`/offset** (BE không biết đó là múi giờ nào) |
| Ngày thuần | `requestedDepartureDate`, `expiryDate`, `issuedDate`, `dueDate` (dossier) | `yyyy-MM-dd`, **không có múi giờ**, không đổi |
| "Hôm nay" trong luật ngày của BE | Ngày khởi hành tối thiểu, giấy tờ hết hạn, ngày cấp không ở tương lai | Tính theo **ngày UTC**, không theo giờ máy chủ hay giờ người dùng |

DB lưu `timestamp without time zone` nhưng giá trị luôn là UTC. Phần này không đổi.

## 2. Thay đổi so với trước

Trước đây một số field có kiểu `DateTime` lấy thẳng từ DB nên JSON ra **không có `Z`**:

| Trước | Sau |
|---|---|
| `"uploadedAt": "2026-10-27T08:00:00"` | `"uploadedAt": "2026-10-27T08:00:00Z"` |

Giá trị giờ **không đổi**, chỉ thêm `Z` để FE (`new Date(...)`) không đọc nhầm thành giờ máy người xem. Các field vốn đã có `Z` hoặc offset (phần lớn API) và các ngày thuần không đổi.

Các field response của Compliance Dossier đã được chuẩn hóa:

| Response | Field |
|---|---|
| `DocumentVersionResponse`, `VersionResponse` | `uploadedAt` |
| `DocumentReviewResponse`, `ReviewResponse` | `reviewedAt` |
| `DossierReadinessResponse` | `readyForSubmissionAt` |
| `DocumentRequestResponse` | `requestedAt` |
| `DocumentRequestCommentResponse` | `createdAt` |
| `RequirementDetailResponse` | `satisfiedAt` |
| `DocumentResponse` | `updatedAt` |

Việc chuẩn hóa nằm ở bộ ghi JSON chung của toàn API, nên mọi field `DateTime` trả ra đều có `Z`, kể cả field không nằm trong bảng trên.

## 3. Việc cho FE

1. **Parse** mọi thời điểm bằng `new Date(value)` như cũ. Từ nay chuỗi nào cũng có `Z` nên kết quả đúng với mọi máy.
2. **Hiển thị** (đã chốt): dòng chính là giờ UTC có nhãn, dòng phụ nhỏ bên dưới là giờ theo máy người xem kèm nhãn múi giờ. Ví dụ:
   ```
   08:00 UTC, 27/10/2026
   15:00 GMT+7 (giờ của bạn)
   ```
   Nên có một helper hiển thị dùng chung và thay các chỗ đang gọi `toLocaleString` rời rạc.
3. **Gửi lên**: dùng `date.toISOString()` (ra `...Z`) hoặc chuỗi có offset. Hàm `toUtcZ` hiện có vẫn dùng được.
4. **Ngày thuần** (ngày khởi hành, hạn giấy tờ): không đổi múi giờ, hiển thị đúng như nhận.
5. **Luật ngày phía FE** ("không ở quá khứ", cận trên, cận dưới) nên so theo ngày UTC bằng một helper "hôm nay UTC" dùng chung, cho khớp BE (xem V-33 trong `VALIDATION_UX_AUDIT.md`). Ở Việt Nam, từ 00:00 đến 07:00 sáng thì ngày UTC vẫn là hôm qua, nên thông báo lỗi liên quan ngày nên ghi rõ "UTC".

## 4. Chưa làm

Giờ địa phương theo từng địa điểm (thêm múi giờ IANA vào `Location`, nhập giờ đi theo giờ nơi đi, giờ đến theo giờ nơi đến) là giai đoạn sau, chưa có trong đợt này.
