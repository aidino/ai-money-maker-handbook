# Thiết kế dự án: Dịch toàn bộ `ai-money-maker-handbook` sang tiếng Việt dễ hiểu

- **Ngày tạo:** 2026-12-10
- **Quy mô dự án:** Dự án hoàn chỉnh (516 file nội dung tiếng Trung hiện tại, ~1,05 triệu ký tự, triển khai cuốn chiếu theo nhịp đọc 3 chương/lần kèm vòng phản hồi liên tục và sẵn sàng đồng bộ cập nhật từ repo gốc về sau)
- **Trạng thái:** Đã qua kiểm tra độc lập (builder check) — sẵn sàng chờ chủ repo phê duyệt

---

## 1. Mục đích & Lý do (Intent & Why)

Người dùng là một kỹ sư công nghệ Việt Nam đã fork repo `ai-money-maker-handbook` về tài khoản GitHub cá nhân (`aidino/ai-money-maker-handbook`) để đọc lần lượt từng chương, học tư duy kinh doanh và các mô hình kiếm tiền thực chiến.

Mục tiêu của dự án là dịch toàn bộ phần nội dung tiếng Trung của repo sang **tiếng Việt tự nhiên, sắc gọn, dễ hiểu**, đồng thời thiết kế quy trình dịch **khớp đúng nhịp đọc cá nhân**: dịch theo **batch 3 chương/lần** đúng theo thứ tự đọc tuần tự. Sau mỗi batch 3 chương, người đọc xem trực tiếp và góp ý (nếu có); các góp ý đó được lưu bền vững thành quy chuẩn sống để mọi batch tiếp theo ngày càng chuẩn gu và nhất quán xuyên suốt toàn bộ kho tài liệu.

---

## 2. Mục tiêu, Ngoài phạm vi & Phản mục tiêu

### Mục tiêu (Goals)
1. Dịch trọn vẹn toàn bộ **516 file nội dung tiếng Trung** hiện có sang tiếng Việt vào thư mục `vi/` song song, **giữ nguyên 100% file nội dung tiếng Trung gốc không chỉnh sửa** để dễ đối chiếu và không gây xung đột git khi đồng bộ từ repo gốc `XiaomingX/ai-money-maker-handbook` về sau.
2. Đảm bảo văn phong tự nhiên, trực diện, phù hợp với kỹ sư công nghệ Việt Nam:
   - Giữ nguyên thuật ngữ tech/startup tiếng Anh quen thuộc (API, CLI, SaaS, MVP, PMF, ROI, LTV/CAC, Agent, Prompt…).
   - Dịch thoát ý các thành ngữ và tiếng lóng kinh doanh tiếng Trung (ví dụ: *công vực/tư vực*, *bán xẻng*, *quét phố*, *chênh lệch thông tin*…) thay vì dịch cứng từng chữ Hán-Việt.
3. Bảo toàn trung thực bối cảnh, logic và số liệu gốc của tác giả; chỉ bổ sung **chú thích ngắn** cho các nền tảng/khái niệm đặc thù Trung Quốc và **mức quy đổi VND ước lượng** cạnh các mốc tài chính chính.
4. Tự động tạo và cập nhật **Mục lục tiếng Việt đầy đủ** cùng trạng thái tiến độ **đã dịch / đã đọc & duyệt**, đảm bảo không có liên kết nội bộ bị gãy.
5. Vận hành chặt chẽ theo chu trình **batch 3 chương/lần theo đúng thứ tự đọc**, lưu trạng thái bền vững trên đĩa (kèm mã hash file nguồn) để không bao giờ quên batch đang chờ góp ý giữa các phiên và tự động phát hiện file mới/bị sửa khi chủ repo sync từ `XiaomingX` sau này.
6. Có bước **kiểm tra chất lượng tự động (QA script)** sau mỗi batch trước khi bàn giao người đọc và push lên repo cá nhân.
7. Dọn bỏ GitHub Actions cron job hiện tại (`.github/workflows/task.yml`) để chấm dứt các commit tự động cập nhật `DATA_UPDATE.md` hàng ngày trên `main`.

