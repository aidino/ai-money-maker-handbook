# Quy chuẩn dịch thuật & Quy trình vận hành (`vi/`)

Tài liệu này là nguồn chuẩn duy nhất cho mọi đợt dịch tiếng Việt trong kho `ai-money-maker-handbook`. Mọi góp ý của người đọc sau từng batch 3 chương sẽ được ghi bổ sung ngay vào mục **Nhật ký điều chỉnh** bên dưới để mọi phiên làm việc sau tự động áp dụng đồng nhất.

---

## 1. Người đọc & Giọng văn

- **Đối tượng đọc:** Kỹ sư công nghệ Việt Nam đọc lần lượt từng chương để học tư duy kinh doanh và các mô hình kiếm tiền thực chiến.
- **Giọng văn:** Thẳng thắn, sắc gọn, thực tế, giống cách một kỹ sư giàu kinh nghiệm hoặc tech founder Việt Nam chia sẻ bài học kiếm tiền với đồng nghiệp.
- **Nguyên tắc diễn đạt:**
  - Ưu tiên câu ngắn, động từ trực diện, ngôi xưng tự nhiên (**bạn**, **chúng ta**).
  - Tránh lối dịch máy và Hán-Việt nặng nề (ví dụ: không viết *"tiến hành biến hiện"* → viết *"kiếm tiền / thương mại hóa"*; không viết *"lập tức phục khắc"* → viết *"làm lại một bản y hệt"*).
  - Trong phần **nội dung chính của bản dịch**, tuyệt đối giữ nguyên 100% logic, bảng biểu, số liệu và bối cảnh Trung Quốc của tác giả; mọi thông tin nghiên cứu bổ sung cho lập trình viên Việt Nam đặt tách biệt rõ ràng trong mục `## 🇻🇳 Góc thực hành cho lập trình viên Việt Nam` ở cuối chương.

## 2. Quy chuẩn thuật ngữ, Bối cảnh Trung Quốc & Phần mở rộng cho Lập trình viên Việt Nam

- **Phần chính (bản dịch trung thực):**
  - **Thuật ngữ công nghệ & khởi nghiệp tiếng Anh:** Giữ nguyên các từ quen thuộc với kỹ sư (API, CLI, SaaS, MVP, PMF, ROI, CAC, LTV, ARR, MRR, CTR, ROAS, KPI, OKR, Agent, Prompt, SEO, ERP, CRM, B2B, B2C, Git, Docker…). Với các chỉ số tài chính ít gặp hơn, có thể kèm giải thích ngắn trong ngoặc ở lần xuất hiện đầu trong chương.
  - **Nền tảng & khái niệm đặc thù Trung Quốc:** Giữ nguyên bối cảnh gốc trong thân bài (không đổi WeChat → Zalo hay Douyin → TikTok trong lời tác giả để bảo toàn tính chân thực của case study). Tra và dùng nhất quán theo [GLOSSARY.md](GLOSSARY.md) kèm chú thích ngắn trong ngoặc khi cần.
  - **Trích chữ Hán (chỉ khi thật sự cần):** Mặc định không để sót chữ Hán trong thân bài. Nếu thật sự cần ghi chú thuật ngữ pháp lý/chuyên ngành gốc để tra cứu, dùng đúng cú pháp `(gốc: ...)` hoặc `("...", gốc: ...)` để bộ kiểm tra tự động nhận diện.
