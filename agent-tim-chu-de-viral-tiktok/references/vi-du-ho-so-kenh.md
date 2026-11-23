# Ví dụ hồ sơ kênh đã điền (SlimAI)

Đây là `config/kenh.md` thật của hai kênh Ây AI và SlimAI Think sau buổi thiết lập đầu tiên, để bạn (hoặc AI Agent) thấy một hồ sơ điền xong trông thế nào. Đừng chép nguyên: hãy phỏng vấn người dùng và điền theo kênh của họ (xem `thiet-lap.md`). Số liệu follower trong ví dụ đo ngày 20/11/2026.

---

# Hồ sơ kênh và tiêu chí chọn

File này là bộ lọc chính. Mỗi lần quét, Claude đọc nó để quyết định ý tưởng nào hợp kênh nào.
Chỗ nào còn để trống chưa điền thì skill sẽ hỏi bạn rồi điền giúp. Bạn cũng có thể tự sửa bất cứ lúc nào.

Số ý tưởng mỗi kênh mỗi lần quét: 3

## Kênh của tôi

Mỗi kênh một mục. Tên trong ngoặc `...` là tên ngắn sẽ hiện trên báo cáo. Có thể có 1 đến 5 kênh.

### 1. Ây AI Cho Người Đi Làm — kênh nội dung AI (`Ây AI`) — @ayaichonguoidilam

- **Khán giả**: người đi làm, chủ doanh nghiệp, quản lý; cần dùng AI trong công việc, không nhất thiết biết code.
- **Vai**: người làm "tôi đã làm thế nào": giới thiệu công cụ và cách dùng AI/AI Agent, ưu tiên miễn phí, tiết kiệm token.
- **Cỡ kênh**: 7.116 follower; mức thường 4.949 lượt xem; video tốt nhất 67.100; 2,4 video mỗi tuần (đo ngày 2026-11-20).
- **Công thức đã thắng trên chính kênh**: "Công cụ / cách dùng miễn phí" cho Claude, Claude Code, AI Agent: 67.100 (công cụ miễn phí hạn chế tiêu thụ token Claude), 18.300 (công cụ AI Agent miễn phí tôi hay dùng), 15.800 (tạo đội quân AI Agent làm việc miễn phí).
- **Câu hỏi kiểm tra**: Người đi làm có thể dùng ngay công cụ hoặc cách này vào việc của mình, miễn phí hoặc gần như miễn phí, trong 10–15 phút không?

### 2. SlimAI x Think — kênh nội dung người (`SlimAI Think`) — @slimai.x.think

- **Khán giả**: người đi làm, chủ doanh nghiệp, quản lý; cần hiểu AI để ra quyết định và dẫn dắt đội nhóm.
- **Vai**: người giải thích và người ra quyết định: giải nghĩa khái niệm, rủi ro, câu hỏi nên hỏi trước khi làm (hiện nói về vibecode, kiến trúc phần mềm với AI). Vai này tách khỏi `Ây AI`: Ây AI trả lời "dùng thế nào", SlimAI Think trả lời "là gì, rủi ro gì, quyết định ra sao". Cần bạn xác nhận lại cách tách này.
- **Cỡ kênh**: 326 follower; mức thường 391 lượt xem; video tốt nhất 987; 8 video mỗi tuần (đo ngày 2026-11-20). Kênh còn nhỏ, chưa có công thức thắng lặp lại.
- **Công thức đã thắng trên chính kênh**: chưa rõ. Video cao nhất là câu hỏi mở đầu kiểu "Cần những gì để bắt tay vào vibecode??" (987), "Rủi ro và kiến trúc phần mềm khi vibecode là gì?" (549), "Ai thì vibecode được?" (500).
- **Câu hỏi kiểm tra**: Chủ doanh nghiệp hoặc quản lý xem xong có hiểu hơn để quyết định có dùng AI cho việc đó hay không, mà không cần biết code?

## Tiêu chí chọn kênh để học theo

Có hai loại nguồn, dùng khác nhau:

- **Kênh mẫu**: học cả chủ đề lẫn công thức trình bày. Phải qua đủ 5 điều kiện dưới đây.
- **Nguồn tin**: hãng AI, báo chí, tài khoản X của người trong ngành. Chỉ lấy chủ đề và số liệu, không học cách trình bày.

