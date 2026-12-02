# Chi phí gói Cơ bản mỗi người dùng mỗi tháng (02/12/2026)

Cho [#33](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/33) và slide 4. Chỉ đọc log và chạy offline, không gọi model. Giá Nova 2 Lite 0,41 USD vào / 3,39 USD ra mỗi 1M token (AWS Price List 25/11), tỷ giá 26.000 ₫/USD.

## Kết luận

- **Kịch bản cơ sở khi tích hợp: khoảng 430 ₫.** Tóm tắt thói quen mỗi tuần, loại giao dịch do ví cung cấp. Phí nền 600 ₫ cho biên khoảng 28%.
- **Bản đang chạy: khoảng 1.540 ₫**, vì tóm tắt thói quen gọi model mỗi đêm. Tóm tắt mỗi tuần **chưa có trong code**, là việc sau cuộc thi.
- **Hòa vốn ở phí nền 600 ₫:** khoảng 16% giao dịch gọi model nhỏ, với tóm tắt mỗi tuần.

## Đầu vào

| Thành phần | Giá trị | Nguồn | Độ chắc |
|---|---|---|---|
| Khoản chi mỗi tháng | 97 | Ví demo `minh`: 388 khoản trong 120 ngày | Dữ liệu tổng hợp |
| Khoản chi không có hũ sẵn theo loại | 8,5% (57/671) | Sổ cái 4 persona, `count_model_calls.py` | **Yếu nhất**: ví tổng hợp đã có loại giao dịch; ví thật nhiều chuyển khoản cá nhân và QR lạ sẽ cao hơn |
| Trong đó gọi model nhỏ | 80% (236/294) | Bộ kiểm 334 dòng, đúng `Classifier` của Lambda, `count_model_calls.py` | Trung bình |
| Token một lời gọi phân hũ | 1.414 vào, 54 ra, khoảng 20 ₫ | Log `llm_call` của `yofina-classify` | Trung bình: 25 lần phân loại có gọi model nhưng số token giống hệt nhau, có thể là cùng một giao dịch thử |
| Token một lần tóm tắt thói quen | trung bình 1.949 vào, 257 ra, khoảng 43 ₫ | Log `yofina-forecast-batch`, 91 lời gọi từ 24/11 đến 02/12 | Khá |
| Tần suất tóm tắt | mỗi đêm một lần cho người đủ dữ liệu | `MODEL_TRIGGERS` trong `pipelines/forecast/yofina_forecast/behavior.py`; log có 5–6 lời gọi quanh 02:00 (+07) hầu hết các đêm | Khá |
| Embedding | 9 ₫ | Ước tính của BA (mọi giao dịch đều gọi), cận trên | Giả định |
| Hạ tầng | 100 ₫ | [06 mục 3d](../ba/06-mo-hinh-kinh-doanh.md#3d-giá-kết-hợp-phí-nền-có-sàn--phần-theo-kết-quả-0112) | Giả định |

Chạy lại hai tỷ lệ: `uv run python evals/classification/count_model_calls.py`.

## Kịch bản

| Kịch bản | Tóm tắt | Phân hũ | Embedding và hạ tầng | Tổng | So với 600 ₫ |
|---|---:|---:|---:|---:|---|
| Bản đang chạy (tóm tắt mỗi đêm) | 1.303 ₫ | 131 ₫ | 109 ₫ | khoảng 1.540 ₫ | Lỗ |
| **Cơ sở khi tích hợp (mỗi tuần)** | 188 ₫ | 131 ₫ | 109 ₫ | **khoảng 430 ₫** | Biên khoảng 28% |
| Mỗi tuần, 17% giao dịch gọi model | 188 ₫ | 327 ₫ | 109 ₫ | khoảng 620 ₫ | Lỗ nhẹ |
| Mỗi tuần, 71% giao dịch gọi model | 188 ₫ | 1.360 ₫ | 109 ₫ | khoảng 1.660 ₫ | Lỗ |

Phân hũ ở kịch bản cơ sở: 97 × 8,5% × 80% ≈ 6,6 lời gọi. Mức 71% (236/334) đo trên bộ kiểm cố ý nhiều ca khó, với 88% giao dịch không có hũ sẵn, nên dùng làm kịch bản xấu.

## Số cũ đã thay

- "4 bản tóm tắt, 105 ₫": sản phẩm gọi mỗi đêm.
- "Khoảng 360 token vào" mỗi lời gọi phân hũ: ước theo số ký tự, chưa tính schema của tool.
- "Ví `minh` 334 giao dịch trong 120 ngày": 334 là số dòng của bộ kiểm ba persona.

## Cần đo trong pilot

Tỷ lệ giao dịch không có loại rõ ràng, số token theo giao dịch thật, chi phí hạ tầng mỗi người.
