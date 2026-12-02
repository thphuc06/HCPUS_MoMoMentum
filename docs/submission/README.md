# Bộ nộp bài (issue #36)

Đề yêu cầu bốn thứ; tệp nào dựng từ repo thì dựng như dưới. Mọi tệp có mật khẩu đều để **ngoài repo** (repo public).

| Thứ | Tệp | Dựng thế nào |
|---|---|---|
| Tờ hướng dẫn dùng thử, 1 trang A4, PDF | mẫu `huong-dan-a4.html` (không có mật khẩu) | `scripts/make_guide_pdf.mjs`, mục dưới |
| Slide, tối đa 10 trang, PDF | ngoài repo | nội dung ở [docs/ba/15-noi-dung-slide.md](../ba/15-noi-dung-slide.md), số kỹ thuật ở HANDOFF mục "Số cho slide" |
| Mã nguồn `.zip` (≤ 100 MB), có README | ngoài repo | `uv run python scripts/make_submission_zip.py --out ..\yofina-source.zip` (quét bí mật rồi nén đúng các tệp đã commit; bản 02/12 khoảng 20 MB) |
| Video ≤ 3 phút, MP4, Google Drive "Bất kỳ ai có đường liên kết – Người xem" | `video/out/yofina-demo-v41-final.mp4` (local) | [video/README.md](../../video/README.md) |

## Tờ hướng dẫn

1. Lấy email và mật khẩu hiện tại của `giamkhao1`–`3` từ secret `yofina-demo-accounts` ra một tệp ngoài repo (chạy ở gốc repo, không in gì ra màn hình; người có quyền AWS chạy):

   ```powershell
   uv run python -c "import json,sys; sys.path.insert(0,'scripts'); from _demo_auth import demo_accounts; a=demo_accounts(); json.dump([{'name':n,'email':a[n]['email'],'password':a[n]['password']} for n in ('giamkhao1','giamkhao2','giamkhao3')], open(r'C:\moMo-wt\submission\accounts.local.json','w',encoding='utf-8'))"
   ```

2. Dựng PDF (Chrome headless; thư viện `qrcode` lấy từ `video/node_modules`, chạy `npm ci` trong `video/` nếu thiếu):

   ```powershell
   node scripts/make_guide_pdf.mjs --accounts C:\moMo-wt\submission\accounts.local.json --out C:\moMo-wt\submission\Yofina-huong-dan.pdf
   ```

   Script từ chối đường dẫn nằm trong repo, điền bảng tài khoản và mã QR (QR ứng dụng, mỗi tài khoản một QR tự đăng nhập `/#/login?demo=…`), in PDF rồi kiểm đúng 1 trang.

3. Đổi mật khẩu demo thì chạy lại cả hai bước. Đặt lại dữ liệu và xóa bộ nhớ ba tài khoản trước khi nộp.

Nội dung tờ khớp lượt quay video trên Runtime v41 (01–02/12/2026): 8 bước theo thứ tự của video, đường vào màn nạp tệp là Hồ sơ → Nạp dữ liệu.

Slide 5, 7, 8, 10: script và nguồn số ở [slides/README.md](slides/README.md).