| # | Điều kiện | Ngưỡng | Vì sao |
|---|---|---|---|
| 1 | Đúng ngách | Từ 60% video cùng chủ đề với kênh của bạn | Kênh lạc đề cho ý tưởng không dùng được |
| 2 | Còn hoạt động | Từ 2 video mỗi tuần, video mới nhất trong 7 ngày | Kênh ngủ không cho tín hiệu hằng ngày |
| 3 | Thắng nhờ nội dung, lặp lại được | Trong 12 video gần nhất có từ 2 video gấp 3 lần mức thường của chính kênh đó | Một video trúng có thể là may. Hai video thì là công thức |
| 4 | Đủ lớn để đáng học | Video tốt nhất từ 20 nghìn lượt xem | Phải thắng rõ hơn kênh của mình thì mới có gì để học |
| 5 | Làm lại được | Một người, nói trước ống kính hoặc quay màn hình | Điều kiện này phải xem video mới biết |

Loại ngay: kênh đăng lại video người khác, kênh hứa kiếm tiền nhanh, kênh hãng có dấu hiệu chạy quảng cáo, kênh chỉ bán khoá học.

Số lượng nên có: mỗi kênh của bạn 10–15 kênh mẫu. Lệnh `viral.py check tiktok <tên kênh>` đo giúp điều kiện 2, 3, 4.

Kênh đã loại, đừng thêm lại: (chưa có)

## Tiêu chí chọn nội dung

### Vòng 1: điều kiện chung (trượt một điều là loại)

1. Nói trực tiếp về AI: một công cụ hay mô hình AI, cách dùng AI, hoặc tác động của AI lên công việc và kinh doanh. Bài chỉ bàn chuyện chung (lời khuyên nghề nghiệp, toán, vật lý, xe điện, khởi nghiệp…) thì loại, dù tác giả là người trong ngành AI hoặc bài có nhắc AI một câu cho có. Phần máy đã lọc theo từ khoá, nhưng bạn vẫn phải tự kiểm lại từng ý trước khi đưa vào báo cáo.
2. Có bằng chứng thắng: gấp từ 3 lần mức thường của kênh gốc, hoặc thuộc hạng viral trở lên, hoặc còn mới và đang tăng nhanh. Tin lớn chưa viral vẫn được chọn nhưng phải nói rõ là chưa viral.
3. Một người làm xong trong một ngày, và tự thử lại được trước khi quay.
4. Chưa từng chọn, trừ khi có diễn biến mới.
5. Không thuộc mục "Tránh".

### Vòng 2: giao cho kênh

Dùng câu hỏi kiểm tra của từng kênh. Một nguồn chỉ giao cho một kênh. Nếu hợp nhiều kênh, giao cho kênh có điểm hợp cao hơn.

### Vòng 3: ba vai của ý tưởng

Mỗi ý tưởng mang một vai (trường `slot`). Cố gắng để mỗi kênh có đủ cả ba vai:

| `slot` | Nghĩa | Lấy từ đâu |
|---|---|---|
| `chac-thang` | Công thức đã được chứng minh với khán giả Việt | Video kênh Việt vượt mức thường, hoặc chủ đề trùng công thức đã thắng trên chính kênh |
| `di-truoc` | Đang thắng ở nước ngoài, kênh Việt được quét chưa ai làm | Nhà sáng tạo quốc tế, báo cáo X cùng ngày |
| `bat-tin` | Tin hoặc xu hướng trong 48 giờ, kể theo góc của kênh | Hãng AI, báo chí, X |

Khi thiếu ứng viên đạt vòng 1, lấp theo thứ tự: video trong 7 ngày → thêm một ý `chac-thang` → ứng viên điểm thấp hơn, xếp mức `theo-doi` và ghi rõ "chưa viral". Nếu vẫn thiếu, để thiếu và nói rõ. Không bịa cho đủ.

## Giọng

- Nói như người thật, câu ngắn, ví dụ đời thường. Không hô khẩu hiệu, không phóng đại.
- Luôn tự thử trước khi khuyên người khác dùng.

## Tránh

- Tin gọi vốn, chính trị, kiện tụng, chuyện đời tư, thuyết âm mưu.
- Nội dung quá kỹ thuật trừ khi có góc đời thường.
- Lời hứa kiếm tiền nhanh.
- Bài tự gắn mác BREAKING mà không có nguồn.
- Bài không nói trực tiếp về AI (xem điều kiện 1 ở vòng 1). Ví dụ đã bị người dùng loại: một dòng khuyên "người làm toán nên chuyển sang vật lý, người làm phần mềm nên chuyển sang xây công cụ kiểm tra".

## Năng lực sản xuất

- Mỗi kênh đăng mấy video mỗi ngày, ai làm: chưa rõ, tạm tính mỗi kênh 1 video mỗi ngày (cần bạn xác nhận lại).
