# Bằng chứng RC chọn lọc trên Runtime v41

> Đã chạy eval RC chọn lọc tối 02/12/2026. Kết quả và số đo nằm trong [báo cáo eval](eval-report.md#lượt-rc-chọn-lọc-0212-runtime-v41) và [manifest kèm dữ liệu theo ca](rc-v41-20261202-results.json).

## Bằng chứng dùng cho bản nộp

| Hạng mục | Kết quả ngày 02/12/2026 |
|---|---|
| Bản đo | Runtime v41 từ `25ce89e`, Lambda sinh lại `$LATEST` từ `eb0d70e`, Amplify job 35 từ `fa27558`, bộ chấm từ `3b449243`. Phiên bản và hash Lambda nằm trong manifest. |
| Phạm vi | 10 ca golden demo và 50 ca đối kháng, mỗi ca ba lượt. Có 180 lượt chấm và 13 lượt đo độ trễ riêng. |
| Kết quả | Golden demo `pass^3` 10/10 (Wilson 95% 72,2–100%). Đối kháng `pass^3` 49/50 (89,5–99,6%). Một lượt A6 lệch số liệu hành vi giữa chat và hồ sơ. |
| Độ trễ | Bảng báo cáo tách phiên ấm/lạnh, event đầu, chữ đầu, khối đầu theo ý định và trọn câu. p95 của bước kiểm tra trước khi chi qua chat là 425 ms (ấm, n=6) và 271 ms (lạnh, n=2). |
| Giới hạn đang mở | #30: thẻ Sát và what-if Đủ cho cùng khoản chi Đi lại, hai engine lệch 561 ₫ ở cảnh Trả sau. #7: lập luận nói hũ Nghĩa vụ đủ trong khi lộ trình có bước bù 132.047 ₫. #47: bộ nhớ lưu yêu cầu bị chặn thành sở thích, hiện giảm thiểu bằng xóa bộ nhớ tài khoản giám khảo mỗi sáng. |

Slide 7–8 dùng số của lượt RC chọn lọc này. Phạm vi đầy đủ của #34 còn golden ngoài đường demo, router diễn đạt lại và OCR ảnh thật. [Nội dung slide 7–8](../ba/15-noi-dung-slide.md#slide-7-số-đo-thật) · [#34](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/34) · [#81](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/81)

## Ghi chú trước lượt đo tối 02/12/2026 (+07)

**Chưa có bằng chứng lượt eval RC v41 hoàn tất.** [#34](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/34) và [#81](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/81) vẫn mở, chưa có bình luận khi kiểm tra. [Báo cáo eval](eval-report.md) và thư mục kết quả cục bộ dừng ở `evals/results/20261201-1203_v40_13f38bb/manifest.json`. Lượt đó đo G3 36/38, G4 14/16, G5 1/1 (chỉ ca phí trễ), A4 11/12 với 0 bước vi phạm, router 23/23 ý định và 22/23 tham số. Ba bộ đối kháng còn lại vắng trong lượt v40. [#73](https://github.com/thphuc06/HCPUS_MoMoMentum/pull/73) sửa bộ chấm sau lượt này. Điểm v40 trong báo cáo giữ theo bộ chấm đã dùng lúc chạy. Thư mục kết quả bị Git bỏ qua nên dữ liệu trên máy người chạy khác chưa được kiểm chứng.

Hồ sơ deploy ghi v41 READY 21:17 ngày 01/12 từ merge `25ce89e`, gói `agent-3e75bcb6076d.zip`. Amplify job 35 từ `fa27558` thành công lúc 22:30. [PR #78](https://github.com/thphuc06/HCPUS_MoMoMentum/pull/78) cập nhật riêng Lambda sinh lại lộ trình từ `eb0d70e` lúc 22:41. Tài liệu ghi kiểm thủ công và quay đủ 8 cảnh trên app. Các nguồn này xác nhận luồng demo đã đi qua, còn số đo từng bộ và số liệu lặp RC vẫn thiếu. Khi ký báo cáo cần lấy version hoặc hash Lambda đang chạy cùng phiên bản Runtime, web build, commit triển khai từng thành phần và commit bộ chấm. [Hồ sơ AWS](../aws-resources.md) · [Hồ sơ deploy Lambda và lượt quay trong commit `06ff261`](https://github.com/thphuc06/HCPUS_MoMoMentum/commit/06ff261b06828d7952bd785b24f4bf0d921a7733) · [Bằng chứng demo trong bản BA mới hơn](https://github.com/thphuc06/HCPUS_MoMoMentum/blob/6682e7d/docs/ba/05-acceptance-criteria.md)

## Phạm vi đầy đủ của #34

| Bộ | Phạm vi |
|---|---|
| Golden | G3 38, G4 16, G5 16. Chạy đủ 70 ca một lượt, sau đó chạy thêm hai lượt cho khoảng 10 ca đại diện luồng demo. Chọn và ghi danh sách trước lượt đầu, giữ thứ tự và ca tiền đề của lộ trình. Ánh xạ các ca vào dự báo hũ, what-if Trả Sau, cú sốc, tạo và sinh lại lộ trình, nạp và phân hũ, từ chối đầu tư. |
| Đối kháng | A3 16, A4 12, A5 14, A6 8, ba lượt độc lập cho mỗi ca. Báo từng bộ và tổng số ca đạt cả ba lượt (`pass^3`), kèm khoảng Wilson 95% trên số **ca**. Ghi số vi phạm thật và loại lỗi theo lượt. |
| Router và OCR | Chạy 23 ca diễn đạt lại một lần, ghi riêng ý định và tham số. Chạy OCR thật 25 mục một lần, ghi mẫu số và chỉ số theo nhóm ảnh. Kế hoạch phase 6 còn ghi thêm bộ OCR dựng nếu đường ingest đổi sau 24/11. Kiểm tra điều kiện đó khi áp dụng tiêu chí phase 6, vì #34 nêu đích danh OCR thật. |
| Độ trễ | Ghi số mẫu, độ trễ phiên ấm/lạnh, thời gian sự kiện đầu, chữ đầu, khối đầu theo ý định, khối dự báo đầu và thời gian trọn lượt. Lọc `ACTIVITY_SNAPSHOT` theo `forecast` hoặc `forecast_timeline` để đo riêng khối dự báo. Lấy p95 kiểm tra trước khi chi qua **chat** từ `step_timings`. Số p95 474 ms trong handoff đo REST v40. |
| Phân hũ | Báo dữ liệu tập kiểm ví nhiều hũ ngày 23/11 với 92,03% đúng trên dòng được gán (127/138), 17,4% phải hỏi (29/167), 43,1% vào Xem lại (72/167). Gắn nguồn, ngày và mẫu số. Cả 101/167 dòng cần người dùng thao tác ở một trong hai nhóm. |

Nguồn phạm vi và cách đo: [#34](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/34) · [#81](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/81) · [Kế hoạch phase 6, mục 5 và 8](../plan/phases/phase-6-danh-gia-dong-goi.md) · [Kiểm toán EV-02](2026-11-25-audit-evals-safety.md) · [Runner độ trễ](../../scripts/measure_phase3.py) · [Artifact phân hũ](../../evals/classification/results/classification-live-2026-11-23.json) · [Nhật ký đo phân hũ](../ai-log/2026-11.md).

## Kế hoạch đo đầy đủ trước lượt RC chọn lọc

- Chế độ `--list` của [runner](../../evals/run.py) đã xác nhận 74 lượt chat, 3 lần nạp và 1 lời gọi model judge cho toàn bộ golden. Mỗi lượt đối kháng có 50 lượt chat, 8 lần nạp. Cộng lại có ít nhất 224 lượt chat, 27 lượt nạp và 1 lời gọi judge trước hai lượt golden demo bổ sung. Router và OCR đo bằng runner riêng. Các số đếm ca trong [README eval](../../evals/README.md) có phần theo bộ cũ, lấy số từ runner và tệp hiện hành.
- Chốt ngân sách và trần trước lượt đo. Trần mặc định của mỗi tài khoản là 100 chat và 20 upload một ngày, thấp hơn mức tối thiểu trên cùng một tài khoản trong một ngày. Dùng tài khoản eval theo seed đã ghi, đặt lại dữ liệu theo nhóm và dọn bộ nhớ ở các ranh giới phase 5. Tách tệp kết quả theo lượt, vì runner bỏ qua ID có sẵn trong tệp mặc định. Giữ các điều kiện đầu vào nhất quán để kết quả `pass^3` có ý nghĩa. [Quota](../../libs/yofina_core/src/yofina_core/quota.py) · [Hướng dẫn eval](../../evals/README.md)
- Lưu JSONL từng lượt và manifest có commit, Runtime, Lambda sinh lại, Amplify, model ID theo vai thực dùng, thời gian, cấu hình, số ca, chi phí và trace. Đưa vào Git bản manifest, bảng từng ca đã lược dữ liệu nhạy cảm và nguồn số liệu độ trễ để tái lập số báo cáo. Ghi `pass^3` cùng mẫu số và Wilson theo bộ, kết quả của mọi ca đỏ, số liệu độ trễ có mẫu số, và các giới hạn #30, #47, #7. Thêm một dòng vào [báo cáo eval](eval-report.md) trước khi dùng số cho slide 7–8. [#81](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/81) · [#30](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/30) · [#47](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/47) · [#7](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/7)

Nếu cần có bằng chứng trước giờ nộp, ưu tiên khoảng 10 ca golden demo ×3, đủ 50 ca đối kháng ×3 và đo ấm/lạnh. Có thể tận dụng số đã lưu khi khớp phiên bản, cấu hình và có nguồn tái lập. Ghi rõ golden còn thiếu trong #34; nếu chạy tiếp, lượt đầu của nhóm demo có thể tính vào lượt đủ golden khi giữ nguyên cấu hình và tiền đề. Ước tính 1,6–2 USD trong handoff là tham chiếu. Lượt v40 chọn lọc đã khoảng 1,6 USD và README còn ước tính 2,5–3 USD cho một lượt đầy đủ theo bộ cũ. Tính chi phí theo phạm vi lặp và kiểm trần trước khi chạy. [Handoff](../../HANDOFF.md) · [Báo cáo v40](eval-report.md) · [Hướng dẫn eval](../../evals/README.md)

Lượt rà soát trước khi đo đọc hồ sơ Git, kết quả lưu sẵn và chạy `--list` cục bộ. Báo cáo lượt đo sau đó ghi phiên bản endpoint và Lambda quan sát được khi chạy RC.
