# Reddit: nguồn để lấy chủ đề và câu hỏi thật

Đọc file này trước khi quét Reddit hoặc khi người dùng muốn thêm, bớt subreddit.

## Reddit dùng để làm gì

Reddit là nơi người dùng tự kể chuyện, hỏi và tranh luận về AI. Dùng nó để biết **người ta đang vướng gì, bực gì, khoe gì**: câu hỏi lặp lại nhiều, mẹo được lưu, lỗi vừa xảy ra, tranh cãi đang nóng. Đây là nguồn chủ đề và góc nhìn, không phải nguồn công thức video.

Reddit là nền tảng **tuỳ chọn**. Nguồn của nó là bên thứ ba, có thể vắng một ngày. Khi lệnh quét Reddit lỗi, làm tiếp với X, TikTok, YouTube và nói rõ là hôm nay không có Reddit. Không dừng cả lần quét vì Reddit.

## Dữ liệu lấy từ đâu

- Kho lưu trữ công khai **Arctic Shift** (`arctic-shift.photon-reddit.com`): bài của từng subreddit, kèm điểm upvote, số bình luận, nhãn bài. Miễn phí, không cần khoá, không đăng nhập.
- Skill **không gọi thẳng Reddit**. Các địa chỉ không đăng nhập của Reddit nay trả về trang đòi đăng nhập hoặc mã 403, và skill không vượt lớp chặn đó. Nếu mạng của người dùng chặn Reddit thì cũng không tìm cách vòng qua.
- Không có: lượt xem, tỷ lệ upvote, nội dung bình luận, tìm theo từ khoá ngoài danh sách. Số thành viên của subreddit lấy từ kho lưu trữ, có thể cũ.
- Dùng nguồn có chừng mực: bộ thu thập gọi tuần tự, mỗi giây một lượt, và có giới hạn số lượt cho mỗi subreddit. Đừng chạy lại nhiều lần trong ngày.

## Ba giới hạn phải nhớ khi biên tập

1. **Điểm của bài mới thấp hơn số thật.** Kho lưu trữ cập nhật điểm chậm. Bài dưới khoảng 36 giờ mang nhãn `diem-chua-chot`; con số của nó là mức tối thiểu, không phải số cuối. Khi dẫn số của bài như vậy, viết "ít nhất … upvote lúc quét".
2. **Tin rất mới có thể sót hoặc bị xếp thấp.** Reddit qua nguồn này chậm hơn X chừng một đến hai ngày. Dùng X để bắt tin, dùng Reddit để xem người dùng phản ứng thế nào với tin đó.
3. **Chỉ có tiêu đề và đoạn đầu bài.** Nội dung trong ảnh, video, link ngoài và phần bình luận bạn chưa đọc. Ghi rõ ở `risk` và nhắc người dùng mở bài gốc. Không kể lại "bình luận nói gì".

## Các rổ ứng viên (`origin`)

| Giá trị | Nghĩa | Cách dùng |
|---|---|---|
| `tin` | Subreddit chung về AI và của từng hãng (r/ChatGPT, r/ClaudeAI, r/singularity…) | Phản ứng của người dùng với tin, trải nghiệm thật, chuyện vui đang lan |
| `thuc-hanh` | Cách dùng, công cụ, prompt (r/ChatGPTPro, r/ClaudeCode, r/PromptEngineering…) | Nguồn tốt nhất cho video "làm thế nào". Ngưỡng điểm thấp hơn vì subreddit nhỏ |
| `sang-tao` | Ảnh và video làm bằng AI | Xu hướng hình ảnh; nội dung nằm trong ảnh, video nên phải mở bài gốc |
| `doi-song` | Subreddit về công việc, kinh doanh, công nghệ nói chung, chỉ lấy bài có từ khoá AI | Người ngoài giới AI đang nói gì về AI: việc làm, chi phí, lo ngại. Hợp kênh nói với người quản lý |

## Cách đọc tín hiệu

