# Lưu Notion và đặt lịch

Đọc khi người dùng yêu cầu lưu báo cáo vào Notion hoặc tự chạy định kỳ. Đây là tùy chọn: thu thập và xuất HTML vẫn dùng được nếu không có kết nối Notion hay công cụ đặt lịch. Dùng công cụ của môi trường hiện có; script không tự đăng nhập, giữ token hoặc tạo lịch hệ điều hành.

## Đích lưu và cột

Ưu tiên bảng đã được người dùng chọn trong chat hoặc `config/notion-export.json`. Dùng công cụ Notion tìm bảng liên quan trước khi hỏi lại. Fetch schema, view và hướng dẫn Markdown của kết nối trước khi ghi. Nếu chưa có đích và người dùng muốn một bảng theo dõi mới, tạo bảng phù hợp với yêu cầu của họ; không tạo bảng thứ hai khi đã có đích.

Lưu URL database, `collection://...` của data source và `view://...` nếu có vào cấu hình cục bộ. Các tên cột mặc định của lệnh chuẩn bị:

| Cột | Kiểu |
|---|---|
| Ý tưởng | Title, nguyên văn `title_vi` |
| Ngày báo cáo | Date của lượt quét, không phải ngày bài nguồn |
| Nhóm ngày | Select YYYY-MM-DD, cùng ngày báo cáo |
| Kênh, Nền tảng, Ưu tiên | Select; ưu tiên Làm ngay / Nên làm / Theo dõi |
| Lượt xem nguồn, Vượt nền (lần), Thứ tự | Number, số thiếu giữ null |
| Nguồn | URL |
| Tác giả nguồn, Cần kiểm, Khóa nhập | Text |

Nhóm view theo `Nhóm ngày`; sắp ngày mới trước, rồi kênh và thứ tự. Khi thêm ngày mới vào Select, fetch trước và giữ mọi lựa chọn cũ. Nếu bảng có tên cột khác, ánh xạ payload theo schema thật trước khi ghi; có thể cấu hình tên ba cột ngày/nhóm/khóa bằng các trường tương ứng trong `notion-export.json`. Không đổi schema khác chỉ để khớp ví dụ này.

## Xuất một lượt

1. Hoàn tất các HTML (bốn, hoặc năm khi hôm đó có Reddit) và `data/tong-hop/YYYY-MM-DD.json`. Chỉ xuất những ý có trong lựa chọn tổng hợp, một ý/kênh/ngày một dòng.
2. Chạy `viral.py notion-payload --date YYYY-MM-DD --home <thư mục dữ liệu>`. Lệnh kiểm ngày, nguồn, trùng lựa chọn và tiêu đề khớp HTML; tạo `data/notion/YYYY-MM-DD-payload.json` với `parent` và `pages`. Đây chỉ là chuẩn bị cục bộ, chưa lưu lên Notion. Không đổi `title_vi` thành câu diễn giải khi chuyển sang Notion; giữ ⭐/⏳.
3. Tra các dòng ngày đó trên Notion, đối chiếu `Khóa nhập = report_date|channel|platform|source_id` (platform gốc `x`, `tiktok`, `youtube`, `reddit`; nếu cột Nền tảng của bảng chưa có lựa chọn Reddit thì thêm lựa chọn đó trước khi ghi). Đã đúng thì bỏ qua; cần sửa thì sửa chính dòng ấy, giữ phần ghi chú người dùng bổ sung. Không chỉ dựa vào manifest local để quyết định đã tồn tại.
4. Dùng công cụ Notion tạo các dòng còn thiếu từ payload. Mỗi dòng có đầy đủ tóm tắt, bằng chứng, góc kể, hook, định dạng/độ dài, nhịp video, caption/hashtag, video dài, công sức/hạn/rủi ro và tài liệu đối chiếu nếu có. Lưu ID/URL từng dòng ngay sau mỗi batch vào `data/notion/YYYY-MM-DD-import.json`; phản hồi không rõ thì truy vấn lại trước khi thử tạo lần nữa.
5. Đọc lại dòng và nội dung để kiểm số lượng, khóa duy nhất, tiêu đề nguyên văn, ngày/nhóm, số liệu, hook và khung đầy đủ. Chỉ đánh dấu `sync_status: verified` khi đã kiểm. Giữ journal có `report_date`, số mới/cập nhật/bỏ qua và `rows` với `import_key`, `notion_page_id`, `notion_url`, `notion_title`, `sync_status`.

Nếu lỗi/quota/mất kết nối: giữ HTML và payload, ghi `pending` hoặc `partial` cùng lỗi cụ thể, báo phần chưa lưu. Lượt sau tiếp tục phần thiếu từ báo cáo cũ, không thu thập lại hay nhập trùng. Đừng báo lưu thành công khi mới tạo payload.

## Chạy định kỳ

Khi người dùng yêu cầu lịch, dùng giờ và múi giờ họ chọn; ví dụ 05:00 hằng ngày theo giờ Việt Nam là UTC+07:00. Tìm lịch của công việc này trước, cập nhật lịch hiện có thay vì tạo trùng. Thực hiện tạo/cập nhật bằng công cụ đặt lịch và kiểm trạng thái thật; không coi việc ghi JSON cấu hình là đã đặt lịch.

Nội dung lịch cần giữ: đường dẫn skill và dữ liệu thực tế; bắt đầu bằng `status`; ngày báo cáo theo múi giờ đã chọn; thu thập/biên tập/xuất các HTML (Reddit là tuỳ chọn: nguồn lỗi thì bỏ qua và ghi vào kết quả, không dừng lượt chạy); không collect lại sau analysis hoặc chạy chồng; số ý theo hồ sơ, chủ đề rộng nếu đã chọn; tiêu đề nguyên văn; đích Notion đã lưu; chống trùng, kiểm chứng và xử lý phần chờ đồng bộ. Lưu ID lịch trả về cùng giờ/múi giờ trong cấu hình để lần sau tìm đúng lịch.

Quyền quét và ghi đích đã được người dùng giao cho lịch tiếp tục áp dụng trong các lượt sau; không hỏi lại mỗi ngày. Nếu môi trường không hỗ trợ chạy định kỳ hoặc Notion chưa kết nối, nêu đúng phần còn thiếu và vẫn hoàn thành phần độc lập làm được.

Kết quả mỗi lượt: ngày báo cáo, số ý mỗi kênh, số dòng mới/cập nhật/bỏ qua đã kiểm, link Notion và các HTML, phạm vi thiếu quan trọng. Không đính kèm ID bảng, dữ liệu báo cáo hay đường dẫn máy của người dùng vào bản skill công khai.