### Ngoài phạm vi (Non-goals)
- Không dịch hoặc chỉnh sửa các file không phải nội dung tiếng Trung chính: `LICENSE`, `DATA_UPDATE.md`, `程序员的副业赚钱宝典/mystyle.css`, `README_en.md`, `README_jp.md`, `README_kr.md`, `CLAUDE.md`.
- Không chỉnh sửa `README.md` gốc tiếng Trung hay bất kỳ file nào trong hai thư mục tiếng Trung gốc.
- Không tự động cấu hình upstream sync/cron — chủ repo sẽ tự chủ động sync và yêu cầu merge/dịch từ repo chính `XiaomingX` khi cần.
- Không viết thêm phân tích chiến lược hay tự chế mục "Gợi ý áp dụng tại Việt Nam" nằm ngoài nội dung sách gốc.
- Không Việt hóa đổi tên nền tảng gốc trong thân bài (không đổi WeChat → Zalo hay Douyin → TikTok làm sai lệch bối cảnh thực tế của case study).
- Không xây dựng ứng dụng web, static site (Docusaurus/MkDocs) hay bộ xuất PDF/EPUB; đầu ra là GitHub-Flavored Markdown chuẩn, đọc trực tiếp trên GitHub, VS Code hoặc Obsidian.

### Phản mục tiêu (Anti-goals)
Những dấu hiệu coi là thất bại dù vẫn dịch đủ số lượng file:
- **Văn phong dịch máy / Hán-Việt nặng nề** khiến người Việt đọc thấy gượng gạo hoặc tối nghĩa.
- **Lệch số liệu hoặc rơi mất nội dung** (nhầm đơn vị `万` = 10.000 thành 1.000, mất dòng bảng, bỏ sót mục "Tránh bẫy" hoặc "Mô phỏng thực chiến").
- **Bỏ ngoài tai góp ý cũ:** Lặp lại lỗi giọng văn/thuật ngữ mà người đọc đã góp ý ở các batch trước.
- **Dịch vượt nhịp:** Tự ý dịch vượt quá 3 chương khi batch hiện tại vẫn đang ở trạng thái chờ người đọc xem và góp ý.
- **Sót chữ Hán không chủ đích** trong bản dịch tiếng Việt hoặc tạo link gãy trong mục lục.
- **Sửa đè vào file tiếng Trung gốc** gây xung đột khi chủ repo merge cập nhật từ `XiaomingX` sau này.

---

## 3. Hiện trạng Repo & Các ràng buộc kỹ thuật

Kết quả khảo sát thực tế trên toàn bộ repo tại ngày 2026-12-10:

| Thành phần nguồn | Số file | Quy mô ký tự / dòng | Đặc điểm định dạng |
|---|---:|---:|---|
| `README.md` | 1 | ~9.581 byte / 124 dòng | Tổng quan repo; có 4 link tương đối sang `ch0443`–`ch0446` và 31 link ngoài (CSDN/Juejin) |
| `程序员的副业赚钱宝典/ch*.md` | 444 | ~1.004.242 ký tự / ~30.179 dòng | `ch0001.md`–`ch0448.md`, **khuyết 4 số**: `ch0012`, `ch0013`, `ch0044`, `ch0135`. Độ dài 1.102–7.577 chữ/chương (320 chương <2.000 chữ; 73 chương 2.000–4.000 chữ; 51 chương 4.000–7.577 chữ). 21 file có bảng Markdown |
| `创业者早期的烦恼树洞/ch*.md` | 70 | ~41.384 ký tự / ~1.347 dòng | `ch0001.md`–`ch0070.md`, đủ liên tiếp không khuyết; dạng hỏi-đáp ngắn 461–1.200 chữ/bài, mở đầu bằng `标题：\n...` |
| `创业者早期的烦恼树洞/README.md` | 1 | ~2.317 ký tự / 91 dòng | Danh mục tài nguyên khởi nghiệp (`awesome-startup`), có 28 link ngoài |
| **Tổng mục tiêu dịch hiện tại** | **516** | **~1,05 triệu ký tự / ~31.700 dòng** | **0 file lỗi UTF-8, 0 file rỗng, 0 thẻ HTML, 0 ảnh nhúng** |

