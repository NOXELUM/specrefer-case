# SpecRefer: thiết kế v0 (bản nháp để nhóm chỉnh)

Trạng thái: **nháp giai đoạn 1**. Các tham số đánh dấu `[PILOT]` sẽ chốt sau khi chạy thử.
Mọi ví dụ trong tài liệu này là **minh họa**, không phải nội dung đặc tả thật của case.

## 1. Nguyên tắc

1. Bám đúng đề cương: 3 thành phần (index, typed links, retrieval rules) + quy tắc bảo trì link.
2. Mọi thứ là **file Markdown thường** trong repo, để agent đọc bằng công cụ có sẵn (ls, grep, đọc file).
   Không cần vector DB hay dịch vụ ngoài (đề cương loại trừ retrieval nâng cao).
3. Giữ **nhỏ và có giới hạn**: mô tả ngắn, số link có trần. Lý do: tài liệu tham khảo của đề cương
   cảnh báo mở rộng đồ thị làm tăng nhiễu, và thêm ngữ cảnh không tự động cải thiện kết quả.
4. ID có sẵn (`UC-001`, `BR-004`...) được giữ nguyên ở cả 4 điều kiện, không tính là đóng góp của SpecRefer.

## 2. Thành phần 1: Metadata index

File: `specs/INDEX.md` (một file phẳng, một dòng một tài liệu).

```markdown
| id     | path                                   | type          | role |
|--------|----------------------------------------|---------------|------|
| UC-001 | specs/use-cases/UC-001-dat-san.md      | use-case      | Luồng khách đặt một khung giờ sân |
| BR-004 | specs/business-rules/BR-004-huy-san.md | business-rule | Điều kiện và phí khi hủy đặt sân |
```

Quy tắc viết cột `role`:
- Một câu, tối đa khoảng 15 từ, nói **tài liệu này dùng để làm gì**, không tóm tắt nội dung.
- Dùng thuật ngữ của glossary để agent grep được.
- Đề cương nêu rõ mô tả ngắn có thể không đủ phân biệt tài liệu. Đây là điểm cần quan sát ở pilot.

`[PILOT]` Có cần thêm cột `area` (nhóm chức năng) không? Chỉ thêm nếu pilot cho thấy agent chọn sai tài liệu seed.

## 3. Thành phần 2: Typed traceability links

Link nằm **trong front matter YAML** của từng tài liệu (đi cùng tài liệu, sửa tài liệu là thấy link).

```yaml
---
id: UC-001
type: use-case
links:
  depends_on:
    - id: BR-004
      why: "phí và điều kiện hủy quyết định luồng thay thế khi hủy đặt sân"
    - id: ENT-002
      why: "thực thể lịch sân mà use case đọc và ghi"
  depended_by:
    - id: API-003
  related:
    - id: UC-002
      why: "cùng thao tác trên lịch sân, dễ xung đột khi sửa"
---
```

### Ba loại link và phép thử chọn loại

| Loại | Nghĩa | Phép thử |
|---|---|---|
| `depends_on` | Tài liệu này **cần** đọc tài liệu kia thì mới hiểu hoặc cài đúng | "Nếu không biết B, A có bị cài sai không?" Nếu có, A depends_on B |
| `depended_by` | Nghịch đảo của `depends_on`: các tài liệu phụ thuộc vào tài liệu này | Phải khớp tuyệt đối với `depends_on` ở phía kia (script kiểm tra) |
| `related` | Liên quan ngữ cảnh, đọc thêm có ích nhưng không bắt buộc | "Đọc B có giúp nhưng A vẫn đúng nếu bỏ qua B?" |

Ràng buộc để kiểm soát nhiễu:
- `why` bắt buộc với `depends_on` và `related`, một câu ngắn. Agent dùng nó để quyết định có theo link không.
- `related` tối đa **3** mục mỗi tài liệu `[PILOT]`.
- Không tự trỏ vào chính mình; mọi id phải tồn tại.
- Không dùng `depends_on` chỉ vì hai tài liệu nói về cùng một chủ đề (đó là `related`).

## 4. Thành phần 3: Quy tắc duyệt theo vai trò

### 4.1 Consumer agent (lấy ngữ cảnh cho một task)

1. Đọc `specs/INDEX.md`; chọn **tài liệu seed** khớp với mô tả task (kể cả khi task không nêu tên).
2. Với mỗi seed: đọc file, rồi theo `depends_on` **đệ quy tới độ sâu 2** `[PILOT]`. Luôn theo.
3. Với seed (không đệ quy): xét `related`; chỉ đọc nếu `why` liên quan trực tiếp tới task.
4. **Không** theo `depended_by` (đó là hướng của maintainer).
5. Dừng khi hết link cần theo hoặc đạt trần **12 file** `[PILOT]`. Báo danh sách đã đọc.

### 4.2 Maintainer agent (xác định tài liệu cần xem xét sau thay đổi)

1. Đầu vào: tài liệu thay đổi và mô tả thay đổi.
2. Theo `depended_by` **đệ quy tới độ sâu 2** `[PILOT]` → nhóm **cần review**.
3. Với tài liệu thay đổi (không đệ quy): xét `related` → nhóm **nên xem xét**, kèm lý do.
4. Đầu ra: danh sách ứng viên theo hai nhóm, mỗi mục có đường dẫn và lý do. **Không tự sửa tài liệu**
   (ngoài phạm vi đề cương).

## 5. Quy tắc bảo trì link

1. **AI sinh link** theo quy tắc ở mục 3 (prompt cố định, lưu trong `docs/`). Commit tiền tố `links:`.
2. Chạy `python3 tools/check_links.py` trước khi review: bắt id sai, thiếu `why`, `depends_on`/`depended_by` lệch nhau, quá trần `related`.
3. **Người review** diff link; mọi chỉnh sửa của người commit với tiền tố `links-fix:`.
4. Khi một đặc tả đổi: AI đề xuất cập nhật link, người duyệt, rồi chạy lại script.
5. Đếm cho RO6 bằng git: số commit `links:` so với số commit đổi đặc tả, và số commit `links-fix:`.

## 6. Bốn điều kiện thí nghiệm (nhánh git từ `v0-baseline`)

| Nhánh | `specs/INDEX.md` | front matter `links:` |
|---|---|---|
| `cond-1-free` | không | không |
| `cond-2-index` | có | không |
| `cond-3-links` | không | có |
| `cond-4-full` | có | có |

Ở `cond-3-links`, agent không có index nên phải tìm seed bằng ls/grep rồi mới theo link.

## 7. Câu hỏi cần chốt (nhóm bàn, hỏi mentor)

- Độ sâu duyệt và trần số file: bắt đầu 2 và 12, điều chỉnh sau pilot.
- Trường `why`: có làm tăng chi phí token đáng kể không? Có thể thử bỏ ở một biến thể (ứng viên cho RQ4).
- Reference set do ai lập cho task nào (chia chéo giữa hai tác giả).
- Agent và mô hình dùng cho thí nghiệm, và cố định phiên bản nào.
- Cách ghi lại hoạt động của agent (số file mở, tool call, token) cho phần đo chi phí.