- **Điểm upvote** là số chính (upvote trừ downvote). Trường `views` luôn để trống vì Reddit không công bố lượt xem. Đừng gọi điểm upvote là lượt xem.
- **So với bài nổi thường** (`outlier_ratio`): điểm của bài chia cho trung vị của các bài cao điểm nhất trong cùng subreddit, chỉ tính bài đã đăng hơn 24 giờ. Từ 2 lần là nổi bật trong subreddit đó. Cách so này khác X, TikTok và YouTube, đọc `outlier_basis` trước khi viết.
- **`tranh-luan`**: bình luận từ nửa số upvote trở lên. Chủ đề chia phe, hợp video nêu quan điểm.
- **`lan-nhieu-sub`**: cùng một link hoặc cùng tiêu đề xuất hiện ở từ hai subreddit. Đây là tín hiệu chủ đề đang lan mạnh nhất của Reddit. Danh sách đầy đủ ở `context.multi_subreddit`.
- **`cau-hoi`**: tiêu đề là câu hỏi. Câu hỏi được nhiều upvote là câu hỏi nhiều người cùng có, dùng thẳng làm câu mở video được.
- **`co-anh-video`**: nội dung chính không nằm trong chữ.
- **Nhãn bài** (`flair`) cho biết loại bài: tin, hài, hỏi đáp, khoe sản phẩm. Bài hài (`Funny`, `Humor`, `Meme`) nhiều upvote chưa chắc là chủ đề làm được.

## Chọn bài cho kênh

- Một bài Reddit là lời của một người dùng ẩn danh. Luôn viết "một người dùng trên r/… kể rằng", không viết như sự thật đã kiểm chứng. Con số, ảnh chụp email, lời tố cáo trong bài phải được kiểm lại từ nguồn chính thức trước khi đưa vào video.
- Vai (`slot`) hợp nhất với bài Reddit là `di-truoc` (câu chuyện đang thắng ở cộng đồng quốc tế, kênh Việt chưa ai làm) và `bat-tin` khi bài còn mới.
- Bài chính trị, chuyện đời tư, giá cổ phiếu trên r/technology hay r/Futurology vẫn bị loại theo mục "Tránh" trong `kenh.md`, dù điểm rất cao.
- Trong `why_viral`, bằng chứng số liệu dùng điểm upvote, số bình luận, mức so với bài nổi thường và các subreddit cùng đăng.

## Cửa sổ quét và độ phủ

- Mặc định 72 giờ. Ít ứng viên thì chạy `viral.py collect reddit --hours 168`.
- Bảng tóm tắt in dòng "Chỉ phủ một phần cửa sổ" cho subreddit quá đông: bộ thu thập đã chạm giới hạn số lượt (`max_pages_per_subreddit`) trước khi lùi hết cửa sổ. Kết quả vẫn dùng được, chỉ cần ghi lại trong báo cáo.
- Một lần quét mất khoảng 5–8 phút vì gọi tuần tự. Chạy nền.

## Thêm, bớt subreddit

1. Lấy tên từ link (`reddit.com/r/ClaudeAI` → `ClaudeAI`).
2. Kiểm trước: `viral.py audit reddit --extra <tên> …` cho biết subreddit có bài không, bao nhiêu bài về AI, bài tốt nhất được bao nhiêu điểm.
3. Thêm vào đúng nhóm trong `config/reddit/watchlist.json`. Subreddit chuyên AI dùng `filter: none`; subreddit nói nhiều chủ đề dùng `filter: keyword`.
4. Subreddit người dùng đã bỏ thì ghi vào `da_loai` trong cùng file và không thêm lại.

## Bẫy riêng

- Tiêu đề Reddit hay phóng đại và mỉa mai. "Claude sabotages research" có thể là một lời kể chưa ai xác nhận.
- Bài quảng cáo trá hình (người viết tự giới thiệu sản phẩm của mình) có nhiều ở các subreddit về công cụ và khởi nghiệp. Loại theo quy tắc không giới thiệu công cụ có tài trợ.
- Link mở bài gốc dùng `www.reddit.com`. Nếu mạng của người dùng không mở được, đổi `link_host` trong `config/reddit/settings.json` thành `old.reddit.com`, hoặc họ mở trên thiết bị khác. Không tìm cách vượt chặn.