Các ràng buộc quan trọng khác:
- **123 file gốc không mở đầu bằng heading `# `** (chủ yếu các chương đầu dạng tiêu đề thuần và toàn bộ 70 bài hỏi-đáp dạng `标题：`).
- **402 file chứa đơn vị tiền tệ Trung Quốc (`¥`/元/万)** và **38 file chứa USD**.
- **Không phụ thuộc LLM API key trả phí bên ngoài:** Toàn bộ việc dịch chạy trực tiếp trong phiên Antigravity hiện tại; công cụ hỗ trợ trong `scripts/` chỉ dùng Python 3 standard library.
- **Git & Remote:** `origin` trỏ tới repo cá nhân `git@github.com:aidino/ai-money-maker-handbook.git`. `.github/workflows/task.yml` sẽ được **xóa trong Batch 0** theo quyết định của chủ repo để dừng các commit bot hàng ngày.

---

## 4. Các hướng tiếp cận đã cân nhắc (Approaches)

Trước khi chốt thiết kế, 3 hướng triển khai thực tế đã được so sánh (đã loại bỏ dịch máy thuần túy kiểu Google Translate/DeepL vì phá hỏng tiếng lóng kinh doanh và định dạng Markdown):

1. **Hướng A — Dịch ngay trong Antigravity chia đợt + bảng thuật ngữ + script QA tự động:** Không cần API key ngoài, kiểm soát giọng văn tốt, theo dõi trạng thái bền vững trên đĩa, chạy qua nhiều đợt.
2. **Hướng B — CLI Python gọi thẳng LLM API ngoài (Gemini/Claude/OpenAI) có checkpoint & retry:** Nhanh nhất (~15–30 phút cho cả 516 file) và tái sử dụng bằng 1 lệnh, nhưng yêu cầu API key riêng và phát sinh chi phí token trực tiếp (~1,5M input + ~2,5M output token).
3. **Hướng C — Dịch mục lục tiêu đề toàn bộ 516 chương trước → dịch chọn lọc theo nhóm chủ đề ưu tiên trước:** Có bản đồ tổng thể nhanh và học ngay phần tinh hoa, nhưng không theo mạch đọc tuần tự trọn bộ.

### Hướng được chọn
Người dùng chọn **Hướng A tùy biến theo nhịp đọc tương tác**:
- **Thứ tự dịch = đúng thứ tự đọc lần lượt từng chương.**
- **Kích thước mỗi đợt = đúng 3 chương/batch.**
- **Vòng góp ý sau mỗi batch:** Người dùng đọc 3 chương vừa dịch, góp ý (nếu có) để điều chỉnh quy chuẩn trước khi dịch tiếp 3 chương kế tiếp.
- **Xóa `.github/workflows/task.yml` và push thẳng lên repo Git cá nhân (`origin/main`)**; chủ repo sẽ chủ động sync source từ `XiaomingX` và yêu cầu merge/dịch bổ sung về sau.

---

## 5. Thiết kế chi tiết

### 5.1. Cấu trúc thư mục `vi/` song song & điểm vào tiếng Việt

Giữ nguyên 100% các thư mục và file tiếng Trung gốc (không sửa cả `README.md` gốc — *quyết định của người thiết kế để giữ trọn vẹn không xung đột khi merge upstream*); tạo `README_vi.md` ở thư mục gốc theo đúng quy ước sẵn có của `README_en.md`, `README_jp.md`, `README_kr.md`:

