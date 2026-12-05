# AGENTS.md

Hướng dẫn cho agent và người **bảo trì** repo. File này không phải hướng dẫn cho agent đang được đo trong thí nghiệm,
và không được đưa vào nhánh `cond-*`.

## Nhánh

| Nhánh | Dùng để | Sửa tay |
|---|---|---|
| `create-link` | Soạn spec và link | được |
| `create-index` | Soạn index | được |
| `cond-1-free` | Thí nghiệm: chỉ spec | **không** |
| `cond-2-index` | Thí nghiệm: spec + `SPEC_INDEX.md` | **không** |
| `cond-3-links` | Thí nghiệm: spec + link | **không** |
| `cond-4-full` | Thí nghiệm: spec + index + link | **không** |

Bốn nhánh `cond-*` chỉ được khác nhau ở index và link. Chúng do script sinh ra; không commit, không merge vào.

## Sửa spec hoặc link

1. `git switch create-link && git pull`.
2. Link nằm trong front matter của từng file; quy tắc ở `.agents/skills/spec-linker/SKILL.md`.
3. Kiểm tra, phải 0 lỗi:
   ```bash
   python3 tools/check_links.py specs
   python3 .agents/skills/spec-linker/scripts/validate_links.py --root specs
   ```
4. Ghi thay đổi link vào `docs/LINK_CHANGELOG.md`. Link do AI đề xuất, người duyệt.
5. Tiền tố commit: `links:` (AI đề xuất), `links-fix:` (người duyệt sửa), `spec-fix:`, `tools:`, `docs:`.

## Cập nhật 4 nhánh thí nghiệm

Chạy sau khi đã push mọi thay đổi lên `create-link`:

```bash
git switch create-link && git pull
git fetch
python3 tools/make_conditions.py --force
git push --force-with-lease origin cond-1-free cond-2-index cond-3-links cond-4-full
```

- Chỉ push khi script báo `0 lỗi`.
- Lệnh push ghi đè 4 nhánh trên remote: báo nhóm trước khi chạy.
- Link lấy từ `origin/create-link`, index mặc định lấy từ `origin/cond-4-full`; đổi bằng `--source`, `--index-source`.
- Thêm hoặc đổi tên file spec thì index phải có dòng tương ứng, nếu không script dừng.
- Đang chạy thí nghiệm thì không sinh lại; gắn tag cho bản dùng để đo.

## Chạy thí nghiệm

- Không chạy agent được đo ngay trong repo này. Xuất từng nhánh ra thư mục trống:
  ```bash
  d=$(mktemp -d); git archive cond-1-free | tar -x -C "$d"
  ```
- Không thêm `AGENTS.md` hay hướng dẫn nào khác vào bản xuất.
- Người lập bộ đáp án (reference set) không được xem link.

## Quy tắc chung

- Không sửa thân bài spec nếu chưa được duyệt; giữ nguyên CRLF/BOM.
- Không force push các nhánh khác ngoài `cond-*`.
- Repo giữ private; không merge `source-full`.
- Chỗ mơ hồ thì dừng và hỏi.
