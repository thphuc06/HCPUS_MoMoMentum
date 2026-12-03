# 17. Yofina trong MoMo

> **Bản nháp 01/12 cho [#33](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/33)**, chờ chủ dự án duyệt. Trang này mô tả giai đoạn **M4** của lộ trình M2 → M7 → M4 ([06 mục 3c](06-mo-hinh-kinh-doanh.md#3c-bảy-mô-hình-kinh-doanh-để-chọn-2511)): Yofina chạy bên trong MoMo, trên dữ liệu và model của MoMo. Giá và cách không lỗ ở [06 mục 3d](06-mo-hinh-kinh-doanh.md#3d-giá-kết-hợp-phí-nền-có-sàn--phần-theo-kết-quả-0112).
>
> **02/12:** technical xác nhận mục 4 ở [#71](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/71) (đổi model bằng cấu hình SSM `/yofina/llm/roles` không cần deploy; agent gọi qua Strands `BedrockModel`, model ngoài Bedrock cần thêm provider hoặc adapter; REST kiểm tra trước khi chi p95 474 ms). Chi phí gói Cơ bản tính lại ở [06 mục 3d](06-mo-hinh-kinh-doanh.md#3d-giá-kết-hợp-phí-nền-có-sàn--phần-theo-kết-quả-0112).
>
> Nhãn: **[đang chạy]** có trong bản demo hiện tại; **[khi tích hợp]** cần MoMo cấp hoặc làm thêm; **[giả định]** chưa đo.

## 1. Một câu

**Yofina không thay ví mà là lớp kế hoạch nằm trên ví:** dùng giao dịch, lương và trả sau mà MoMo đã có để báo trước hũ nào cạn ngày nào, kiểm tra trước khi chi, và đề xuất cách sửa; mọi thay đổi số dư vẫn do người dùng bấm xác nhận.

## 2. Người dùng gặp Yofina ở đâu trong app MoMo

| # | Điểm vào | Người dùng thấy gì | Tính năng Yofina | Trạng thái |
|---|---|---|---|---|
| E1 | **Trang chủ ví**, thẻ "Hũ nhìn trước" | Hũ nào sắp cạn, ngày cạn, số ngày trống tới lương | FR3 dự báo, FR13 thẻ chủ động | [đang chạy] trong app web; [khi tích hợp] đặt thẻ vào trang chủ MoMo |
| E2 | **Lúc lương về** (thông báo đẩy) | "Lương đã về. Chia vào hũ theo kế hoạch?" một chạm xác nhận | FR1, BR-10, BR-11 | [đang chạy] với ví mô phỏng; [khi tích hợp] lắng nghe sự kiện tiền vào của MoMo |
| E3 | **Màn thanh toán**, trước khi chọn nguồn tiền (ví, Ví Trả Sau) | Thẻ xanh, vàng, đỏ: mua xong hũ nào hụt trước lương, trả sau thì tổng phải trả bao nhiêu, chi phí quy năm, phí trễ hạn | FR6 kiểm tra trước khi chi (`POST /affordability`, p95 474 ms, không gọi LLM) | [đang chạy] trong app; [khi tích hợp] gọi REST từ màn thanh toán MoMo |
| E4 | **Nhắc hạn Ví Trả Sau** | Không chỉ "đến hạn ngày X" mà "hũ Nghĩa vụ sẽ thiếu Y ₫, chuyển từ đâu" | FR4 nghĩa vụ, FR8 lộ trình | [đang chạy] với trả sau mô phỏng (BC-02) |
| E5 | **Trợ lý tài chính** (mục Tài chính hoặc chatbot sẵn có của MoMo) | Hỏi "nếu thì", điểm chống chịu, lộ trình, bảng "Vì sao" | FR5, FR7, FR8, FR11 | [đang chạy]; [khi tích hợp] gắn vào khung chat MoMo qua giao thức AG-UI hoặc REST |

E1 đến E4 được thiết kế để dùng số liệu tính sẵn hoặc gọi engine. Gói Cơ bản vẫn có chi phí AI cho xử lý nền như phân hũ và tóm tắt hành vi. Mức khoảng 330 ₫/người/tháng là kịch bản khi tích hợp, với tóm tắt mỗi tuần; bản đang chạy tóm tắt mỗi đêm nên tốn khoảng 1.440 ₫. Chat tại E5 dùng LLM và có hạn mức lượt. [Cách tính chi phí](06-mo-hinh-kinh-doanh.md#3d-giá-kết-hợp-phí-nền-có-sàn--phần-theo-kết-quả-0112)

## 3. MoMo cần cấp dữ liệu gì

Thu thập tối thiểu (BC-06): chỉ những gì cần cho dự báo và kiểm tra trước khi chi, có màn đồng ý riêng cho từng nguồn.

| Dữ liệu | Dùng cho | Bản demo đang dùng | Khi tích hợp |
|---|---|---|---|
| Giao dịch ví (số tiền, thời gian, đối tác, danh mục MoMo) | Phân hũ, dự báo, hồ sơ hành vi | Ví mô phỏng, dữ liệu tổng hợp theo persona (BC-01) | Luồng sự kiện giao dịch của MoMo (đẩy theo sự kiện, không quét toàn bộ) |
| Tiền vào, lương | Kỳ lương, chia lương | Người dùng khai lương và ngày nhận (BR-01) | Sự kiện tiền vào; vẫn hỏi xác nhận "đây có phải lương" (BR-13) |
| Ví Trả Sau: dư nợ, kỳ, hạn, biểu phí | Nghĩa vụ, kiểm tra trước khi chi, phí trả chậm | Trả sau mô phỏng, biểu phí công khai trong `fee_schedules` (BC-02) | Dư nợ và biểu phí thật từ đối tác cho vay |
| Danh tính người dùng | Phân quyền mọi tool | Cognito, `user_id` lấy từ JWT | SSO của MoMo; giữ nguyên nguyên tắc `user_id` do hạ tầng ghi đè, không lấy từ LLM |
| Chuyển tiền giữa hũ | Chia lương, sửa lộ trình | Sổ cái nội bộ, token xác nhận dùng một lần | API ví của MoMo; **token xác nhận giữ nguyên** (BC-04) |

**Không cần:** danh bạ, vị trí, lịch sử mua sắm chi tiết theo mặt hàng, điểm tín dụng. Yofina không xuất "điểm" người dùng cho bên cho vay (BC-07: điểm chống chịu không phải điểm tín dụng).

## 4. Thay bằng model và hạ tầng của MoMo

| Thành phần | Hiện tại | Khi chạy trong MoMo | Đổi hay giữ |
|---|---|---|---|
| **LLM** (router, planner, Analyst, đọc ảnh) | Bedrock: Haiku 4.5, Sonnet 4.6, Nova 2 Lite; chọn **theo vai trong cấu hình** (`llm_defaults.json`, ghi đè bằng SSM), không có model id trong logic | Model của MoMo hoặc model rẻ hơn | **Đổi được**, điều kiện: đạt bộ golden (G3, G4) và bộ đối kháng như bản hiện tại. Lưu ý: code đang gọi qua Bedrock Converse, model ngoài Bedrock cần thêm một lớp adapter [khi tích hợp] |
| **Phân loại giao dịch** | Luật + Nova, không chắc thì hỏi | Dùng danh mục MoMo làm tín hiệu đầu vào | Đổi một phần; giữ bước hỏi gộp và sửa một chạm thành luật |
| **Dự báo ngày cạn** (hurdle + Monte Carlo) | Lambda, tính sẵn mỗi đêm | Chạy trên hạ tầng MoMo | **Giữ**: tất định, không phụ thuộc LLM, có backtest (K5) |
| **Luật phù hợp, token xác nhận, Cedar** | 7 luật suitability, token dùng một lần | Như cũ | **Giữ, không tắt được** (ghi vào hợp đồng, [06 mục 6](06-mo-hinh-kinh-doanh.md#6-rủi-ro-của-mô-hình)) |
| **Bộ nhớ dài hạn** | AgentCore Memory | Kho dữ liệu của MoMo | Đổi; giữ quyền xem và xóa của người dùng (BC-06) |
| **Hạ tầng** | AWS `ap-southeast-1`, CDK | Hạ tầng MoMo | Yofina bàn giao mã, hợp đồng dữ liệu (`contracts/`: JSON Schema, OpenAPI, fixtures), bộ eval, `infra-cdk/` (dựng lại hạ tầng), bộ sinh persona và dữ liệu tổng hợp (`data/personas/`), ADR (`docs/decisions/`) |

**Phần LLM bị giữ khỏi phép tính là có chủ đích:** mọi con số (ngày cạn, số thiếu, phí) do engine tính; LLM chỉ hiểu câu hỏi, lập kế hoạch gọi tool và diễn giải. Vì vậy đổi model không làm sai số, chỉ ảnh hưởng cách nói, và bộ golden đo được điều đó.

## 5. Ai chịu chi phí ở từng giai đoạn

| Giai đoạn | Chạy ở đâu | Chi phí AI và hạ tầng | Yofina thu |
|---|---|---|---|
| Pilot (M2 + sàn) | Hạ tầng Yofina | Yofina chịu chi phí. Kịch bản tích hợp ước khoảng **430 ₫/người/tháng** với tóm tắt hằng tuần và danh mục giao dịch từ ví. Bản demo tóm tắt mỗi đêm ước khoảng **1.540 ₫**. | Phí nền đề xuất **600 ₫/người hoạt động/tháng** và phần theo kết quả. Biên Cơ bản ước khoảng 28% khi tích hợp. [06 mục 3d](06-mo-hinh-kinh-doanh.md#3d-giá-kết-hợp-phí-nền-có-sàn--phần-theo-kết-quả-0112) |
| Năm đầu (M7) | Hạ tầng Yofina | Yofina chịu chi phí. Kết quả pilot xác định giá vốn và hạn mức từng gói. | Doanh thu dự kiến từ ví, bên cho vay và phần bán buôn bổ sung của gói nâng cao. |
| MoMo sở hữu (M4) | Hạ tầng MoMo | **MoMo chịu**, dùng model của MoMo | Bản quyền năm + bảo trì |

## 6. Các bước tích hợp đề xuất

1. **Sandbox 2–4 tuần:** MoMo cấp dữ liệu giao dịch đã ẩn danh của một nhóm nhỏ; chạy lại backtest K5 trên dữ liệu thật; thử model của MoMo trên bộ golden.
2. **Pilot 8 tuần có nhóm đối chứng** theo [kế hoạch đo chi tiết](06-mo-hinh-kinh-doanh.md#44-cách-đo-thật-pilot-có-nhóm-đối-chứng). Dùng E1 đến E4 cho nhóm thử. Đo K4 (trễ hạn), K3 (giữ chân), giá vốn theo người dùng và doanh thu Yofina thực nhận. [#83](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/83)
3. **Mở rộng (M7):** thêm E5 (trợ lý) có hạn mức; nối biểu phí của các bên cho vay.
4. **Bàn giao (M4):** chuyển mã và bộ eval; MoMo chạy trên hạ tầng của mình.

## 7. Câu cho slide

*"Yofina được thiết kế để tích hợp vào MoMo. AI dự báo xác suất cạn từng hũ, phát hiện đổi thói quen và lập lộ trình được engine kiểm tra. Các điểm chạm trong ví có thể dùng kết quả tính sẵn. LLM hỗ trợ trợ lý và các bước nền như phân hũ, tóm tắt. Giá vốn AI của gói Cơ bản ước tính khoảng 330 ₫/người/tháng trong kịch bản tích hợp. AI đề xuất, con người quyết định."*

## 8. Giới hạn cần nói thật

- Chưa thử model của MoMo; mới có bằng chứng đổi model trong Bedrock (router Haiku 4.5 ↔ Nova 2 Lite, planner Sonnet ↔ Kimi K3).
- Dữ liệu demo là tổng hợp; số K5 cần chạy lại trên dữ liệu thật ở bước sandbox.
- Chi phí hạ tầng mỗi người dùng ở quy mô lớn là **[giả định]** ([06 mục 3d](06-mo-hinh-kinh-doanh.md#3d-giá-kết-hợp-phí-nền-có-sàn--phần-theo-kết-quả-0112)).
- Bản demo chạy trên web app (BC-08), chưa phải mini app trong MoMo.