```text
.
├── README.md                              # Giữ nguyên 100% bản gốc tiếng Trung (không chỉnh sửa)
├── README_vi.md                           # Điểm vào tiếng Việt ở gốc repo (mirror README_en/jp/kr.md), dẫn thẳng sang vi/README.md (quyết định của người thiết kế)
├── 程序员的副业赚钱宝典/                    # Giữ nguyên 100% bản gốc tiếng Trung
├── 创业者早期的烦恼树洞/                    # Giữ nguyên 100% bản gốc tiếng Trung
├── scripts/                               # Bộ công cụ Python stdlib phục vụ vận hành, QA & đồng bộ về sau
│   ├── progress.py                        # Quản lý trạng thái đọc/dịch, hash file nguồn & chọn đúng 3 file kế tiếp
│   ├── validate_vi.py                     # Kiểm tra tự động chất lượng bản dịch & định dạng
│   └── build_toc.py                       # Tự động sinh/cập nhật mục lục tiếng Việt không link gãy
└── vi/
    ├── README.md                          # Bản dịch README gốc + bảng tiến độ dịch/đọc + link vào 2 bộ sách
    ├── STYLE_GUIDE.md                     # Quy chuẩn giọng văn, định dạng, quy đổi tiền tệ + nhật ký góp ý
    ├── GLOSSARY.md                        # Bảng thuật ngữ tech/kinh doanh & chú thích nền tảng Trung Quốc
    ├── progress.json                      # Tệp trạng thái bền vững (trạng thái từng chương + SHA-256 file nguồn) (quyết định của người thiết kế)
    ├── cam-nang-kiem-tien-lap-trinh-vien/ # Bản dịch 程序员的副业赚钱宝典
    │   ├── README.md                      # Mục lục các chương đã dịch (tự cập nhật sau mỗi batch)
    │   └── ch0001.md ... ch0448.md        # Giữ nguyên mã tên file ch####.md để đối chiếu 1-1 với bản gốc
    └── goc-tam-su-founder/                # Bản dịch 创业者早期的烦恼树洞
        ├── README.md                      # Bản dịch awesome-startup + Mục lục các bài hỏi-đáp đã dịch
        └── ch0001.md ... ch0070.md        # Giữ nguyên mã tên file ch####.md để đối chiếu 1-1 với bản gốc
```

**Lý do giữ nguyên mã file `ch####.md`:** Đối chiếu 1-1 ngay lập tức với file gốc tiếng Trung; tự động hóa kiểm tra tiến độ/hash/QA cực gọn; không gặp lỗi đường dẫn dài hoặc dấu tiếng Việt trên mọi hệ điều hành.

### 5.2. Thứ tự triển khai & thứ tự đọc tuần tự

- **Đợt khởi động (Batch 0 — Thiết lập nền móng, chưa dịch chương sách):**
  1. Xóa `.github/workflows/task.yml` (và thư mục `.github/workflows/` nếu trống).
  2. Tạo `vi/STYLE_GUIDE.md`, `vi/GLOSSARY.md` (bản khởi đầu), bộ 3 script trong `scripts/` kèm unit test, và khởi tạo `vi/progress.json`.
  3. Dịch `README.md` gốc sang `vi/README.md` (với 4 link chương `ch0443`–`ch0446` trong README gốc, hiển thị dạng ghi chú *"chưa dịch — sẽ bật link khi dịch tới"* để không có link gãy) và tạo `README_vi.md` ở gốc repo dẫn vào `vi/README.md`.
  4. Chạy kiểm tra tự động (`validate_vi.py`, `build_toc.py`, unit tests), commit và push Batch 0 lên `origin/main`.
