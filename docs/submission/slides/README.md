# Slide 5, 7, 8, 10 (issue #37)

Ảnh 16:9 (3840 × 2160) kéo vào Canva. Mọi số có nguồn trong repo; chân mỗi slide ghi nguồn.

| Tệp | Việc |
|---|---|
| `engine_data.py` | Chạy engine `yofina_ml` trên ví demo của Minh, ghi `engine-data.json` (400 trong 10.000 đường, P10/P50/P90, ngày cạn, chi theo tuần) |
| `make-slide-5.mjs` | Slide 5 "AI at the core" |
| `make-slides-7-8-10.mjs` | Slide 7, 8, 10. Số RC ở hằng `EVAL`; có link video thì điền `VIDEO_URL` để slide 10 thêm QR |

```powershell
uv run python docs/submission/slides/engine_data.py docs/submission/slides/engine-data.json
node docs/submission/slides/make-slide-5.mjs
node docs/submission/slides/make-slides-7-8-10.mjs
```

Ra `build/slides/`. Cần Chrome, `npm ci` trong `video/` (thư viện `qrcode`) và ảnh chụp app ở `video/public/rec/` (không có trong repo; đổi thư mục bằng `YOFINA_REC`). `scene-8-rules.png` là khung giây thứ 5 của `scene-8.mp4`.

Nguồn số: slide 5 hình 1 và 3 từ `engine-data.json`, hình 2 từ [backtest-final](../../research/backtest-final.md) (hũ dày, 120 ngày, ngày 30). Slide 7 từ [backtest-final](../../research/backtest-final.md) mục K5, [backtest-phase-2](../../research/backtest-phase-2.md) §2.1 và [RC v41](../../research/eval-report.md#lượt-rc-chọn-lọc-0212-runtime-v41). Slide 8 từ [spike Gateway](../../research/spike-agentcore-gateway-identity.md) §5 và RC v41.
