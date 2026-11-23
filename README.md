# Agent tìm chủ đề viral cho TikTok

AI Agent (Claude) mỗi ngày quét bài và video về AI đang viral trên **X, TikTok và YouTube**, lọc ra chủ đề hợp với từng kênh TikTok của bạn, và trả về **4 báo cáo HTML**:

| Báo cáo | Nội dung |
|---|---|
| `reports/tong-hop/<ngày>.html` | **Bản tổng hợp**: mỗi kênh của bạn nên làm đúng 3 chủ đề nào, vì sao, hook, điều cần kiểm trước |
| `reports/x/<ngày>.html` | Bài viral trên X, kèm kịch bản TikTok gợi ý |
| `reports/tiktok/<ngày>.html` | Video viral trên TikTok (công thức đã thắng của kênh Việt) |
| `reports/youtube/<ngày>.html` | Video AI đang nổi trên YouTube (nguồn lấy chủ đề) |

Bạn chỉ cần trò chuyện với Claude bằng tiếng Việt. Máy làm phần số (thu thập, chấm điểm), Claude làm phần chữ (chọn, giải thích, viết khung kịch bản).

## Cài đặt bằng AI Agent (khuyên dùng)

Mở Claude Code (hoặc một AI Agent chạy được lệnh trên máy bạn) và dán đoạn sau:

```text
Cài và dùng skill này cho tôi: https://github.com/slimsoftvietnam/agent-tim-chu-de-viral-tiktok
Làm đúng theo file CAI-DAT-BANG-AI-AGENT.md trong repo. Sau khi cài xong, hỏi tôi về kênh TikTok của tôi rồi quét lần đầu.
```

Agent sẽ tự: tải repo, chép skill vào `~/.claude/skills/`, chạy `setup`, hỏi bạn 3 câu về kênh, quét X, TikTok, YouTube và xuất 4 báo cáo. Xem chi tiết trong [`CAI-DAT-BANG-AI-AGENT.md`](CAI-DAT-BANG-AI-AGENT.md).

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
| `quét viral AI hôm nay` | Quét 3 nền tảng, xuất 4 báo cáo, nói kênh nào nên làm 3 chủ đề nào |
| `kiểm tra kênh @tenkenh` | Đo kênh TikTok theo tiêu chí kênh mẫu |
| `thêm kênh TikTok …` / `thêm kênh YouTube …` / `bỏ kênh …` | Chỉnh danh sách theo dõi |
| `viết kịch bản chủ đề … của kênh …` | Viết kịch bản đầy đủ theo giọng kênh |
| `tôi đang ở bước nào` | Báo trạng thái và việc nên làm tiếp |

Tài liệu có sơ đồ: mở [`agent-tim-chu-de-viral-tiktok/assets/huong-dan.html`](agent-tim-chu-de-viral-tiktok/assets/huong-dan.html) bằng trình duyệt.

## Danh sách kênh có sẵn

Danh sách mẫu đã gồm các kênh dùng trong buổi thiết lập gốc (sửa tuỳ ý trong `config/<nền tảng>/watchlist.json`):

- **X**: 186 tài khoản (hãng AI, nhà sáng tạo, báo chí, người trong ngành).
- **TikTok**: 101 kênh. Kênh Việt chuyên AI: @hieuanca, @ai5phut, @deaitinh, @dangquyenhocai, @kienchoiai, @ngocthach.ai, @200lab, @caocuongvuai, @taion_aiwork, @ai.so.easy, @alan.z9, @ainativelab, @vincentvuai, @khanhvu_ai, @whatsup.ai, @duongmarketing.
- **YouTube**: 30 kênh.

- **Hãng AI**: @Anthropic, @OpenAI, @GoogleDeepMind, @Google
- **Nhà sáng tạo AI quốc tế**: @mreflow, @aiexplained-official, @TheAIGRID, @matthew_berman, @WesRoth, @AllAboutAI, @aiadvantage, @NetworkChuck, @NateBJones, @GregIsenberg, @jeffsu, @nateherk, @LiamOttley, @danmartell, @atmoio, @iamAImaster, @MeticsMedia, @KevinStratvert, @ImanGadzhi, @parkerprompts, @nicksaraev
- **Kênh Việt chuyên AI**: @nhat-anh-ai, @hieuanca, @HuyDao, @dunglailaptrinh, @phandonggiang