- **Thứ tự đọc tuần tự các batch 3 chương *(đề xuất mặc định của người thiết kế — người dùng có thể đảo ngược nếu muốn)*:**
  1. **Phần 1 — Bộ `cam-nang-kiem-tien-lap-trinh-vien/`** (`程序员的副业赚钱宝典`, 444 chương): dịch lần lượt từ `ch0001.md` đến `ch0448.md` theo từng batch 3 chương (`ch0001–ch0003`, `ch0004–ch0006`, …; tự động bỏ qua 4 số khuyết `ch0012`, `ch0013`, `ch0044`, `ch0135`). Tổng 148 batch.
  2. **Phần 2 — Bộ `goc-tam-su-founder/`** (`创业者早期的烦恼树洞`, `README.md` + 70 bài hỏi-đáp): dịch `README.md` (`awesome-startup`) ghép cùng 2 bài đầu (hoặc thành bước mở đầu Phần 2) rồi lần lượt `ch0001.md` đến `ch0070.md` theo batch 3 bài. Tổng 24 batch.
  - Bất kỳ lúc nào trong quá trình đọc, người dùng đều có thể yêu cầu tạm chuyển sang 3 bài ở bộ kia (`progress.py --book founder --next 3`).

### 5.3. Quản lý trạng thái bền vững & hỗ trợ đồng bộ upstream về sau *(quyết định của người thiết kế)*

Tệp `vi/progress.json` lưu trạng thái của từng file nguồn đã biết (tự đối chiếu với cây thư mục thực tế mỗi khi chạy `progress.py`):

- **4 trạng thái mỗi file:**
  - `pending`: file nguồn tồn tại, chưa có bản dịch tiếng Việt.
  - `awaiting_review`: đã dịch xong, qua QA, đang chờ người dùng đọc và góp ý.
  - `approved`: người dùng đã đọc xong / xác nhận đi tiếp sang batch sau.
  - `outdated`: đã từng dịch nhưng mã **SHA-256 của file nguồn tiếng Trung đã thay đổi** sau một lần chủ repo sync/merge từ `XiaomingX`.
- **Cơ chế bảo vệ nhịp 3 chương xuyên phiên:**
  - Nếu đang có file ở trạng thái `awaiting_review`, lệnh `progress.py --next 3` sẽ **từ chối cấp batch mới** và nhắc rõ các chương đang chờ đọc/duyệt (trừ khi người dùng xác nhận chuyển tiếp, lúc đó chạy `progress.py --approve-current` rồi mới lấy batch tiếp theo).
- **Cơ chế khi chủ repo sync từ `XiaomingX` sau này:**
  - Khi chủ repo merge cập nhật từ repo chính `XiaomingX` và chạy `progress.py --scan`, công cụ tự động:
    1. Phát hiện mọi chương mới được thêm vào hai thư mục nguồn → xếp vào `pending`.
    2. So sánh SHA-256 của tất cả chương đã dịch → gắn cờ `outdated` cho những chương bị tác giả gốc chỉnh sửa nội dung, liệt kê rõ để chủ repo chọn dịch cập nhật lại.

### 5.4. Quy chuẩn dịch thuật & định dạng (Lựa chọn 1)

1. **Độ trung thực nội dung:**
   - Dịch đầy đủ 100% ý, ví dụ, bảng biểu, số liệu, mục cảnh báo rủi ro và case mô phỏng thực chiến của bài gốc; không cắt bớt, không bịa thêm mục phân tích ngoài sách.
2. **Giọng văn (Tone & Voice):**
   - Thẳng thắn, sắc gọn, thực tế, giống cách một kỹ sư giàu kinh nghiệm / tech founder Việt Nam chia sẻ bài học kiếm tiền cho đồng nghiệp.
   - Tránh lối viết dịch máy và Hán-Việt nặng nề; ưu tiên câu gọn rõ nghĩa, động từ trực diện, ngôi xưng tự nhiên ("bạn", "chúng ta").
