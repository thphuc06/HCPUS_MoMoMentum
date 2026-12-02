# 16. Đối chiếu quy tắc BA với trạng thái technical (30/11/2026)

> **Cập nhật 02/12:** các bảng dưới ghi nhận đối chiếu ngày 30/11. #52, #54 và #9 đã triển khai. #66 đã có phần giữ quỹ đệm và lập luận trong màn so sánh. #30, #47 và #7 vẫn theo dõi riêng. BA đã cập nhật quy tắc, NFR, lời dẫn và slide 3/4/9. Tech xác nhận slide 8, nguồn số đo RC và đồng bộ bộ nộp ở [#81](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/81). [Trạng thái technical](13-tien-do-technical.md) · [NFR hiện hành](04-non-functional-requirements.md)

> Mục đích: liệt kê mọi chỗ **tài liệu BA (02, 04, 05, 12, 13) và trạng thái technical đang nói khác nhau**, để hai bên xem và tạo issue thống nhất. Nguồn technical: [HANDOFF](../../HANDOFF.md) (cập nhật 28/11 tối, Runtime v38), [eval-report](../research/eval-report.md), mã trên `main` (`4c548c1`), các issue đã mở. Đối chiếu ngày 30/11, **hạn tính năng mới**.
>
> **Cách đọc cột "Ai sửa":** **BA** = sửa tài liệu cho khớp code (code đúng); **Tech** = sửa code cho khớp quy tắc; **Chủ dự án** = cần quyết trước, rồi một trong hai bên sửa.

