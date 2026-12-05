---
name: specrefer-case-maintain
description: Bảo trì kho đặc tả specrefer-case (Pegaxus, flow 1–4) — quy ước ID và link, chạy kiểm tra, tách node, sinh lại inventory, quy trình sửa đặc tả. Dùng khi sửa specs/, thêm link, đổi ID hoặc cập nhật docs/ trên repo này.
---

# Bảo trì specrefer-case

Kho đặc tả dùng làm case study cho đề tài SpecRefer. Tài liệu này dành cho người/agent **bảo trì repo**,
không phải hướng dẫn cho agent trong thí nghiệm (điều kiện `cond-1`…`cond-4` không được nhận thêm hướng dẫn ngoài thiết kế).

## Nhánh

| Nhánh | Vai trò | Quy tắc |
|---|---|---|
| `main` | Khung repo, baseline sau này | Không merge/tag nếu chưa được yêu cầu; khi merge `import-pool` dùng squash |
| `source-full` | Bản lưu nguồn đầy đủ, **chưa ẩn danh** | Chỉ lưu trữ, không merge, repo giữ private |
| `import-pool` | Đặc tả đã ẩn danh, flow 1–4 | Nhóm cùng push; luôn `git fetch` trước khi làm |
| `fill-ids` | ID, tách node, **chưa có link** | Giữ không link để so sánh |
| `links-br` | Từ `fill-ids`: link BR theo spec-linker, `specs/SPEC_INDEX.md` | Nhánh làm link |

## Cấu trúc specs/ và ID

Mỗi file `.md` trong `specs/` là một **node**; ID nằm ở đầu dòng H1: `# BR-033: Giới hạn thời gian lái…`.

| Loại | File | Ví dụ |
|---|---|---|
| UC | `use-cases/use-case-details/flow*/UC-xx-<slug>.md` | `UC-43` |
| OV | `00-overview/*.md` (giữ tên cũ vì đang được nhắc) | `OV-01` = overall.md |
| MAN | `business-rules/incident_manual.md` (giữ tên cũ) | `MAN-01` |
| BR | `business-rules/BR-xxx.md` | `BR-033`, `BR-BOOKING-02` |
| API | `api/flow<N>/API-F<N>-<NHÓM>.md` — một nhóm `##` một file | `API-F3-ROUTE-PLAN` |
| ENT | `entities/ENT-<Bảng>.md` — một bảng data dictionary v10 một file | `ENT-Transport` |

- Tên file phải bắt đầu bằng ID (trừ `00-overview/*` và `incident_manual.md`).
- File BR/API/ENT đã tách có dòng `Nguồn: archive/split-sources/<file gốc>:<dòng>`; file API có dòng `Mã endpoint: RP1, …`.
- Không phải node: `SPEC_INDEX.md`, file `.dbml`. 2 file use case catalog đã xóa ở nhánh `links-br`.
- `archive/split-sources/` giữ file gốc trước khi tách (bản chụp, **không sửa**). `archive/NOT_USE_UC-50-…` là UC đã bãi bỏ.
- Ánh xạ: `docs/split-map.md` (ID → file mới → file gốc → dòng), bảng UC cũ → mới trong `docs/import-notes.md`.

## Quy tắc link (chuẩn spec-linker)

Bản đầy đủ của skill ở [.agent/spec-linker/](../.agent/spec-linker/SKILL.md). Kiểm chéo bằng script của skill:
`python3 .agent/spec-linker/scripts/validate_links.py --index specs/SPEC_INDEX.md --root .`

Link khai trong front matter YAML **trước** dòng H1:

```yaml
---
id: UC-43
links:
  depends_on:
    - ref: BR-033
      why: "Giới hạn giờ lái khi validate Route Plan"
  required_by:
    - ref: UC-59
      why: "..."
  related:
    - ref: UC-47
      why: "Lập Route Plan dự phòng sau plan chính"
---
# UC-43: …
```