3. **Thuật ngữ & Nền tảng Trung Quốc:**
   - Giữ nguyên thuật ngữ tech/startup tiếng Anh phổ thông (API, SaaS, MVP, PMF, ROI, CAC, LTV, ARR, MRR, CTR, ROAS, KPI, OKR, CLI, Agent, Prompt, SEO, ERP, CRM, B2B, B2C…).
   - Với các nền tảng, quy định hoặc khái niệm đặc thù Trung Quốc (WeChat Mini Program, Douyin, Xiaohongshu, Xianyu, Baidu, Juejin, V2EX, 1688, giấy phép ICP, "nhị thanh"/giữ hộ dòng tiền, lưu lượng công vực/tư vực…): dùng thống nhất theo `vi/GLOSSARY.md` và **chú thích ngắn gọn trong ngoặc** khi xuất hiện trong chương mà người đọc có thể chưa quen (ví dụ: *Xianyu (chợ đồ cũ lớn nhất Trung Quốc, giống Chợ Tốt)*), không lặp lại dài dòng nhiều lần trong cùng một chương.
4. **Con số & Quy đổi tiền tệ *(tỷ giá tham khảo là quyết định của người thiết kế)*:**
   - Kiểm tra kỹ đơn vị tiếng Trung: `万` = 10.000, `亿` = 100.000.000.
   - Giữ nguyên con số và đơn vị gốc (`¥` hoặc `$`). Với các mốc giá bán, chi phí khởi đầu, doanh thu, lợi nhuận chính, ghi kèm ước lượng VND gọn bên cạnh theo tỷ giá tham khảo cố định (`1 ¥ ≈ 3.500 VND`, `1 $ ≈ 25.500 VND`, ghi rõ trong `vi/README.md` và `vi/GLOSSARY.md`), làm tròn đẹp dễ đọc (ví dụ `¥299 (~1 triệu VND)`, `¥10.000 (~35 triệu VND)`). Không quy đổi lặp lại cho con số lặt vặt hoặc tỉ lệ phần trăm.
5. **Chuẩn hóa Markdown:**
   - Mọi chương trong `cam-nang-kiem-tien-lap-trinh-vien/` mở đầu bằng H1 thống nhất: `# Chương 0001: <Tiêu đề tiếng Việt>` (bỏ rác đuôi tên file kiểu `(ch204.md)` nếu có trong bản gốc).
   - Mọi bài trong `goc-tam-su-founder/` chuẩn hóa từ dạng `标题：/ 网友投稿：/ 回复：` sang cấu trúc Markdown sạch:
     ```markdown
     # Bài 01: <Tiêu đề câu hỏi>

     ## Câu hỏi
     ...

     ## Trả lời
     ...
     ```
   - Giữ nguyên cấu trúc cấp mục con (`##`, `###`), danh sách, bảng biểu, trích dẫn và emoji tiêu đề mục (💰, 📈, ⚠️…) từ bản gốc.

### 5.5. Quy trình vận hành từng Batch 3 chương, Vòng phản hồi & Git

Mỗi vòng làm việc (1 batch) diễn ra theo đúng 6 bước cố định:

1. **Nạp ngữ cảnh & chọn batch:** Đọc `vi/STYLE_GUIDE.md` và `vi/GLOSSARY.md`; chạy `python3 scripts/progress.py --next 3` để kiểm tra không còn batch chưa duyệt và lấy chính xác 3 file nguồn kế tiếp.
2. **Dịch 3 chương:** Đọc kỹ nguyên văn từng chương, đối chiếu `vi/GLOSSARY.md` và `vi/STYLE_GUIDE.md`, viết bản dịch vào đường dẫn tương ứng trong `vi/`.
3. **Kiểm tra chất lượng tự động (QA Gate):** Chạy `python3 scripts/validate_vi.py <3_files_moi_dich>` kiểm tra:
   - File tồn tại, UTF-8 hợp lệ, mở đầu bằng H1 chuẩn.
   - Không còn sót ký tự Hán ngoài ngoại lệ có chủ đích (nếu có).
   - Bảo toàn bảng Markdown, số lượng heading lớn và URL ngoài so với bản gốc; cảnh báo nếu tỷ lệ độ dài bất thường (dấu hiệu dịch thiếu/cắt đoạn).
   - Không có link nội bộ gãy.
   - Nếu QA báo lỗi → sửa ngay và chạy lại cho tới khi xanh 100%.
