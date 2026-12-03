# Bộ nộp bài (issue #36)

Đề yêu cầu bốn thứ; tệp nào dựng từ repo thì dựng như dưới. Mọi tệp có mật khẩu đều để **ngoài repo** (repo public).

| Thứ | Tệp | Dựng thế nào |
|---|---|---|
| Tờ hướng dẫn dùng thử, 1 trang A4, PDF | mẫu `huong-dan-a4.html` (không có mật khẩu) | `scripts/make_guide_pdf.mjs`, mục dưới |
| Slide, tối đa 10 trang, PDF | ngoài repo | nội dung ở [docs/ba/15-noi-dung-slide.md](../ba/15-noi-dung-slide.md), số kỹ thuật ở HANDOFF mục "Số kỹ thuật và phép đo trước RC" |
| Mã nguồn `.zip` (≤ 100 MB), có README | ngoài repo | `uv run python scripts/make_submission_zip.py --out ..\yofina-source.zip` (quét bí mật rồi nén đúng các tệp đã commit; bản 02/12 khoảng 20 MB) |
| Video ≤ 3 phút, MP4, Google Drive "Bất kỳ ai có đường liên kết – Người xem" | `video/out/yofina-demo-v41-final.mp4` (local) | [video/README.md](../../video/README.md) |

## Đối chiếu phiên bản và nguồn số

Đọc lại trên AWS ngày 02/12 khoảng 22:00 (chỉ đọc).

| Thành phần | Đang chạy | Mã nguồn |
|---|---|---|
| Runtime `yofina_agent`, endpoint DEFAULT | **v41**, READY (01/12 21:17) | `25ce89e`, PR #75 |
| Lambda `yofina-roadmap-regen` | `$LATEST`, mã băm `2rjUpxPu…2/9E=` (01/12 22:41), trùng lượt RC | `eb0d70e`, PR #78 |
| Frontend Amplify | **job 35** (01/12 21:57) | `fa27558`, PR #76 |
| Aurora `yofina-db` | min 0, tự ngủ sau 10 phút | NFR-18 |

| Bản nộp | Dựa trên phiên bản nào | Số lấy từ đâu |
|---|---|---|
| Slide 5 | Engine `yofina_ml` chạy trên máy với ví demo của Minh | [slides/README.md](slides/README.md), [backtest-final](../research/backtest-final.md) |
| Slide 7, 8 | RC chọn lọc 02/12 trên v41, 180 lượt chấm và 13 lượt đo độ trễ; K5 từ backtest 25/11; token từ spike 21/11 | [Báo cáo RC](../research/eval-report.md#lượt-rc-chọn-lọc-0212-runtime-v41), [manifest](../research/rc-v41-20261202-results.json), [ADR-0002](../decisions/0002-xac-nhan-truoc-khi-ghi.md) |
| Slide 4 | Kịch bản chi phí khi tích hợp, không phải chi phí bản đang chạy | [Chi phí gói Cơ bản](../research/2026-12-02-chi-phi-goi-co-ban.md) |
| Slide 1, 2, 3, 9, 10 | Không phụ thuộc phiên bản, trừ ảnh màn hình | [Bảng nguồn](../ba/15-noi-dung-slide.md#bảng-nguồn-cho-mọi-số-trên-slide) |
| Video | Runtime v41; cảnh 5, 6 quay lại sau bản sửa sinh lại lộ trình (PR #78, #79) | [Lời dẫn](../../video/narration.md) |
| README gốc | RC v41, spike token, backtest; chỉ giữ số chính | [Số đo chính](../../README.md#số-đo-chính) |
| Bảng số đo và giới hạn đầy đủ | RC v41 và lượt quay video; dòng ghi v36, v40 là số cũ có nhãn phiên bản | [so-do-va-gioi-han.md](so-do-va-gioi-han.md) |
| Tờ A4 | Các bước theo lượt quay video trên v41 (PR #80, #82) | [Mẫu](huong-dan-a4.html) |

**Cùng một phép đo nhưng số khác nhau, và lý do:**

| Phép đo | Các số | Vì sao khác |
|---|---|---|
| What-if Trả sau, trọn câu | 22,3 s; 22,8 s; 23,7 s; khoảng 24 s | p50 ấm RC v41 (n=2); p95 ấm RC v41; một lượt quay video; phiên ấm v40. Slide 7 dùng p50 và ghi cỡ mẫu |
| Kiểm tra trước khi chi | 425 ms; 474 ms; 3,7 s | p95 riêng bước kiểm tra trong chat (n=6); p95 REST trên v40 (50 lần); p50 trọn câu chat |
| Bản lộ trình mới sau khi nạp sao kê | khoảng 40 s; 33–48 s; 40–60 s | Slide; lượt quay; tờ A4 (chừa thời gian cho giám khảo) |
| Lần mở đầu khi Aurora ngủ | 22,2 s; khoảng 20 s | Đo 01/12; làm tròn ở README và A4 |

Bản slide trên Canva và PDF ngoài repo chưa được đối chiếu ở bảng này. Giới hạn hành vi còn mở: [#30](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/30), [#47](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/47), [#7](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/7).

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
