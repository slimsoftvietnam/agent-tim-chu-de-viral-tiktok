# Agent tìm chủ đề viral cho TikTok

AI Agent (Claude, Codex hoặc môi trường chạy được Python) quét bài và video về AI trên **X, TikTok, YouTube và Reddit**, lọc ra chủ đề hợp với từng kênh TikTok của bạn, và trả về **5 báo cáo HTML**. Có thể lưu vào Notion và chạy định kỳ khi môi trường có các công cụ tương ứng.

| Báo cáo | Nội dung |
|---|---|
| `reports/tong-hop/<ngày>.html` | **Bản tổng hợp**: các chủ đề nên làm theo số lượng trong hồ sơ kênh, vì sao, hook, điều cần kiểm trước |
| `reports/x/<ngày>.html` | Bài viral trên X, kèm kịch bản TikTok gợi ý |
| `reports/tiktok/<ngày>.html` | Video viral trên TikTok (công thức đã thắng của kênh Việt) |
| `reports/youtube/<ngày>.html` | Video AI đang nổi trên YouTube (nguồn lấy chủ đề) |
| `reports/reddit/<ngày>.html` | Bài đang được bàn nhiều trong các subreddit về AI (nguồn lấy chủ đề và câu hỏi thật của người dùng; tuỳ chọn) |

Bạn chỉ cần trò chuyện với Claude bằng tiếng Việt. Máy làm phần số (thu thập, chấm điểm), Claude làm phần chữ (chọn, giải thích, viết khung kịch bản).

## Cài đặt bằng AI Agent (khuyên dùng)

Mở Claude Code (hoặc một AI Agent chạy được lệnh trên máy bạn) và dán đoạn sau:

```text
Cài và dùng skill này cho tôi: https://github.com/slimsoftvietnam/agent-tim-chu-de-viral-tiktok
Làm đúng theo file CAI-DAT-BANG-AI-AGENT.md trong repo. Sau khi cài xong, hỏi tôi về kênh TikTok của tôi rồi quét lần đầu.
```

Agent sẽ tự: tải repo, chép skill vào thư mục skill của môi trường đang dùng (`~/.claude/skills/` hoặc `~/.codex/skills/`), chạy `setup`, hỏi bạn 3 câu về kênh, quét X, TikTok, YouTube, Reddit và xuất 5 báo cáo. Xem chi tiết trong [`CAI-DAT-BANG-AI-AGENT.md`](CAI-DAT-BANG-AI-AGENT.md).

## Cài thủ công

**Claude Code**

```powershell
git clone https://github.com/slimsoftvietnam/agent-tim-chu-de-viral-tiktok.git
Copy-Item -Recurse agent-tim-chu-de-viral-tiktok\agent-tim-chu-de-viral-tiktok $HOME\.claude\skills\
```

(macOS/Linux: `cp -r agent-tim-chu-de-viral-tiktok/agent-tim-chu-de-viral-tiktok ~/.claude/skills/`.) Rồi mở Claude Code và gõ `cài agent-tim-chu-de-viral-tiktok`.

