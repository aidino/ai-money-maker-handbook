# Quy chuẩn dịch thuật & Quy trình vận hành (`vi/`)

Tài liệu này là nguồn chuẩn duy nhất cho mọi đợt dịch tiếng Việt trong kho `ai-money-maker-handbook`. Mọi góp ý của người đọc sau từng batch 3 chương sẽ được ghi bổ sung ngay vào mục **Nhật ký điều chỉnh** bên dưới để mọi phiên làm việc sau tự động áp dụng đồng nhất.

---

## 1. Người đọc & Giọng văn

- **Đối tượng đọc:** Kỹ sư công nghệ Việt Nam đọc lần lượt từng chương để học tư duy kinh doanh và các mô hình kiếm tiền thực chiến.
- **Giọng văn:** Thẳng thắn, sắc gọn, thực tế, giống cách một kỹ sư giàu kinh nghiệm hoặc tech founder Việt Nam chia sẻ bài học kiếm tiền với đồng nghiệp.
- **Nguyên tắc diễn đạt:**
  - Ưu tiên câu ngắn, động từ trực diện, ngôi xưng tự nhiên (**bạn**, **chúng ta**).
  - Tránh lối dịch máy và Hán-Việt nặng nề (ví dụ: không viết *"tiến hành biến hiện"* → viết *"kiếm tiền / thương mại hóa"*; không viết *"lập tức phục khắc"* → viết *"làm lại một bản y hệt"*).
  - Tuyệt đối không cắt bớt ý, không bỏ bảng biểu, không tự bịa thêm mục phân tích/gợi ý ngoài sách gốc.

## 2. Quy chuẩn thuật ngữ & Bối cảnh Trung Quốc (Lựa chọn 1)

- **Thuật ngữ công nghệ & khởi nghiệp tiếng Anh:** Giữ nguyên các từ quen thuộc với kỹ sư (API, CLI, SaaS, MVP, PMF, ROI, CAC, LTV, ARR, MRR, CTR, ROAS, KPI, OKR, Agent, Prompt, SEO, ERP, CRM, B2B, B2C, Git, Docker…). Với các chỉ số tài chính ít gặp hơn, có thể kèm giải thích ngắn trong ngoặc ở lần xuất hiện đầu trong chương.
- **Nền tảng & khái niệm đặc thù Trung Quốc:** Giữ nguyên bối cảnh gốc (không đổi WeChat → Zalo hay Douyin → TikTok trong thân bài). Tra và dùng nhất quán theo [GLOSSARY.md](GLOSSARY.md). Khi một nền tảng hoặc quy định đặc thù xuất hiện mà người đọc có thể chưa quen, thêm chú thích ngắn gọn trong ngoặc một lần trong chương (ví dụ: *Xianyu (chợ đồ cũ lớn nhất Trung Quốc, giống Chợ Tốt)*).
- **Trích chữ Hán (chỉ khi thật sự cần):** Mặc định không để sót chữ Hán trong thân bài. Nếu thật sự cần ghi chú thuật ngữ pháp lý/chuyên ngành gốc để tra cứu, dùng đúng cú pháp `(gốc: ...)` để bộ kiểm tra tự động nhận diện (ví dụ: `nhị thanh (gốc: 二清)`).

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

Mỗi đợt dịch thực hiện đúng 6 bước:

1. **Nạp ngữ cảnh & lấy batch kế tiếp:** Đọc [STYLE_GUIDE.md](STYLE_GUIDE.md) và [GLOSSARY.md](GLOSSARY.md), sau đó chạy:
   ```bash
   python3 -m scripts.progress --next 3
   ```
   *(Nếu còn batch trước ở trạng thái `awaiting_review`, lệnh sẽ trả mã lỗi `2` để ngăn dịch vượt nhịp. Chỉ chạy `--approve-current` sau khi người đọc xác nhận.)*
2. **Dịch đúng 3 chương** theo đúng thứ tự đọc vào đường dẫn mục tiêu tương ứng; nếu gặp thuật ngữ mới lặp lại, cập nhật vào [GLOSSARY.md](GLOSSARY.md).
3. **Chạy kiểm tra tự động (QA Gate):**
   ```bash
   python3 -m scripts.validate_vi <3_file_moi_dich>
   ```
   Sửa triệt để mọi lỗi (sót chữ Hán, rơi bảng, thiếu URL, gãy link, dịch cụt) cho tới khi đạt 100% PASS.
4. **Cập nhật trạng thái, Mục lục & Push lên `origin/main`:**
   ```bash
   python3 -m scripts.progress --mark-translated <3_file_moi_dich>
   python3 -m scripts.build_toc
   python3 -m scripts.validate_vi --all
   git add vi/
   git commit -m "feat(vi): translate Batch N (chXXXX-chYYYY)"
   git push origin main
   ```
5. **Bàn giao & DỪNG CHỜ:** Gửi link trực tiếp 3 chương vừa dịch, tóm tắt 1 dòng từng chương, thuật ngữ mới (nếu có), tiến độ hiện tại — sau đó **dừng chờ người đọc xem và góp ý**.
6. **Xử lý phản hồi:**
   - Nếu có góp ý: chỉnh sửa lại 3 chương vừa đọc (nếu cần), ghi quy tắc mới vào **Nhật ký điều chỉnh** bên dưới (và [GLOSSARY.md](GLOSSARY.md) nếu là thuật ngữ), chạy lại `validate_vi` + `build_toc`, commit & push bản cập nhật.
   - Khi người đọc xác nhận đi tiếp: chạy `python3 -m scripts.progress --approve-current` rồi quay lại Bước 1 cho 3 chương kế tiếp.

## 6. Quy trình khi đồng bộ từ repo gốc `XiaomingX`

Khi chủ repo kéo và merge cập nhật mới từ `XiaomingX/ai-money-maker-handbook`:

1. Chạy `python3 -m scripts.progress --scan` để tự động:
   - Đăng ký mọi chương mới được thêm vào dưới trạng thái `pending`.
   - Đánh dấu `outdated` cho các chương đã dịch mà file nguồn tiếng Trung vừa thay đổi (dựa theo SHA-256).
2. Xem danh sách cần xử lý bằng `python3 -m scripts.progress --status`, và dùng `--next 3 --include-outdated` khi muốn dịch cập nhật lại các chương `outdated`.

---

## Nhật ký điều chỉnh

- **2026-12-10 (Khởi tạo):** Thiết lập quy chuẩn ban đầu theo bản thiết kế đã duyệt (Lựa chọn 1, thư mục `vi/` song song, nhịp đọc 3 chương/batch, tỷ giá tham khảo `1 ¥ ≈ 3.500 VND` và `1 $ ≈ 25.500 VND`).
