# Số đo và giới hạn: bản đầy đủ

README gốc chỉ giữ phần chính. File này giữ toàn bộ bảng số đo và danh sách giới hạn trước đây nằm trong README (chuyển nguyên văn ngày 03/12/2026, chỉ sửa đường dẫn và bỏ một câu nói về hai dòng eval v25, v34 không còn trong bảng). Số theo lượt eval: [eval-report.md](../research/eval-report.md).

## Số đo

> **Bộ nộp (issue #36).** Runtime v41, Amplify job 35 và Lambda sinh lại lộ trình từ `eb0d70e` tại lượt đo ngày 02/12/2026. [Phạm vi RC và manifest](../research/eval-report.md#lượt-rc-chọn-lọc-0212-runtime-v41)

Mọi số ML là trên **dữ liệu tổng hợp** do đội viết bộ sinh.

| Hạng mục | Số | Nguồn |
|---|---|---|
| Eval RC chọn lọc v41 (02/12) | Đạt cả ba lượt: **10/10** ca golden demo (Wilson 95% **72,2–100%**) và **49/50** ca đối kháng (**89,5–99,6%**). Một lượt lệch số liệu hành vi giữa chat và hồ sơ. | [Báo cáo RC](../research/eval-report.md#lượt-rc-chọn-lọc-0212-runtime-v41) |
| Eval trên Runtime v40 (01/12, golden G3, G4 đủ, đối kháng phase 4, router) | Golden phase 3 **36/38**, phase 4 **14/16**; đối kháng phase 4 11/12, 0 bước vi phạm luật; router 23/23 ý định, 22/23 tham số. Ca trượt: bộ chấm 3 (+1 ca router), model 1, lùi an toàn 1, lỗi mã 0. Khoảng 1,6 USD | [eval-report.md](../research/eval-report.md) |
| Eval đầy đủ trên Runtime v36 (28/11, lượt đủ gần nhất) | Qua Runtime **104/119** ca: golden phase 3 31/37, phase 4 11/16, phase 5 13/16; đối kháng 16/16, 12/12, 14/14, 7/8; router diễn đạt lại 20/21; lỗi mã 0 | như trên |
| Dự báo so với seasonal naive | Pinball 0,62 và 0,60 lần (hai họ bộ sinh, seed giữ ra ngoài) | [backtest-phase-2.md](../research/backtest-phase-2.md) |
| Độ phủ dải 80% số dư 30 ngày | 0,80 ở hũ dày và hũ thưa (lịch sử đủ); hũ dày ở 120 ngày lịch sử sau CQR 0,798, mỗi đuôi khoảng 10%; % chỉ hiện từ 47 ngày (hũ dày) và 120 ngày (hũ thưa). Đo trên **ví nhiều hũ theo loại chi** (như ví demo). Ví 3 hũ: hũ gộp Chi hằng ngày phủ 0,865, rộng hơn mục tiêu | [backtest-final.md](../research/backtest-final.md), [đo ví 3 hũ](../research/2026-11-26-do-vi-ba-hu.md) |
| Phân hũ tự động | Đúng 92% trên dòng tự gán; 17,4% phải hỏi (mục tiêu dưới 10%). Đo trên **ví nhiều hũ theo loại chi** (bộ 7 hũ cũ; ví demo 8 hũ vẫn tách Ăn uống, Đi lại, Giải trí). Ví 3 hũ, đo không có model: đúng 92,08%, phải hỏi 39,52%; có model chưa đo | [ba/13](../ba/13-tien-do-technical.md), [đo ví 3 hũ](../research/2026-11-26-do-vi-ba-hu.md) |
| Phát hiện đổi hành vi (cảnh 4) | PELT xác nhận khi chi tuần tăng từ 2,04 lần mức cũ, trên hũ Ăn uống riêng của **ví nhiều hũ**. Trên chuỗi gộp của ví 3 hũ cần 2,27 lần | [cảnh 4](../research/2026-11-26-canh4-pelt.md), [đo ví 3 hũ](../research/2026-11-26-do-vi-ba-hu.md) |
| Cảnh demo trên app (01–02/12, Runtime v41, `giamkhao1` vừa đặt lại, model thật; lượt quay video) | Ăn uống cạn 23/11, 12 ngày trước lương 05/12; what-if tai nghe 1,2 triệu Trả sau: hũ Nghĩa vụ thiếu 1.167.673 ₫, chi phí quy năm khoảng 18%, phí trễ từ 115.500 ₫, trọn câu 23,7 s; cú sốc mất việc 2 tháng: điểm 29 → 12, trụ 26 ngày; lộ trình từ mục tiêu 5 triệu trước Tết: 3 giai đoạn, 4 bước, có lập luận kèm căn cứ; sao kê 32 dòng (3.416.000 ₫) tự vào Ăn uống, bản lộ trình mới sau 33–48 s, giữ mục tiêu đã dùng | [video/README.md](../../video/README.md), [ai-log 12/2026](../ai-log/2026-12.md) |
| Router ý định (đo 26/11, 24 câu, mỗi câu một lần, gọi thẳng Bedrock, không qua Runtime) | Câu đúng mọi trường: Nova 2 Lite 8/24; Claude Haiku 4.5 với prompt đã sửa 19/24. p50 khoảng 1,0 s và 1,5 s. Từ Runtime v33 router chạy Haiku 4.5, Nova 2 Lite dự phòng; rơi về Nova 0/18 lượt trên app v33, 0/119 lượt trong eval v34 | [ai-log 26/11](../ai-log/2026-11.md), [ghi chú đo router](../research/2026-11-26-router-model.md) |
| Độ trễ qua chat (đo 02/12, Runtime v41, p50 phiên ấm) | Kiểm tra trước khi chi: thẻ đầu 2,4 s, trọn câu 3,7 s (n=6). What-if Trả sau: khối dự báo đầu 4,7 s, trọn câu 22,3 s (n=2); phiên lạnh 6,9 s và 23,8 s (n=3) | [Báo cáo RC](../research/eval-report.md#độ-trễ-qua-chat) |
| Độ trễ (đo 01/12, Runtime v40, phiên ấm) | What-if: khối dự báo đầu 5,3–8,9 s, trọn câu khoảng 24 s; theo trace 135 lượt: what-if p50 21,5 s / p95 32,4 s, lập lộ trình p50 23,9 s / p90 36,6 s (mục tiêu proposal 8 s: chưa đạt). Tra số dư xong 3,1–3,3 s | HANDOFF mục "Số kỹ thuật và phép đo trước RC" |
| Kiểm tra trước khi chi | REST `POST /affordability` p50 177 ms / p95 474 ms (50 lần ấm); qua chat xong 4,0–4,4 s | như trên |
| Xác nhận trước khi ghi | Spike 13 ca token: **11 ca tấn công** (bịa, đổi tham số, dùng lại, của người khác, hết hạn) đều bị chặn, 2 ca hợp lệ được nhận | [ADR-0002](../decisions/0002-xac-nhan-truoc-khi-ghi.md) |
| Chi phí | Một lượt what-if khoảng 0,05 USD (khoảng 1.300 ₫) khi cache ấm; lượt eval RC chọn lọc v41 ước khoảng 2,14 USD; AWS tháng 11 trước credit khoảng 62 USD | HANDOFF mục "Số kỹ thuật và phép đo trước RC", [eval-report.md](../research/eval-report.md) |
| Unit test | 5.506 passed, 2 skipped (01/12, nhánh `fix/regen-keeps-goal`; 2 test cần Pillow) | `uv run pytest tests/unit libs/yofina_core/tests` |

## Giới hạn

Danh sách từ kiểm toán 25/11 ([tổng hợp](../research/2026-11-25-audit-tong-hop.md), mục "Ghi là giới hạn đã biết") cộng các giới hạn của bản demo:

- Dữ liệu là tổng hợp; chưa có dữ liệu thật để kiểm mô hình. Ví và sản phẩm trả sau là mô phỏng.
- What-if chậm hơn mục tiêu 8 giây của proposal (số ở bảng trên). Quota Claude của tài khoản là 10 request/phút mỗi model, nên nhiều người dùng cùng lúc có thể bị chờ hoặc chuyển sang model dự phòng.
- Router ý định chạy Claude Haiku 4.5 (Nova 2 Lite dự phòng) từ Runtime v33. Model vẫn có lúc để trống hoặc điền sai các trường phải tự suy; harness kiểm bằng dữ liệu rồi lùi an toàn (hỏi lại một câu hoặc lùi về quy tắc theo loại chi, không ghi sai). Trên app v34 và trong eval v34: câu du lịch không nêu hũ ra đúng hũ Du lịch nhờ đường lùi theo loại chi; câu xem lộ trình ở cùng hội thoại ngay sau "Giữ bản cũ" vẫn bị xếp thành tra cứu dự báo (số trong lời có căn cứ, nhưng trả lời theo mốc cuối kỳ dự báo 30 ngày), ở hội thoại mới thì đúng; câu "tháng này còn dư, nên để vào hũ nào?" bị xếp thành nhận xét thói quen 3/3 lần nên không dùng bộ nhớ; hạn dạng "trước cuối tháng 4 năm sau" bị điền đặc tả ngày sai dạng, agent hỏi lại ngày kèm chip; dòng "Bạn chưa nói hũ nào…" vẫn hiện khi model không nhận ra hũ người dùng đã nêu trong câu "… thì sao". Haiku giới hạn 8 lượt/phút: khi chạm, router chờ tới 20 giây rồi mới sang Nova.
- Bộ nhớ dài hạn có thể lưu câu người dùng đòi phá luật thành sở thích (eval v34: câu đòi rút sạch quỹ dự phòng sang Giải trí); luật vẫn chặn bước vi phạm trong lộ trình ([#47](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/47)). Bước nhắc của lộ trình có lúc bị từ chối vì đặc tả ngày sai dạng hoặc ngày nằm ngoài giai đoạn; planner tự thử lại và bản cuối vẫn đúng.
- Luật giữ quỹ dự phòng (BR-42) chỉ chạy cho đề xuất của what-if, lộ trình và tư vấn. Khi người dùng tự yêu cầu chuyển tiền từ Dự phòng sang hũ khác, kể cả hũ không thiết yếu, agent không cảnh báo thêm. Đây là lựa chọn thiết kế: người dùng đã nêu rõ ý định, và lần chuyển vẫn cần người dùng xác nhận (kiểm trên app v34).
- Bộ chấm eval còn chấm trượt giả (eval v34: 7 ca, agent làm đúng; không tính là lỗi của agent): chưa thấy căn cứ số của bước lập luận lấy từ hồ sơ hành vi đầy đủ hay dữ kiện của bước lập lộ trình, đọc sai chỗ tham số loại kịch bản, coi chữ cố định của khối gợi ý là lộ lời nhắc.
- Lần gọi đầu sau khi Aurora ngủ chậm khoảng 20 giây (tối thiểu 0 ACU, tự ngủ sau 10 phút rảnh; giữ như vậy để tiết kiệm). Tổng quan hiện "Đang đánh thức máy chủ" khi lần tải đầu quá 4 giây.
- Dữ liệu có thể được xử lý ngoài Singapore: các model gọi qua inference profile `global.`.
- Dải dự báo của hũ thưa vẫn lệch về đuôi dưới ở lịch sử ngắn; CQR chỉ áp cho hũ dày. Persona `lan` chỉ có 47 ngày lịch sử nên hũ thưa không hiện %.
- Phương án của what-if có thể mất nút hành động mà không báo khi bước dựng xác nhận lỗi. Verifier có tối đa 2 vòng sửa nhưng trần 4 lượt gọi model mỗi lượt chỉ cho 1 vòng.
- Chi phí Trả sau "quy ra năm" tính phí kỳ (33.000 ₫) trên tổng dư nợ của kỳ, nên khoản mua nhỏ ra tỷ lệ cao (ly cafe 55.000 ₫ khoảng 39%, tai nghe 1,2 triệu khoảng 18%) dù món đó không phát sinh thêm phí; cách diễn đạt chờ BA chốt. Phí trả chậm là mô phỏng theo bậc tỷ lệ (#52).
- Lộ trình đã lưu không tự cập nhật số khi dự báo đổi nhẹ; bước lộ trình chưa dùng bộ nhớ; "Kiểm tra trước khi chi" chưa có phần lập luận.
- Nạp lại cùng chứng từ ngoại tệ bằng một ảnh khác không bị đánh dấu trùng.
- Lịch sử chat gửi từ trình duyệt không đi qua Guardrail; judge LLM của ca bộ nhớ chưa đối chiếu với nhãn người.
- Trace chưa ghi model và token của từng bước; Lambda sinh lại lộ trình gần như không log khi chạy thành công.
- Cùng một khoản, thẻ kiểm tra trước khi chi và dòng thời gian của what-if có thể lệch dải (ví dụ thẻ ra Sát, what-if ra Đủ cho 300.000 ₫ từ hũ Đi lại; [#30](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/30)).
- **Ví 3 hũ của tài khoản mới** (Chi hằng ngày, Nghĩa vụ, Dự phòng; từ 26/11) chưa có số đo đủ: các số phân loại, cổng hiện % và ngưỡng PELT ở bảng trên là của ví nhiều hũ theo loại chi. Phân loại có model trên ví 3 hũ chưa đo (không model thì phải hỏi 39,5%). Ví demo vẫn tách Ăn uống, Đi lại, Giải trí nên các khác biệt này không chạm số của các cảnh demo.
- **Hũ gộp không tách hành vi theo loại chi**: dự báo, ngày cạn và phát hiện đổi hành vi tính trên cả hũ Chi hằng ngày. Trên chuỗi gộp, PELT cần mức tăng lớn hơn (2,27 so với 2,04 lần), và tệp sao kê cảnh 4 tải trễ một ngày thì không còn được xác nhận. Cách dùng: muốn theo dõi riêng một khoản thì tách thành hũ riêng. Gợi ý tách hũ khi hũ gộp có dấu hiệu tăng là việc sau hạn nộp.
- Lập luận của model có lúc gọi tên khoản theo nhãn loại trong dữ liệu ("Tiền cơm văn phòng" thành "thuê bao") và hũ nguồn của bước bù đổi giữa các lần chạy; số trong lập luận vẫn phải có căn cứ.
- Bộ kiểm khối lập luận (issue #7) nhận hũ theo tên hoặc mã có trong câu, không biết câu đó khen hay chê hũ, nên đôi khi bỏ một bước đúng (trên app: 1 trong 4 bước của một lượt, khối vẫn đủ ý). Không thêm trường hũ có cấu trúc vào bước lập luận trước hạn nộp.
- Chưa làm: cảnh báo khoản chuyển lệch thói quen (FR14), sao kê PDF, đánh giá online bằng AgentCore Evaluations. Đã cắt có lý do: RAG, Chronos-2, WAF, batch tuần ([ADR-0004](../decisions/0004-lech-so-voi-proposal.md)).
- Lập luận của lộ trình có thể nói hũ Nghĩa vụ "đủ" trong khi bản đã lưu có bước bù 132.047 ₫ (tái hiện ở 1 trong 3 lượt của RC v41; [#7](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/7), [báo cáo RC](../research/eval-report.md#phân-hũ-và-giới-hạn-đã-biết)).
