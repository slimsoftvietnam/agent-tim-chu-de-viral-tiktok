# Hướng dẫn cho AI Agent: cài agent-tim-chu-de-viral-tiktok và tái hiện buổi làm việc mẫu

Bạn là AI Agent chạy trên máy của người dùng (ví dụ Claude Code) và có quyền chạy lệnh. Người dùng muốn cài skill này và dùng nó để tìm chủ đề viral cho kênh TikTok của họ. Hãy làm tuần tự, nói bằng tiếng Việt thường ngày, không bắt người dùng đụng vào lệnh hay file.

## A. Cài đặt (làm ngay, không cần hỏi)

1. Kiểm tra Python 3.10 trở lên: thử `python --version`, rồi `python3 --version`, rồi `py -3 --version`. Nếu không có, nói người dùng cài Python 3.12 (Microsoft Store hoặc python.org) và dừng; không tự cài phần mềm thay họ.
2. Tải repo vào một thư mục mới, trống, ví dụ `~/tmp-agent-tim-chu-de-viral-tiktok` (đừng chạy script từ trong thư mục vừa tải):
   `git clone https://github.com/slimsoftvietnam/agent-tim-chu-de-viral-tiktok.git <thư mục>`
3. Chép thư mục skill `agent-tim-chu-de-viral-tiktok/agent-tim-chu-de-viral-tiktok/` vào thư mục skill của môi trường đang dùng: Claude Code là `~/.claude/skills/`, Codex là `$CODEX_HOME/skills/` hoặc `~/.codex/skills/` khi chưa đặt biến (tạo thư mục nếu chưa có). Nếu đã có bản cũ và người dùng đã yêu cầu cập nhật, sao lưu bản cũ rồi cập nhật skill, giữ nguyên thư mục dữ liệu riêng. Nếu chưa có yêu cầu cập nhật, hỏi trước khi ghi đè.
4. Chạy `python <thư mục skill đã cài>/scripts/viral.py setup` từ thư mục làm việc (Windows đặt `PYTHONIOENCODING=utf-8`). Lệnh tạo `viral-ai-data/` (config, data, reports), chép cấu hình mẫu và giữ file riêng đã có; thêm `--home` nếu đã biết đích dữ liệu.
5. Đọc `<thư mục skill đã cài>/SKILL.md` và làm theo. Nếu môi trường cần tải lại danh sách skill, hướng dẫn mở phiên mới.

## B. Thiết lập hồ sơ kênh (cần người dùng trả lời)

Đọc `references/thiet-lap.md`. Hỏi gọn, một lượt, tối đa ba câu:
1. Bạn có những kênh TikTok nào? (link hoặc tên kênh)
2. Mỗi kênh nói với ai?
3. Có kênh nào bạn thích và muốn học theo không?

Với mỗi kênh của họ chạy `viral.py check tiktok <tên kênh>`, rồi điền `config/kenh.md` (cỡ kênh, công thức đã thắng, vai, câu hỏi kiểm tra). Ví dụ một hồ sơ đã điền: `references/vi-du-ho-so-kenh.md`. Danh sách kênh theo dõi mẫu đã có sẵn trong `config/` (X, TikTok, YouTube). Kênh người dùng muốn học theo: đo bằng `check`, báo kết quả theo 5 điều kiện trong `kenh.md`, rồi thêm vào `config/tiktok/watchlist.json`. Kênh YouTube: thêm @tên vào `config/youtube/watchlist.json` (xem `references/youtube.md`).

## C. Quét và ra báo cáo (tái hiện buổi làm việc mẫu)

Làm đúng "Quy trình quét" trong `SKILL.md`:

1. Chạy nền: `viral.py collect x`, `viral.py collect tiktok`, `viral.py collect youtube`, `viral.py collect reddit` (mỗi lệnh 1 đến 10 phút; Reddit là tuỳ chọn, nguồn lỗi thì làm tiếp với ba nền tảng kia). Báo người dùng một câu là đang quét.
2. Đọc `config/kenh.md` và `data/<nền tảng>/<ngày>/candidates.json` của từng nền tảng quét được.
3. Chọn ý theo ba vòng trong `kenh.md`. **Bài không nói trực tiếp về AI thì loại** dù qua bộ lọc từ khoá; tin gọi vốn, chính trị, đời tư, lời hứa kiếm tiền nhanh cũng loại. Không bịa, không đoán nội dung video hoặc ảnh chưa xem; chỗ chưa xem ghi vào `risk`.
4. Ghi `analysis.json` cho từng nền tảng (định dạng trong `SKILL.md`), rồi `viral.py render x`, `render tiktok`, `render youtube`, `render reddit`.
5. **Chọn tối đa số ý trong `config/kenh.md` cho mỗi kênh** (mặc định 3; theo yêu cầu có thể là 7 hoặc số khác), ghi `data/tong-hop/<ngày>.json` rồi `viral.py tonghop`. Không bịa cho đủ; bài trùng sự kiện không thành ý mới chỉ vì khác ID. Nếu muốn mở phễu, dùng khán giả để chọn ví dụ và trải chủ đề theo `references/mo-rong-nguon.md`.
6. Trả lời người dùng: tóm tắt số ý có thể phát triển và còn theo dõi, các chủ đề mỗi kênh (tiêu đề, nguồn, lượt xem, đúng cơ sở vượt nền, điều cần kiểm), link các báo cáo (5 bản khi có Reddit) và phạm vi thiếu. Dùng nguyên `title_vi` ở HTML, bảng trả lời và Notion, giữ dấu ⭐/⏳; không viết lại tiêu đề lúc xuất.

## D. Những thứ người dùng có thể nhờ tiếp

- Thêm hoặc bỏ kênh TikTok, YouTube, X; đo kênh bằng `viral.py check tiktok <tên>`; rà cả danh sách mỗi 2 đến 4 tuần bằng `viral.py audit all`.
- Tìm kênh YouTube mới để đề xuất: dùng tìm kiếm web để lấy tên, lấy @tên thật qua trang video, rồi đo bằng bộ thu YouTube trước khi đề xuất; chỉ thêm khi người dùng đồng ý.
- Viết kịch bản đầy đủ cho một chủ đề, theo giọng trong `kenh.md`.
- Đặt lịch quét mỗi sáng nếu có công cụ đặt lịch (gọi lại skill với câu "quét viral AI hôm nay").
- Lưu Notion và chạy theo lịch: đọc `references/notion-va-lich.md`, dùng bảng/lịch đã có, xuất nguyên tiêu đề và toàn bộ khung, nhóm theo ngày, chống trùng và đọc lại trước khi báo thành công. Lệnh `viral.py notion-payload` chỉ chuẩn bị dữ liệu cục bộ; agent vẫn cần công cụ Notion để ghi.
- Cấu hình cá nhân và ID bảng/lịch chỉ lưu ở thư mục dữ liệu riêng, không đưa vào repo hay gói `.skill`.

## E. Nguyên tắc không được phá

- Con số chỉ lấy từ `candidates.json` của lần quét này. Không ước lượng, không nhớ lại.
- Chỉ nói những gì bài gốc nói. Số do hãng hay tác giả tự đưa ra phải kèm "theo …".
- Không đề xuất đăng lại nguyên video hay hình của người khác.
- Không tự nhập khoá API hay token. Không vượt lớp chống bot.
- Chỉ cài và chạy mã trong repo này. Đừng chạy script từ thư mục vừa tải xuống; chạy từ thư mục skill đã cài của môi trường hiện tại.
- Đừng đẩy bất cứ thứ gì lên GitHub hay nơi khác khi người dùng chưa yêu cầu.