4. **Cập nhật trạng thái, Mục lục & Push lên repo cá nhân *(quyết định của người thiết kế về nhịp commit/push)*:**
   - Đánh dấu 3 chương mới là `awaiting_review` kèm SHA-256 file nguồn trong `vi/progress.json`.
   - Chạy `python3 scripts/build_toc.py` cập nhật mục lục và bảng tiến độ (hiển thị rõ số chương đã dịch & đã duyệt) trong `vi/<bo-sach>/README.md` và `vi/README.md`.
   - Commit gọn trên `main` (ví dụ `vi: translate ch0001-ch0003`) và **push lên `origin/main`** để người dùng có thể đọc trực tiếp ngay trên GitHub hoặc máy cục bộ.
5. **Bàn giao cho người đọc & DỪNG CHỜ:** Gửi phản hồi gọn gồm:
   - Link mở thẳng 3 file vừa dịch.
   - Tóm tắt 1 dòng chủ đề từng chương.
   - Thuật ngữ mới bổ sung vào `vi/GLOSSARY.md` (nếu có).
   - Tiến độ hiện tại và mời người đọc xem & góp ý trước khi đi tiếp.
6. **Xử lý phản hồi (Feedback Loop):**
   - Nếu người đọc có góp ý (giọng văn, thuật ngữ, mật độ chú thích, cách quy đổi tiền tệ…): chỉnh sửa lại ngay 3 chương vừa đọc (nếu cần), **đồng thời** ghi quy tắc mới vào `vi/STYLE_GUIDE.md` / `vi/GLOSSARY.md` (kèm mục *Nhật ký điều chỉnh*), chạy lại `validate_vi.py` + `build_toc.py`, rồi commit & push bản chỉnh sửa lên `origin/main`.
   - Khi người đọc xác nhận đọc xong / bảo "tiếp": đánh dấu 3 chương vừa rồi thành `approved` trong `vi/progress.json` và chuyển sang bước 1 cho 3 chương kế tiếp.

---

## 6. Phần để ngỏ cho người lập kế hoạch & triển khai (What's left to the builder)

- Thiết kế chi tiết tham số CLI, cấu trúc schema JSON của `vi/progress.json`, mã nguồn và bộ kiểm thử đơn vị (unittest) cho 3 script Python trong `scripts/` (`progress.py`, `validate_vi.py`, `build_toc.py`).
- Ngưỡng kiểm tra chi tiết trong `validate_vi.py` (dải Unicode CJK cần chặn, cú pháp ngoại lệ nếu thật sự cần dẫn chữ Hán, tỷ lệ độ dài cảnh báo thiếu đoạn, quy tắc so khớp bảng và URL).
- Chiến lược dịch nội bộ cho mỗi batch 3 chương (dịch trực tiếp tuần tự trong phiên chính cho các chương ngắn hay gọi 3 subagent song song khi gặp chương dài 4.000–7.500 chữ).
- Bộ từ vựng khởi tạo ban đầu cho `vi/GLOSSARY.md` (có thể trích thống kê tần suất từ khóa thực tế trên 516 file gốc để chọn ra ~40–60 thuật ngữ & nền tảng xuất hiện nhiều nhất ngay từ Batch 0).
- Cách hiển thị bảng/thanh tiến độ trong `vi/README.md` sao cho rõ ràng, sạch đẹp trên cả GitHub lẫn editor cục bộ.
