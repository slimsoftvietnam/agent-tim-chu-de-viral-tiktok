# YouTube: nguồn để lấy chủ đề

Đọc file này trước khi quét YouTube hoặc khi người dùng muốn thêm kênh YouTube.

## YouTube dùng để làm gì

YouTube là nguồn **chủ đề**: kênh lớn đang nói gì về AI trong 72 giờ qua. Đừng dùng nó để học công thức video ngắn (việc đó của TikTok) và đừng coi một video nhiều lượt xem là "ý tưởng đã thắng" nếu nó không vượt mức thường của kênh.

## Dữ liệu lấy từ đâu

- Nguồn cấp công khai của từng kênh (`youtube.com/feeds/videos.xml`): 15 video mới nhất, có tiêu đề, mô tả, lượt xem, lượt thích. Không cần khoá, không có lớp chặn.
- Trang kênh (`youtube.com/@tên`) chỉ để đổi @tên thành mã kênh và đọc số người đăng ký. Kết quả nhớ trong `data/youtube/channels.json`, tuần sau mới hỏi lại số người đăng ký.
- Không có: bình luận, chia sẻ, thời lượng, tìm theo từ khoá. Kênh nào không có trong `config/youtube/watchlist.json` thì không thấy.

## Cách đọc tín hiệu

- **Cửa sổ 72 giờ** (không phải 48): YouTube đẩy video chậm hơn X và TikTok. Nếu ít video, chạy `viral.py collect youtube --hours 168`.
- **Mức thường** tính trên video cùng dạng (Shorts hoặc video dài) của chính kênh. Nhãn "so với trung vị … cùng dạng" cho biết đã so đúng dạng hay phải lấy chung.
- **Xem / người đăng ký** vượt 1 nghĩa là video đã ra khỏi tệp người đăng ký.
- **Tỷ lệ thích** (thích / lượt xem) từ 5% trở lên là tốt.
- **Chỉ có tiêu đề để xét chủ đề.** Bộ lọc AI dò tiêu đề và hashtag, không dò mô tả. Tiêu đề kiểu "Claude JUST solved…" hay "AI just BROKE SaaS…" là tiêu đề câu view, chưa chứng minh nội dung đúng. Ghi rõ ở `risk` là chưa xem video, và đừng lấy lời trong tiêu đề làm sự thật.
- **Video của kênh hãng** (OpenAI, Google…) là tin hãng tự đưa, viết "theo OpenAI", "theo Google".

## Thêm kênh YouTube

1. Lấy @tên từ link (`youtube.com/@mreflow` → `mreflow`), hoặc mã kênh bắt đầu bằng `UC`.
2. Chạy `viral.py audit youtube --extra <tên> …` để kiểm tra mới được thêm, hoặc `viral.py collect youtube --limit-accounts 3` sau khi thêm để thử.
3. Thêm vào `config/youtube/watchlist.json`: kênh Việt vào nhóm "Kênh Việt chuyên AI" (`lang: vi`), kênh quốc tế vào "Nhà sáng tạo AI quốc tế", kênh hãng vào "Hãng AI".
4. Kênh sai @tên sẽ báo "lỗi" trong báo cáo kênh không lấy được.

## Bẫy riêng

- Kênh nói nhiều chủ đề (Google, NetworkChuck…) vẫn đã qua bộ lọc từ khoá, nhưng một video nhắc "AI" trong tiêu đề chưa chắc về AI trong công việc. Đọc kỹ tiêu đề.
- Video Shorts và video dài có phân bố lượt xem rất khác nhau, đừng so thẳng với nhau.
- Số lượt xem YouTube cập nhật chậm hơn trang web, nên có thể thấp hơn con số người xem thấy.