> **30/11:** các mục phía technical (A, D, E và số cần cho C) đã gửi ở [#67](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/67) để technical rà lại và cập nhật HANDOFF. **Nhóm B (NFR) BA đang tự xem lại**, chưa gửi technical.

## Tóm tắt

> **Technical trả lời 30/11 tối ở [#67](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/67):** A1, A2, A3, A5 làm (chờ gộp v40 ngày 01/12); A4 chọn C, thử B, không làm A; A7 cả ba vào lộ trình; E1 giữ QR. Chưa trả lời: A6, D1, số SSM, `small_one_off`. Chi tiết ở [13 mục 4c](13-tien-do-technical.md#4c-phản-hồi-technical-tối-3011-ở-67).

| Nhóm | Số mục | Ý nghĩa |
|---|---|---|
| A. Quy tắc BA đã chốt nhưng code chưa có | 7 | Cần technical xác nhận làm hay cắt **hôm nay** |
| B. Chỉ tiêu NFR lệch quyết định của chủ dự án | 3 | BA sửa chỉ tiêu cho thật, hoặc chủ dự án đổi quyết định |
| C. Tài liệu BA cũ hơn code hoặc số đo | 7 | BA sửa tài liệu |
| D. Technical có, BA chưa ghi | 2 | BA ghi thêm quy tắc |
| E. Rủi ro cần chủ dự án quyết | 1 | Quyết rồi ghi vào cả hai phía |

---

## A. Quy tắc BA đã chốt, code chưa có (cần technical trả lời hôm nay)

| # | Quy tắc BA | Trạng thái technical | Mức | Ai sửa | Đề xuất |
|---|---|---|---|---|---|
| A1 | **BR-36, C-02** (chốt 27/11): mức "sát" (vàng) khi số dư ngày lương dưới 3 ngày chi tiêu thường, hoặc P10 hụt | BA đã báo ở [#30](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/30) ngày 27/11, nhưng HANDOFF 28/11 **vẫn ghi "#30 chờ BA chốt C-02"**: technical chưa thấy quyết định | Cao | Tech | Technical xác nhận đã đọc #30, đổi nhãn sang `ready-for-agent`, làm hoặc ghi cắt |
| A2 | **BR-24, C-04** (chốt 27/11): phí trả chậm bốn bậc | [#52](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/52) mở, chưa làm; HANDOFF xếp "tính năng trước 30/11" | Cao | Tech, chủ dự án | Làm hôm nay hoặc ghi "để sau hạn nộp"; nếu cắt, slide không nói (file 15) |
| A3 | **BR-75, G-01** (chốt 27/11): chi phí trả sau quy ra năm | [#54](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/54) mở, chưa làm | Cao | Tech, chủ dự án | Như A2 |
| A4 | **BR-65** (thứ tự đệm trước mục tiêu) | Cảnh 4 rút 362.000 ₫ từ Dự phòng trong khi vẫn chia cho Du lịch; [#66](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/66) chưa phản hồi | Cao | Tech, chủ dự án | Technical chọn B (sửa lộ trình) hoặc báo không kịp; BA đã làm phần C (file 14) |
| A5 | **BR-59, BR-42**: bộ nhớ lưu sở thích của người dùng; không khuyên tiêu quỹ dự phòng cho khoản không thiết yếu | [#47](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/47) mở: bộ nhớ lưu yêu cầu **đã bị luật chặn** ("rút sạch Dự phòng sang Giải trí") thành sở thích | Cao | Tech | Không lưu yêu cầu bị luật chặn thành sở thích; ưu tiên trước freeze vì ảnh hưởng an toàn |
| A6 | **BR-31**: chỉ hiện % xác suất hụt khi đã hiệu chỉnh đủ | [#9](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/9) còn mở; hũ thưa ở 47 ngày lịch sử phủ 0,64–0,69 | Vừa | Tech | Xác nhận #9 đã xử lý cho ví demo 120 ngày chưa; nếu chưa, ghi giới hạn |
| A7 | **BR-79, BR-80, FR14** (đề xuất 27–30/11) | [#53](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/53), [#65](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/65), [#55](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/55) chưa phản hồi | Vừa | Chủ dự án | Quá hạn tính năng hôm nay thì chuyển cả ba sang lộ trình; BA ghi lại ở 12 |

## B. Chỉ tiêu NFR lệch quyết định của chủ dự án

> **BA duyệt 02/12** theo đề xuất B1–B3, số đo v40 lấy từ #71; chỉ tiêu mới ở [04](04-non-functional-requirements.md) NFR-01, 03, 18. Tiêu đề #35 ("0,5 ACU") technical tự sửa khi làm #35.

| # | NFR của BA | Thực tế | Mức | Ai sửa | Đề xuất |
|---|---|---|---|---|---|
| B1 | **NFR-18**: Aurora không được tự tắt trong khung chấm, "0,5 ACU chạy liên tục" | **Chủ dự án chốt 29/11: giữ min 0** (không có ngân sách); lần mở app đầu chậm khoảng **18,6 giây**; QR tự đăng nhập làm ai quét cũng gặp chỗ chậm. Issue #35 vẫn ghi tiêu đề "Aurora 0,5 ACU tới 11/12" | Cao | BA, Tech | BA sửa NFR-18 theo quyết định (chấp nhận lần đầu chậm, có dòng báo chờ); technical sửa tiêu đề #35. Đề xuất cân nhắc: tự "đánh thức" Aurora vài phút trước khung giờ chấm đã biết, chi phí nhỏ hơn bật 0,5 ACU cả ngày (chủ dự án quyết) |
| B2 | **NFR-03**: what-if trọn câu p95 dưới 8 giây | Khoảng 24–30 giây; chủ dự án chốt không rút ngắn output Analyst (Q6) | Vừa | BA | Đổi chỉ tiêu thành hai mức: khối đầu tiên dưới 8 giây, trọn câu dưới 30 giây; báo thật trên slide |
| B3 | **NFR-01**: chữ hoặc khối đầu dưới 1,5 giây (phiên ấm) | Ấm đạt; lần đầu sau khi Aurora ngủ khoảng 18,6 giây | Thấp | BA | Ghi rõ chỉ tiêu cho phiên ấm, tách lần đầu trong ngày thành một dòng riêng gắn với B1 |

## C. Tài liệu BA cũ hơn code hoặc số đo (BA sửa)

| # | Chỗ trong tài liệu BA | Đang ghi | Thực tế (nguồn) | Mức |
|---|---|---|---|---|
| C1 | **BR-17**, ngưỡng phân hũ | Tự gán từ 0,9; "Xem lại" từ 0,6 | `classify_defaults.json`: **0,91** và **0,65** (hiệu chỉnh 23/11) | Thấp |
| C2 | **13** FR5, FR7; **05** AC-FR5, AC-FR7 | Golden 31/31; cảnh 3 "trụ 26 ngày" | Eval v36: golden phase 3 **31/37**, phase 4 **11/16**, cả bộ **104/119**; v37, v38 **chưa eval**. Cảnh 3 trụ **25 ngày**; cảnh 2 thiếu **1.166.692 ₫** (HANDOFF) | Cao (dễ lên slide sai) |
| C3 | **13** mục 3 (kịch bản demo) | Cảnh 1–4 đạt | Cảnh 1–4 đạt trên v36; **cảnh 2, 5, 6 chưa đi lại trên v37, v38** (#4) | Vừa |
| C4 | **12** mục 2.1, NFR-18 trong danh sách chủ dự án quyết | "Bật Aurora" còn treo | Đã chốt 29/11: không bật | Thấp |
| C5 | **02** BR-18 | "Hũ Khác không làm" | Đúng, nhưng code **vẫn còn** quy tắc `small_one_off_max_vnd = 50.000` đưa khoản nhỏ vào hũ `khac` (không tồn tại, nên không chạy) | Thấp |
| C7 | **02** C-09, **04** NFR-29 (công bố nơi xử lý dữ liệu) | "Cần quyết" | **Đã có trong app**: màn Hồ sơ, mục "Dữ liệu được xử lý ở đâu?" ghi chạy ở Singapore, model qua Bedrock có thể xử lý ngoài Singapore, bản demo dùng dữ liệu tổng hợp (`ConsentSection.tsx`) | Thấp |
| C6 | **02** BR-12, ngưỡng lệch lương | "Test dùng 10%, cần đối chiếu SSM" | Mặc định trong mã là 0, giá trị thật nằm trong SSM, BA chưa có số | Thấp |

## D. Technical có, BA chưa ghi

> **Đã ghi vào tài liệu BA 30/11:** D1 thành **BR-81** (02), FR5 (03), AC-FR5-07, 08 (05); D2 vào **BR-61** (02) và AC-DEMO-04 (05). Giữ hay bỏ QR vẫn chờ chủ dự án (E1).

| # | Hành vi trong code | Nguồn | Đề xuất cho BA |
|---|---|---|---|
| D1 | **Mô phỏng mua hàng chỉ dùng nguồn trả người dùng nêu hoặc chọn**; chưa có thì hỏi hũ trả. Kiểm tra trước khi chi vẫn tự suy hũ từ loại chi | Runtime v38 (HANDOFF 28/11) | Thêm quy tắc mới vào 02 (nhóm what-if), nối BR-40 (hỏi lại đúng một câu) |
| D2 | **QR cuối video tự đăng nhập** tài khoản `giamkhao2` (email và mật khẩu mã hóa trong QR) | HANDOFF 29/11, Amplify job 31, 32 | Ghi vào BR-61 (tài khoản demo) và danh sách rủi ro, xem E1 |

## E. Rủi ro cần chủ dự án quyết

> **E1 đã chốt 30/11: (a) giữ QR**; mỗi sáng tới 11/12 đặt lại dữ liệu và xóa bộ nhớ `giamkhao1`–`3`. Đã ghi BR-61, AC-DEMO-04.

| # | Rủi ro | Liên quan BA | Đề xuất |
|---|---|---|---|
| E1 | **Ai xem video cũng đăng nhập được `giamkhao2`**; người lạ có thể "Đặt lại dữ liệu" hoặc chat làm tốn lượt model trong khung chấm. Đổi mật khẩu theo #35 thì QR trong video cũ hỏng | BR-61, NFR-24 (không lộ bí mật), trần lượt gọi mỗi tài khoản | Chủ dự án chọn: (a) giữ QR, đổi mật khẩu trước khi render bản cuối và đặt lại dữ liệu `giamkhao2` mỗi sáng; hoặc (b) QR chỉ mở trang đăng nhập, mật khẩu ở tờ A4 gửi ban giám khảo |

---

## Đề xuất issue cần tạo (khi đã thống nhất)

| Ưu tiên | Tiêu đề đề xuất | Gộp mục | Nhãn |
|---|---|---|---|
| 1 | [Hôm nay 30/11] Xác nhận làm hay cắt các quy tắc BA đã chốt: C-02 (#30), phí trả chậm (#52), G1 (#54), BR-65 lộ trình (#66) | A1–A4 | `needs-triage` |
| 2 | [Trước freeze 1/12] Bộ nhớ không lưu yêu cầu bị luật chặn thành sở thích | A5 (đã có #47, chỉ cần nâng ưu tiên) | — |
| 3 | [Chủ dự án quyết] QR tự đăng nhập giamkhao2 trong video: giữ hay bỏ, mật khẩu và đặt lại dữ liệu | E1, D2 | `needs-triage` |
| 4 | [BA] Cập nhật NFR-18, NFR-03, NFR-01 theo quyết định 29/11 và số đo; sửa tiêu đề #35 | B1–B3 | `documentation` |
| 5 | [BA] Đồng bộ số đo và trạng thái vào 02, 05, 13 sau eval v38 và đi lại 6 cảnh | C1–C7, D1 | `documentation` |

Mục 4 và 5 là việc của BA, có thể làm ngay không cần technical; mục 1–3 cần technical hoặc chủ dự án trả lời.

## Không lệch (đã khớp, để hai bên khỏi kiểm lại)

- Tài khoản giám khảo không thuộc nhóm `ops`, chỉ `minh` thuộc `ops` (BR-61, chốt 25/11): khớp HANDOFF.
- Ngưỡng nghĩa vụ trên thu nhập 36% (C-03): khớp `rules/obligation_to_income.yaml`.
- Nhãn "Do AI tạo" (C-08) và câu ngày cạn tách hai ý (C-01): đã có trong app.
- Hạn nộp 03/12, đóng băng 1/12, RC 2/12 (BC-12): khớp HANDOFF.
- Công bố nơi xử lý dữ liệu (C-09): đã có trong app (mục C7 chỉ là tài liệu BA cũ).
- Hũ đến hạn đúng ngày lương tính là đến hạn trước lương (BR-22): Phúc đã ghi vào 02.