**Claude (ứng dụng máy tính hoặc web)**: tải [`agent-tim-chu-de-viral-tiktok.skill`](https://github.com/slimsoftvietnam/agent-tim-chu-de-viral-tiktok/raw/main/agent-tim-chu-de-viral-tiktok.skill), vào Cài đặt → Skills và tải file lên, rồi gõ `cài agent-tim-chu-de-viral-tiktok`.

Máy cần Python 3.10 trở lên. Skill chỉ dùng thư viện chuẩn, không cần cài thêm gì và không cần khoá API.

## Dùng thế nào

| Bạn gõ | Skill làm |
|---|---|
| `cài agent-tim-chu-de-viral-tiktok` | Tạo thư mục làm việc, hỏi 3 câu về kênh của bạn, lập hồ sơ kênh |
| `quét viral AI hôm nay` | Quét 4 nền tảng, xuất 5 báo cáo, chọn số ý theo hồ sơ (mặc định 3, có thể đổi thành 7 hoặc số khác) |
| `mở rộng chủ đề để tạo phễu` | Dùng khán giả để chọn góc kể; trải các mảng công việc, học tập, sáng tạo, đời sống, hiểu đúng AI, nghề nghiệp và tin mới |
| `lưu báo cáo vào Notion, mỗi ý một dòng và nhóm theo ngày` | Xuất nguyên tiêu đề HTML, nội dung đầy đủ và chống trùng theo ngày/kênh/nguồn |
| `đặt lịch quét lúc 5h sáng hằng ngày và lưu Notion` | Dùng công cụ đặt lịch và Notion đã kết nối; kiểm lịch, đích lưu và kết quả đồng bộ |
| `kiểm tra kênh @tenkenh` | Đo kênh TikTok theo tiêu chí kênh mẫu |
| `quét Reddit hôm nay` / `subreddit về AI đang bàn gì` | Chỉ quét Reddit và xuất báo cáo Reddit |
| `thêm kênh TikTok …` / `thêm kênh YouTube …` / `thêm subreddit …` / `bỏ kênh …` | Chỉnh danh sách theo dõi |
| `viết kịch bản chủ đề … của kênh …` | Viết kịch bản đầy đủ theo giọng kênh |
| `tôi đang ở bước nào` | Báo trạng thái và việc nên làm tiếp |

Tài liệu có sơ đồ: mở [`agent-tim-chu-de-viral-tiktok/assets/huong-dan.html`](agent-tim-chu-de-viral-tiktok/assets/huong-dan.html) bằng trình duyệt.

## Danh sách kênh có sẵn

Danh sách mẫu đã gồm các kênh dùng trong buổi thiết lập gốc (sửa tuỳ ý trong `config/<nền tảng>/watchlist.json`):

- **X**: 191 tài khoản (hãng AI, nhà sáng tạo, báo chí, công cụ công việc và học tập).
- **TikTok**: 95 kênh; 6 nguồn đăng thưa hoặc ít bài AI trong mẫu đã chuyển sang dự bị. Kênh Việt chuyên AI: @hieuanca, @ai5phut, @deaitinh, @dangquyenhocai, @kienchoiai, @ngocthach.ai, @200lab, @caocuongvuai, @taion_aiwork, @ai.so.easy, @alan.z9, @ainativelab, @vincentvuai, @khanhvu_ai, @whatsup.ai, @duongmarketing.
- **YouTube**: 42 kênh, bổ sung nguồn về văn phòng, học tập, sáng tạo và giải thích AI cho số đông.
- **Reddit**: 31 subreddit, gồm tin và bàn luận chung (r/ChatGPT, r/OpenAI, r/ClaudeAI, r/singularity…), thực hành và công cụ (r/ChatGPTPro, r/ClaudeCode, r/PromptEngineering, r/LocalLLaMA…), sáng tạo (r/aivideo, r/midjourney, r/StableDiffusion) và subreddit về công việc, công nghệ chỉ lấy bài về AI (r/technology, r/Futurology, r/cscareerquestions…).

- **Hãng AI**: @Anthropic, @OpenAI, @GoogleDeepMind, @Google
- **Nhà sáng tạo AI quốc tế**: @mreflow, @aiexplained-official, @TheAIGRID, @matthew_berman, @WesRoth, @AllAboutAI, @aiadvantage, @NetworkChuck, @NateBJones, @GregIsenberg, @jeffsu, @nateherk, @LiamOttley, @danmartell, @atmoio, @iamAImaster, @MeticsMedia, @KevinStratvert, @ImanGadzhi, @parkerprompts, @nicksaraev
- **Kênh Việt chuyên AI**: @nhat-anh-ai, @hieuanca, @HuyDao, @dunglailaptrinh, @phandonggiang

Hai kênh ví dụ trong hồ sơ là **Ây AI Cho Người Đi Làm** (`@ayaichonguoidilam`) và **SlimAI x Think** (`@slimai.x.think`); xem [`agent-tim-chu-de-viral-tiktok/references/vi-du-ho-so-kenh.md`](agent-tim-chu-de-viral-tiktok/references/vi-du-ho-so-kenh.md). Khi dùng cho kênh của bạn, agent sẽ phỏng vấn và lập hồ sơ riêng.

## Cách hoạt động

1. **Máy thu thập và chấm điểm**: bài trong danh sách nguồn (mẫu hiện có 191 tài khoản X, 95 kênh TikTok, 42 kênh YouTube, 31 subreddit). Điểm xét quy mô, mức vượt nền của tác giả và tín hiệu tốc độ theo dữ liệu có được. **Lọc từ khóa AI** (`strict_ai`), agent vẫn kiểm lại để loại bài không trực tiếp về AI.
2. **Claude làm phần chữ**: lọc ba vòng (đáng làm không, hợp kênh nào, đóng vai gì), giải thích vì sao viral bằng số liệu, viết khung kịch bản TikTok.
3. **Bốn báo cáo nền tảng** (Reddit là tuỳ chọn) và **một báo cáo tổng hợp** (`viral.py tonghop`) chọn tối đa số ý trong `config/kenh.md`. Thiếu nguồn đạt chuẩn thì để thiếu; ý yếu cần đánh dấu theo dõi.

## Notion và lịch chạy

Agent dùng bảng Notion người dùng chọn, mỗi ý/kênh/ngày một dòng, nhóm theo ngày báo cáo. Tiêu đề `title_vi` và dấu ⭐/⏳ được giữ nguyên như HTML; bên trong có tóm tắt, bằng chứng, góc kể, hook, nhịp video, caption/hashtag và phần cần kiểm. Khóa nhập giúp chạy lại không tạo bản sao; chỉ báo lưu thành công sau khi đọc lại kiểm chứng.

`viral.py notion-payload --date YYYY-MM-DD --home <thư mục dữ liệu>` chuẩn bị file dòng từ các HTML đã hoàn tất, **chưa ghi lên Notion**. Agent dùng kết nối Notion để ghi và xác minh. Đích lưu và ID lịch nằm ở `config/notion-export.json` của từng người dùng; cấu hình mẫu để trống và chưa bật tự chạy. Xem [quy trình chi tiết](agent-tim-chu-de-viral-tiktok/references/notion-va-lich.md).

Lịch do công cụ của ứng dụng tạo, theo giờ/múi giờ người dùng chọn (ví dụ 05:00 giờ Việt Nam). Script thu thập không tự cài bộ đặt lịch. Cập nhật skill giữ dữ liệu và lịch hiện có; `setup` không ghi đè cấu hình riêng. Nguồn mới được gộp theo yêu cầu, xem [rà nguồn](agent-tim-chu-de-viral-tiktok/references/mo-rong-nguon.md).

## Nguồn dữ liệu

Mặc định dùng nguồn công khai, miễn phí, không cần đăng ký: FxTwitter cho X, trang nhúng hồ sơ công khai cho TikTok, nguồn cấp RSS công khai của kênh cho YouTube, kho lưu trữ công khai Arctic Shift cho Reddit, Hacker News cho bối cảnh. Skill không vượt lớp chống bot và không dùng API nội bộ của nền tảng.

Giới hạn: TikTok chỉ thấy các kênh trong danh sách theo dõi và chỉ có lượt xem; YouTube chỉ thấy 15 video mới nhất mỗi kênh và dùng phần chữ để nhận diện chủ đề. Reddit không được gọi trực tiếp (các địa chỉ không đăng nhập của Reddit đã đóng); số liệu đến từ kho lưu trữ nên chậm hơn, bài dưới 36 giờ có điểm upvote thấp hơn số thật, và Reddit không có lượt xem. X có thể không trả kết quả tìm kiếm nên cần báo đúng phạm vi đọc được. Mức vượt nền X thường dựa trên tương tác có trọng số, khác mức vượt lượt xem TikTok/YouTube; số xem/giờ trung bình không tự chứng minh đang tăng tốc. Không đoán cảnh hay kết quả demo chưa xem. Có thể bật thêm nguồn trả phí (twitterapi.io, Apify) bằng biến môi trường, xem `agent-tim-chu-de-viral-tiktok/references/nguon-du-phong.md` (hai nguồn này chưa kiểm thử với key thật).

## Cấu trúc

```
agent-tim-chu-de-viral-tiktok/
├── README.md
├── CAI-DAT-BANG-AI-AGENT.md        Hướng dẫn cho AI Agent: cài và tái hiện buổi làm việc
├── agent-tim-chu-de-viral-tiktok.skill                      Bản đóng gói để tải vào Claude (file zip)
└── agent-tim-chu-de-viral-tiktok/                          Thư mục skill (chép vào ~/.claude/skills/)
    ├── SKILL.md                       Quy trình và nguyên tắc
    ├── scripts/                       Bộ máy thu thập, chấm điểm, xuất báo cáo (Python, thư viện chuẩn)
    │   └── platforms/{x,tiktok,youtube,reddit}/
    ├── assets/config-mau/             Hồ sơ kênh mẫu, danh sách kênh theo dõi, ngưỡng chấm điểm
    ├── assets/huong-dan.html          Tài liệu hướng dẫn có sơ đồ
    └── references/                    Thiết lập, cách đọc tín hiệu từng nền tảng, công thức điểm, ví dụ hồ sơ kênh
```

Dữ liệu của bạn (hồ sơ kênh, kết quả quét, báo cáo) nằm trong thư mục làm việc riêng `viral-ai-data/`, tách khỏi skill, nên cập nhật skill không mất dữ liệu.

## Lưu ý

- Số liệu trong báo cáo luôn lấy từ lần quét của ngày đó, không do AI ước lượng.
- Khi dùng video hay hình của người khác, hãy ghi nguồn và thêm phần bình luận của riêng bạn thay vì đăng lại nguyên bản.
- Bài về tin gọi vốn, chính trị, đời tư, lời hứa kiếm tiền nhanh và bài không nói về AI bị loại (xem mục "Tránh" trong `kenh.md`).
