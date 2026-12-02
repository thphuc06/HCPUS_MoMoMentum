# 14. Kế hoạch hũ bền vững: lời dẫn demo và nội dung slide

> Viết 30/11/2026 cho phần C của [#66](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/66). Nhóm chốt giữ **cơ cấu hũ theo nhu cầu bền vững** làm điểm khác biệt so với ứng dụng thông thường ([12 mục 2.0](12-tong-hop-va-viec-can-chot.md)). File này cho người quay video, người thuyết trình và người làm slide dùng chung một cách kể.
> Mọi số dưới đây lấy từ dữ liệu demo hoặc tài liệu có nguồn trong repo; số trên màn hình lúc quay có thể khác, nên **đọc lại màn hình trước khi nói số** (như [demo-script](../plan/demo-script.md) cảnh 4 đã dặn).

## 1. Ý chính cần người nghe nhớ

**"Ứng dụng thông thường chia tiền theo danh mục chi. Yofina chia tiền theo nhu cầu bền vững: tiền để tiêu, tiền phải trả, tiền không được đụng và tiền để dành có hạn, rồi giữ đúng thứ tự ưu tiên giữa chúng."**

## 2. Câu chuyện của Minh (dùng cho cảnh 1 và cảnh 4)

Số lấy từ `data/personas/specs/minh.json` và [demo-script](../plan/demo-script.md):

| Điều | Số | Ý nghĩa |
|---|---|---|
| Thu nhập | 9 triệu ₫/tháng, lương ngày 5 | Người mới đi làm, đúng nhóm 18–30 (BC-13) |
| Ba tháng gần nhất | **Tháng nào cũng phải bù tiền ăn cuối tháng, tổng 3,5 triệu ₫**: 1,8 triệu lấy từ hũ Du lịch, 0,9 triệu từ Dự phòng, 0,8 triệu từ Nghĩa vụ | Minh đang chia tiền **chưa bền vững**: lấy tiền để dành và tiền phải trả để bù tiền tiêu |
| Quỹ Dự phòng | 2,7 triệu ₫ (10% lương) | **Chưa bằng một tháng tiền ăn thường ngày** (khoảng 3,8 triệu) |
| Kế hoạch bền vững cho người mới đi làm | Dự phòng 15%, có Quỹ dồn 5%, Mục tiêu 5% ([02 mục B2a](02-business-rules.md)) | Đích Yofina hướng Minh tới |

Câu kể: *"Minh không thiếu ý thức tiết kiệm: Minh có hũ Du lịch, có hũ Dự phòng. Nhưng ba tháng liền, cuối tháng Minh đều phải rút chính các hũ đó để bù tiền ăn. Đó là chia tiền không bền vững, và các ứng dụng ngân sách hiện nay chỉ báo cho Minh biết sau khi chuyện đã xảy ra."*

## 3. Lời dẫn cảnh 4 (lộ trình sinh lại)

**Chốt 02/12: dùng bản chốt dưới đây.** #66 B lên Runtime v40 và phần lập luận (C1) lên v41, đóng 01/12. Đo trên v41: bản đề xuất có sau khoảng 49 giây kể từ lúc nạp sao kê, "3 giai đoạn, 5 bước, kịp hạn", bước làm ngay bù **362.000 ₫** sang Ăn uống **không dùng Dự phòng**, kèm lập luận. **Hũ nguồn đổi giữa các lần chạy** (v40: Giải trí, v41: Đi lại), nên lời dẫn **không nêu tên hũ nguồn**; số đọc lại trên lượt quay video.

### Bản chốt (02/12)

> "Hai tuần qua Minh ăn ngoài nhiều hơn hẳn, chi Ăn uống gần gấp đôi mức thường. Yofina thấy mức chi mới đã giữ hai tuần và lập lộ trình mới theo **thứ tự bền vững**: nghĩa vụ trước, rồi quỹ đệm, rồi mới tới mục tiêu. Khoản bù [362.000 ₫, đọc trên màn] cho tiền ăn lấy từ **một hũ chi tiêu không thiết yếu**, **không đụng tới quỹ Dự phòng**. Yofina cho Minh xem cách mình cân nhắc, và Minh tự quyết dùng bản mới hay giữ bản cũ."

Hai bản dưới đây là bản soạn trước khi có kết quả #66, **không dùng nữa**:

### Bản 1: nếu technical làm xong lựa chọn B (lộ trình tuân BR-65)

> "Hai tuần qua Minh ăn ngoài nhiều hơn hẳn, chi Ăn uống gần gấp đôi mức thường. Yofina thấy mức chi mới đã giữ hai tuần và lập lộ trình mới theo **thứ tự bền vững**: nghĩa vụ trước, rồi quỹ đệm, rồi mới tới mục tiêu. Vì quỹ Dự phòng của Minh còn chưa đủ một tháng tiền ăn, Yofina **bớt phần để dành Du lịch trước** để bù tiền ăn, không đụng tới quỹ đệm; mục tiêu Du lịch lùi [số tuần trên màn]. Minh xem lý do ở 'Vì sao' và tự quyết dùng bản mới hay giữ bản cũ."

### Bản 2: nếu B chưa kịp (giữ lộ trình hiện tại)

> "Hai tuần qua Minh ăn ngoài nhiều hơn hẳn. Yofina lập lộ trình mới: ăn uống là khoản thiết yếu, nên lần này bù một lần [362.000 ₫, đọc trên màn] từ quỹ Dự phòng, quỹ vẫn còn hơn 2,3 triệu. Phần chia lương hằng tháng vẫn tính theo mức chi thường ngày của Minh, không theo hai tuần ăn ngoài. Yofina không bao giờ lấy quỹ dự phòng cho khoản không thiết yếu, và Minh là người bấm quyết định."

Bản 2 **không** nói "đệm trước mục tiêu", vì lộ trình hiện tại chưa làm đúng điều đó. Phần này đưa sang trang slide "Đang hoàn thiện" (mục 4) và câu trả lời cho giám khảo (mục 5).

## 4. Trang slide: "Hũ theo nhu cầu bền vững"

**Tiêu đề:** Chia tiền theo nhu cầu bền vững, không chỉ theo danh mục chi

**Khối 1: bốn loại tiền, mỗi loại một luật** (BR-63 đến 69)

| Loại tiền | Hũ | Luật |
|---|---|---|
| Tiền để tiêu | Chi hằng ngày, Ăn uống, Đi lại, Giải trí | Dự báo ngày cạn trước kỳ lương |
| Tiền phải trả | Nghĩa vụ (tiền nhà, hóa đơn, trả sau) | Giữ đủ trước ngày đến hạn |
| Tiền không được đụng | Dự phòng (đệm an toàn) | Đích 3 tháng chi thiết yếu; không dùng cho khoản không thiết yếu |
| Tiền để dành có hạn | Quỹ dồn (Tết, sửa đồ), Mục tiêu (du lịch, laptop), Dài hạn | Quỹ dồn và mục tiêu có số tiền, ngày cần; trích đều mỗi kỳ |

**Khối 2: thứ tự ưu tiên:** Nghĩa vụ → Đệm → Quỹ dồn → Mục tiêu → Dài hạn (BR-65).

**Khối 3: chia sẵn, chỉ chờ một chạm (P8):** lương về là đã có đề xuất chia vào hũ theo tỷ lệ; người dùng bấm xác nhận. Bộ mặc định cho người mới đi làm (42% tiền tiêu, 33% tiền phải trả, 25% để dành) dựa trên số liệu Cục Thống kê, giá phòng trọ và hướng dẫn quỹ khẩn cấp của CFPB, rồi tự chỉnh theo tiền nhà người dùng khai (BR-78).

**Khối 4: khác gì ứng dụng thông thường** (nguồn chính thức, [09](09-phan-tich-doi-thu.md)): ví hiện tại có ngân sách theo danh mục và cảnh báo **sau khi** đã tiêu; công cụ chia lương của MoMo chỉ là máy tính gợi ý, "không lưu lại". Yofina có **số dư riêng thật** cho từng hũ và **nhìn trước** hũ nào sẽ hụt.

**Khối 5: đã chạy và đang hoàn thiện** (ghi thật, giám khảo là kỹ sư):

| Đã chạy (26/11) | Đang hoàn thiện / lộ trình |
|---|---|
| Ba hũ mặc định theo mục đích; cột mục đích của hũ | Lộ trình luôn giữ thứ tự "đệm trước mục tiêu" ([#66](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/66)) |
| Quỹ dồn với khoản có ngày cần; hũ mục tiêu bắt buộc có số tiền và hạn | Hiện đích hũ đệm cho người dùng; khóa mềm khi rút đệm (BR-64) |
| Tỷ lệ theo tiền nhà đã khai (BR-78 phần 1) | Bộ hũ theo giai đoạn sống (BR-70); cổng mở hũ dài hạn (BR-68) |
| Chia lương một chạm (BR-10) | Chia sẵn cả tiền vào ngoài lương ([#65](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/65)) |

## 5. Câu hỏi giám khảo có thể đặt và cách trả lời

| Câu hỏi | Trả lời |
|---|---|
| "Sao lộ trình rút quỹ đệm mà vẫn để dành đi du lịch?" | Nếu B đã làm: lộ trình mới bớt Du lịch trước, chỉ đụng đệm khi vẫn thiếu. Nếu chưa: "Ăn uống là khoản thiết yếu nên bù một lần; luật chặn tiêu quỹ dự phòng cho khoản không thiết yếu đã chạy. Bộ tối ưu đã phạt việc cắt Dự phòng nặng hơn cắt hũ mục tiêu; đưa đủ thứ tự 'đệm trước mục tiêu' vào lộ trình là phần đang hoàn thiện." |
| "Tỷ lệ 42/33/25 lấy ở đâu?" | Gộp từ bộ "Mới đi làm" có nguồn: thu nhập theo Cục Thống kê quý III/2026, giá phòng trọ TP.HCM, ăn uống theo Khảo sát mức sống dân cư, quỹ đệm theo CFPB ([02 mục B2a](02-business-rules.md)); rồi tự chỉnh theo tiền nhà người dùng khai |
| "Ví demo sao không đúng tỷ lệ bền vững?" | Minh là người dùng **trước khi** có Yofina: ba tháng liền phải rút hũ để dành bù tiền ăn. Yofina chỉ đề xuất, Minh quyết; ví demo giữ tỷ lệ cũ để thấy Yofina giúp chuyển dần sang cơ cấu bền vững |
| "Có tự chuyển tiền của người dùng không?" | Không. Mọi thay đổi số dư đi qua bản xem trước và xác nhận bằng token dùng một lần (BC-04, BR-45) |

## 6. Việc tiếp theo

- ✅ #66 đóng 01/12: dùng **bản chốt** ở mục 3; thay số trong ngoặc vuông bằng số trên lượt quay video (v41). Bảng "Đang hoàn thiện" ở mục 4 bỏ dòng "đệm trước mục tiêu trong lộ trình".
- Đưa mục 4 vào bộ slide 10 trang ([#37](https://github.com/thphuc06/HCPUS_MoMoMentum/issues/37)); mục 5 vào phần chuẩn bị hỏi đáp chung kết.