Hai kênh ví dụ trong hồ sơ là **Ây AI Cho Người Đi Làm** (`@ayaichonguoidilam`) và **SlimAI x Think** (`@slimai.x.think`); xem [`agent-tim-chu-de-viral-tiktok/references/vi-du-ho-so-kenh.md`](agent-tim-chu-de-viral-tiktok/references/vi-du-ho-so-kenh.md). Khi dùng cho kênh của bạn, agent sẽ phỏng vấn và lập hồ sơ riêng.

## Cách hoạt động

1. **Máy thu thập và chấm điểm**: bài của khoảng 186 tài khoản X, 101 kênh TikTok và 30 kênh YouTube. Điểm dựa trên quy mô, mức vượt mức thường của chính tác giả, tốc độ tăng. **Chỉ giữ bài nói trực tiếp về AI** (`strict_ai`).
2. **Claude làm phần chữ**: lọc ba vòng (đáng làm không, hợp kênh nào, đóng vai gì), giải thích vì sao viral bằng số liệu, viết khung kịch bản TikTok.
3. **Ba báo cáo nền tảng** (gọn, bấm thẳng tới bài gốc) và **một báo cáo tổng hợp** chọn đúng 3 chủ đề cho mỗi kênh (`viral.py tonghop`).

## Nguồn dữ liệu

Mặc định dùng nguồn công khai, miễn phí, không cần đăng ký: FxTwitter cho X, trang nhúng hồ sơ công khai cho TikTok, nguồn cấp RSS công khai của kênh cho YouTube, Hacker News cho bối cảnh. Skill không vượt lớp chống bot và không dùng API nội bộ của nền tảng.

Giới hạn: TikTok chỉ thấy các kênh trong danh sách theo dõi và chỉ có lượt xem; YouTube chỉ thấy 15 video mới nhất mỗi kênh và nhận diện chủ đề AI qua tiêu đề và hashtag. Có thể bật thêm nguồn trả phí (twitterapi.io, Apify) bằng biến môi trường, xem `agent-tim-chu-de-viral-tiktok/references/nguon-du-phong.md` (hai nguồn này chưa kiểm thử với key thật).

## Cấu trúc

```
agent-tim-chu-de-viral-tiktok/
├── README.md
├── CAI-DAT-BANG-AI-AGENT.md        Hướng dẫn cho AI Agent: cài và tái hiện buổi làm việc
├── agent-tim-chu-de-viral-tiktok.skill                      Bản đóng gói để tải vào Claude (file zip)
└── agent-tim-chu-de-viral-tiktok/                          Thư mục skill (chép vào ~/.claude/skills/)
    ├── SKILL.md                       Quy trình và nguyên tắc
    ├── scripts/                       Bộ máy thu thập, chấm điểm, xuất báo cáo (Python, thư viện chuẩn)
    │   └── platforms/{x,tiktok,youtube}/
    ├── assets/config-mau/             Hồ sơ kênh mẫu, danh sách kênh theo dõi, ngưỡng chấm điểm
    ├── assets/huong-dan.html          Tài liệu hướng dẫn có sơ đồ
    └── references/                    Thiết lập, cách đọc tín hiệu từng nền tảng, công thức điểm, ví dụ hồ sơ kênh
```

Dữ liệu của bạn (hồ sơ kênh, kết quả quét, báo cáo) nằm trong thư mục làm việc riêng `viral-ai-data/`, tách khỏi skill, nên cập nhật skill không mất dữ liệu.

## Lưu ý

- Số liệu trong báo cáo luôn lấy từ lần quét của ngày đó, không do AI ước lượng.
- Khi dùng video hay hình của người khác, hãy ghi nguồn và thêm phần bình luận của riêng bạn thay vì đăng lại nguyên bản.
- Bài về tin gọi vốn, chính trị, đời tư, lời hứa kiếm tiền nhanh và bài không nói về AI bị loại (xem mục "Tránh" trong `kenh.md`).
