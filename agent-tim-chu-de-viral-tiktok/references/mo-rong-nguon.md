# Rà nguồn và mở phễu chủ đề

Đọc khi người dùng muốn mở phễu, rà danh sách nguồn hoặc kết quả đang quá nghiêng về code/agent. Định hướng và số ý trong `config/kenh.md` của họ có ưu tiên hơn ví dụ ở đây.

## Chọn chủ đề rộng mà vẫn trực tiếp về AI

Bảy mảng gợi ý: văn phòng/email/họp/tài liệu; học tập/nghiên cứu/ngoại ngữ; ảnh/video/âm thanh/thiết kế; đời sống/thiết bị; hiểu đúng AI/kiểm chứng/quyền riêng tư; nghề nghiệp/khách hàng/kinh doanh; tin mới/so sánh công cụ dễ hiểu. Nghề của khán giả quyết định ví dụ, không nhất thiết giới hạn mảng.

Với yêu cầu 7 ý/kênh, cố gắng ít nhất 4 mảng và tối đa 2 ý code/agent chuyên sâu khi đủ nguồn đạt chuẩn. Không tách nhiều tính năng cùng một sự kiện thành nhiều ý để lấp chỗ; thiếu vẫn để thiếu. Đánh dấu ý chưa viral hoặc còn phải kiểm bằng `theo-doi`.

## Rà danh sách

1. Đọc `kenh.md`, danh sách hiện có và `config/source-reserve.json` nếu có. Chạy `viral.py audit all`; lưu bản sao cấu hình trước khi thay đổi.
2. Đối chiếu từng mảng đang thiếu. Giữ hãng để bắt tin và kiểm nguồn; bổ sung nhà sáng tạo về công việc, học tập, sáng tạo và đời sống nếu họ còn hoạt động và có bài AI thực sự. Tên kênh phổ biến không đủ để kết luận phù hợp.
3. Kiểm handle/ID thật và mẫu bài bằng `check` hoặc audit thử với `--extra`. Có thể dùng `collect --out` ở thư mục thử để không sửa lịch sử; không ghi đè snapshot ngày đã biên tập. Nguồn mới chỉ là nguồn chủ đề cho tới khi đủ tiêu chí kênh mẫu trong `kenh.md`, gồm xem video để đánh giá cách làm.
4. Chuyển nguồn ít bài AI/đăng thưa sang dự bị, ghi lý do và ngày kiểm. Một lần lỗi hoặc ít bài không đủ để bỏ nguồn gốc quan trọng. Không tự đưa lại kênh người dùng đã loại.
5. Tăng chỗ xuất ứng viên trong `max_out` nếu cần để nguồn mới có cơ hội vào biên tập; giữ ngưỡng chất lượng và không tự bật dịch vụ trả phí. Báo số nguồn thêm/bớt, phạm vi đã kiểm và thời điểm danh sách mới có hiệu lực.

Mẫu phát hành đã mở rộng tới X 191, TikTok 95, YouTube 42 tài khoản. `setup` giữ file người dùng đã có; cập nhật skill không tự thay danh sách riêng của họ. Khi họ yêu cầu cập nhật nguồn, gộp có chủ đích và giữ các lựa chọn riêng.

## Giới hạn cần ghi trong báo cáo

- X: tách số tài khoản đọc được và kết quả truy vấn. Nếu truy vấn trống, không nói đã tìm khắp X. Mức vượt nền phải đọc đúng `outlier_basis` khi có; không mặc định là lượt xem.
- TikTok miễn phí: chỉ caption và lượt xem, không có đủ tương tác hay bằng chứng phân phối tự nhiên. Ít ứng viên 48 giờ thì mở 168 giờ trước phân tích và ghi cửa sổ. Từ khóa có thể lọt nhầm như “Ai Cập”; vẫn kiểm lại bài có trực tiếp về AI không.
- YouTube: RSS chỉ trả một mẫu video gần nhất; dùng để lấy chủ đề, không coi là công thức TikTok đã thắng. Video đăng mới không tự chứng minh tính năng vừa ra mắt.
- Reddit: dữ liệu đến từ kho lưu trữ công khai, chậm hơn Reddit; bài dưới 36 giờ có điểm thấp hơn số thật. Điểm upvote không phải lượt xem. Một bài là lời kể của một người dùng ẩn danh, chưa phải sự thật đã kiểm.
- Mọi nền tảng: số tuyệt đối lớn khác vượt nền; mức xem/giờ trung bình khác tăng trưởng giữa hai lần đo; đính kèm chưa xem khác kết quả đã tự thử. Ghi rõ từng trường hợp, không bịa cảnh, lời thoại hoặc kết quả demo.