| Loại | Phép thử |
|---|---|
| `depends_on` | Không đọc B thì A có thể cài sai không? Có → A `depends_on` B. |
| `required_by` | Nghịch đảo chính xác của `depends_on`, không tự viết riêng. |
| `related` | Đọc B có ích nhưng không đổi việc A phải làm. Đối xứng; mềm: tối đa 3 mỗi file. |

- `why` bắt buộc cho cả 3 loại, tối đa 12 từ. Phân vân thì chọn `related`.
- `depends_on` không giới hạn số lượng. Không thêm link bắc cầu A→C nếu A không tự phụ thuộc C.
- Chỉ link theo điều đặc tả nói hoặc hàm ý rõ; không link vì giống chủ đề. Không sửa thân bài.
- `ref` là ID node. **Mã endpoint (`RP1`, `IV2`) không làm đích**: link tới nhóm API chứa nó, ghi mã vào `why`.
- Sau mỗi đợt link: ghi `docs/LINK_CHANGELOG.md`, nêu link chưa chắc cho người duyệt.
- Commit link do AI sinh: tiền tố `links:`; người sửa link: `links-fix:`.

## Lệnh

Chạy từ gốc repo; cần `pip install pyyaml`.

```bash
# 1. Kiểm ID và link (mã thoát 0 = sạch)
python3 tools/check_links.py specs
#    nhánh links-br: 241 tài liệu, 175 mã endpoint, 0 lỗi; depends_on 23, required_by 23, related 84

# 2. Kiểm chứng tách còn nguyên văn: tách lại vào thư mục tạm CHƯA tồn tại rồi so với specs/
python3 tools/split_nodes.py archive/split-sources --ids-file docs/scope-ids.txt \
    --out /tmp/split-test/out --map /tmp/split-test/split-map.md      # mong đợi 6 dòng OK
diff -rq /tmp/split-test/out specs | grep -v "Only in specs"
#    chỉ được khác ở file đã sửa sau khi tách (ghi trong docs/import-notes.md) và ở front matter link

# 3. Liệt kê ID có thể tách (để lập docs/scope-ids.txt)
python3 tools/split_nodes.py archive/split-sources --list

# 4. Sinh lại docs/inventory.md và specs/SPEC_INDEX.md sau mỗi lần đổi ID, thêm/xoá node hoặc đổi tiêu đề
python3 tools/build_inventory.py
python3 tools/build_index.py      # Role đã sửa tay được giữ nguyên
```

`tools/anonymize.py` (regex, mặc định dry-run, `--apply` để ghi) chỉ dùng khi nhập thêm tài liệu từ nguồn.

## Quy trình sửa đặc tả

1. `git fetch` và kiểm tra nhánh trước khi làm; nếu lệch với remote thì hỏi trước khi gộp.
2. Chỉ sửa trong phạm vi **flow 3–4** (flow 1–2 là phần của thành viên khác) trừ khi được yêu cầu.
3. Chỉ trích xuất nguyên văn, không suy diễn; chỗ mơ hồ thì dừng và hỏi.
4. Đề xuất bảng thay thế chính xác `file:dòng | cũ | mới`, **chờ duyệt** rồi mới áp; giữ nguyên CRLF/BOM.
5. Sau khi sửa: chạy lệnh 1 (và lệnh 4 nếu đổi ID/tiêu đề); ghi lại trong `docs/import-notes.md`.
6. Commit: sửa nội dung đặc tả `spec-fix:`, tách node `spec-split:`, công cụ `tools:`, tài liệu `docs:`.
7. Không thêm dòng ghi công/trailer của công cụ AI vào commit, PR hay file.

## Còn mở (chờ nhóm)

- Phần ngoài node (Quy ước chung, Object dùng chung, Mapping UC → API của API; mở đầu/Phụ lục BR; Quy ước data dictionary)
  chỉ còn ở `archive/split-sources/`.
- Link UC/API/ENT chưa đánh.
- `RP8` nằm ở 2 nhóm (`API-F3-ROUTE-PLAN`, `API-F3-XAC-NHAN-PHAP-LY-CUA-TS`).
- `BR-PL-01`…`BR-PL-05` (UC-40, UC-41, flow 2) được nhắc nhưng không có định nghĩa — để nguyên.