- **Phần bổ sung cuối mỗi chương (`## 🇻🇳 Góc thực hành cho lập trình viên Việt Nam` — bắt buộc cho mọi chương Cẩm nang):**
  - Đặt sau đường kẻ ngang `---` và bọc trong cặp thẻ chuẩn `<!-- VN-ADAPTATION:START -->` … `<!-- VN-ADAPTATION:END -->` (để bộ kiểm tra tự động tách riêng phần mở rộng khỏi phép so khớp cấu trúc gốc, nhưng vẫn kiểm tra sót chữ Hán và link gãy).
  - **Bắt buộc nghiên cứu công cụ thực tế trước khi viết:** Đối với mọi nền tảng, công cụ, cổng thanh toán, kênh kéo traffic hoặc quy định pháp lý Trung Quốc mới xuất hiện trong chương, phải **tìm kiếm và kiểm chứng** công cụ tương đương hiện đang hoạt động tốt tại Việt Nam / cho dev Việt làm thị trường quốc tế (không đoán bừa, không chép rập khuôn một đoạn chung chung cho mọi chương).
  - **Cấu trúc gọn, bám sát đúng chương đó:**
    1. **Bảng đối chiếu công cụ & nền tảng tương đương (VN & Quốc tế)** — chỉ liệt kê các nền tảng/công cụ thực sự dùng trong chương.
    2. **Cách áp dụng thực tế cho dev Việt** — gợi ý cụ thể 2 hướng (nếu có): bán cho thị trường nội địa Việt Nam và/hoặc thị trường quốc tế (Global), sát đúng mô hình/case study của chương.
    3. **Lưu ý thanh toán, hạ tầng & pháp lý tại Việt Nam** (nếu chương có đụng đến thu tiền, scraping, dữ liệu người dùng, AI, hợp đồng quốc tế…).

## 3. Con số & Quy đổi tiền tệ

- **Kiểm tra đơn vị chữ Hán:** `万` = 10.000 (`1万` = 10.000, `10万` = 100.000); `亿` = 100.000.000.
- **Tỷ giá tham khảo cố định:**
  - `1 ¥ ≈ 3.500 VND`
  - `1 $ ≈ 25.500 VND`
- **Cách ghi:** Giữ nguyên số và đơn vị gốc (`¥` / `$`). Kèm ước lượng VND làm tròn gọn bên cạnh các mốc giá bán, chi phí khởi đầu, doanh thu, lợi nhuận chính (ví dụ: `¥299 (~1 triệu VND)`, `¥10.000 (~35 triệu VND)`, `$20 (~510 nghìn VND)`). Không cần lặp lại quy đổi cho các con số lặt vặt hoặc tỉ lệ phần trăm để tránh rối mắt.

## 4. Chuẩn hóa định dạng Markdown

- **Cẩm nang kiếm tiền phụ cho lập trình viên (`vi/cam-nang-kiem-tien-lap-trinh-vien/ch####.md`):**
  - Dòng đầu tiên luôn là H1 theo mẫu: `# Chương 0001: <Tiêu đề tiếng Việt>` (hoặc `# Chương 0001 — Lời nói đầu: <Tiêu đề>`).
  - Loại bỏ đuôi tên file thừa kiểu `(ch204.md)` nếu có trong tiêu đề bản gốc.
  - Giữ nguyên cấu trúc heading con (`##`, `###`), danh sách, bảng biểu, trích dẫn và emoji tiêu đề mục (💰, 📈, ⚠️…) của bài gốc.
- **Góc tâm sự của Founder giai đoạn đầu (`vi/goc-tam-su-founder/ch####.md`):**
  - Chuẩn hóa cấu trúc `标题： / 网友投稿： / 回复：` sang định dạng sạch:
    ```markdown
    # Bài 01: <Tiêu đề câu hỏi>

    ## Câu hỏi

    ...

    ## Trả lời

    ...
    ```

## 5. Quy trình vận hành từng Batch 3 chương

Mỗi đợt dịch thực hiện đúng 7 bước:

1. **Nạp ngữ cảnh & lấy batch kế tiếp:** Đọc [STYLE_GUIDE.md](STYLE_GUIDE.md) và [GLOSSARY.md](GLOSSARY.md), sau đó chạy:
   ```bash
   python3 scripts/progress.py --next 3
   ```
   *(Nếu còn batch trước ở trạng thái `awaiting_review`, lệnh sẽ trả mã lỗi `2` để ngăn dịch vượt nhịp. Chỉ chạy `--approve-current` sau khi người đọc xác nhận.)*
