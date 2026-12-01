# specrefer-case

Nhánh `import-pool`: tài liệu đặc tả Pegaxus (vận chuyển ngựa đua) được import vào `specs/`.
Nguồn, ánh xạ, file đã bỏ và các quyết định: xem [docs/import-notes.md](docs/import-notes.md).

Kho đặc tả dùng làm **case study** cho đề tài SpecRefer (NCKH FU HCM SRC 2026).
Miền: quản lý trung tâm thể thao (đặt sân, lớp học, hội viên, báo cáo).

> Nội dung đặc tả trong `specs/` phải do nhóm tự viết từ đồ án thật. Không bịa dữ liệu,
> không dùng AI để soạn nội dung đặc tả (xem cam kết AI trong đề cương).

## Cấu trúc

```
specs/
  00-overview/      vision.md, glossary.md
  requirements/     FR-001-<slug>.md
  use-cases/        UC-001-<slug>.md
  business-rules/   BR-001-<slug>.md
  entities/         ENT-001-<slug>.md
  api/              API-001-<slug>.md
eval/               tasks, câu hỏi kiểm tra, kịch bản thay đổi, reference set
tools/check_links.py  kiểm tra tính nhất quán của link
docs/design-v0.md   thiết kế SpecRefer (index, link, quy tắc duyệt, quy tắc bảo trì)
templates/          khuôn cho từng loại tài liệu (nằm trong docs/templates/)
```

## Quy ước ID (giữ nguyên ở cả 4 điều kiện)

`FR-` requirement, `UC-` use case, `BR-` business rule, `ENT-` entity, `API-` API contract.
ID 3 chữ số, không đổi sau khi đã commit baseline.

## Quy trình git

1. Viết đặc tả **chưa có** index và link của SpecRefer (chỉ nhắc ID tự nhiên trong văn bản).
2. `git commit` rồi `git tag v0-baseline`  → snapshot cố định.
3. Lập reference set trong `eval/` **trước** khi tạo link (người lập khác người sinh link).
4. Tạo 4 nhánh từ `v0-baseline`:
   - `cond-1-free`   không thêm gì
   - `cond-2-index`  thêm `specs/INDEX.md`
   - `cond-3-links`  thêm front matter `links:` vào từng file
   - `cond-4-full`   index + links
5. Commit link do AI sinh với tiền tố `links:`; commit người sửa với tiền tố `links-fix:`
   (dùng để đếm công sức bảo trì cho RO6).