2. **Nghiên cứu công cụ & nền tảng tương đương cho dev Việt Nam:** Đọc kỹ 3 chương nguồn, rút ra danh sách các công cụ, nền tảng, kênh traffic, cổng thanh toán và yếu tố pháp lý Trung Quốc được nhắc tới; tra cứu kiểm chứng các lựa chọn thay thế đang hoạt động thực tế cho lập trình viên Việt Nam (cả nội địa VN lẫn Global) và cập nhật bảng đối chiếu vào [GLOSSARY.md](GLOSSARY.md) nếu có công cụ mới.
3. **Dịch đúng 3 chương & viết mục `## 🇻🇳 Góc thực hành cho lập trình viên Việt Nam`:** Dịch trung thực toàn bộ nội dung gốc, rồi bổ sung khối `<!-- VN-ADAPTATION:START -->` … `<!-- VN-ADAPTATION:END -->` sát đúng bài toán của từng chương ở cuối file.
4. **Chạy kiểm tra tự động (QA Gate):**
   ```bash
   python3 scripts/validate_vi.py --strict <3_file_moi_dich>
   ```
   Sửa triệt để mọi lỗi (sót chữ Hán, rơi bảng, thiếu URL, gãy link, dịch cụt, lỗi cặp thẻ `VN-ADAPTATION`) cho tới khi đạt 100% PASS.
5. **Cập nhật trạng thái, Mục lục & Push lên `origin/main`:**
   ```bash
   python3 scripts/progress.py --mark-translated <3_file_moi_dich>
   python3 scripts/build_toc.py
   python3 scripts/validate_vi.py --all --strict
   git add vi/
   git commit -m "feat(vi): translate Batch N (chXXXX-chYYYY)"
   git push origin main
   ```
6. **Bàn giao & DỪNG CHỜ:** Gửi link trực tiếp 3 chương vừa dịch, tóm tắt 1 dòng từng chương, điểm nổi bật trong phần nghiên cứu cho dev Việt, thuật ngữ mới (nếu có), tiến độ hiện tại — sau đó **dừng chờ người đọc xem và góp ý**.
7. **Xử lý phản hồi:**
   - Nếu có góp ý: chỉnh sửa lại 3 chương vừa đọc (nếu cần), ghi quy tắc mới vào **Nhật ký điều chỉnh** bên dưới (và [GLOSSARY.md](GLOSSARY.md) nếu là thuật ngữ/công cụ), chạy lại `validate_vi` + `build_toc`, commit & push bản cập nhật.
   - Khi người đọc xác nhận đi tiếp: chạy `python3 scripts/progress.py --approve-current` rồi quay lại Bước 1 cho 3 chương kế tiếp.

## 6. Quy trình khi đồng bộ từ repo gốc `XiaomingX`

Khi chủ repo kéo và merge cập nhật mới từ `XiaomingX/ai-money-maker-handbook`:

1. Chạy `python3 -m scripts.progress --scan` để tự động:
   - Đăng ký mọi chương mới được thêm vào dưới trạng thái `pending`.
   - Đánh dấu `outdated` cho các chương đã dịch mà file nguồn tiếng Trung vừa thay đổi (dựa theo SHA-256).
2. Xem danh sách cần xử lý bằng `python3 -m scripts.progress --status`, và dùng `--next 3 --include-outdated` khi muốn dịch cập nhật lại các chương `outdated`.

---

## Nhật ký điều chỉnh

- **2026-12-10 (Khởi tạo):** Thiết lập quy chuẩn ban đầu theo bản thiết kế đã duyệt (Lựa chọn 1, thư mục `vi/` song song, nhịp đọc 3 chương/batch, tỷ giá tham khảo `1 ¥ ≈ 3.500 VND` và `1 $ ≈ 25.500 VND`).
- **2026-12-10 (Góp ý sau Batch 1–2):** Người đọc yêu cầu bổ sung bước **nghiên cứu công cụ, nền tảng, thanh toán và lưu ý thực hành tương đương cho lập trình viên Việt Nam** vào cuối mỗi chương (bọc trong thẻ `<!-- VN-ADAPTATION:START -->` … `<!-- VN-ADAPTATION:END -->`, giữ nguyên vẹn phần dịch trung thực ở thân bài) và rà soát bổ sung cho toàn bộ 6 chương đầu (`ch0001`–`ch0006`).
