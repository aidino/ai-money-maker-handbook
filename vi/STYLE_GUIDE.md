# Quy chuẩn dịch thuật & Quy trình vận hành (`vi/`)

Tài liệu này là nguồn chuẩn duy nhất cho mọi đợt dịch tiếng Việt trong kho `ai-money-maker-handbook`. Mọi góp ý của người đọc sau từng batch 3 chương sẽ được ghi bổ sung ngay vào mục **Nhật ký điều chỉnh** bên dưới để mọi phiên làm việc sau tự động áp dụng đồng nhất.

---

## 1. Người đọc & Giọng văn

- **Đối tượng đọc:** Kỹ sư công nghệ Việt Nam đọc lần lượt từng chương để học tư duy kinh doanh và các mô hình kiếm tiền thực chiến.
- **Giọng văn:** Thẳng thắn, sắc gọn, thực tế, giống cách một kỹ sư giàu kinh nghiệm hoặc tech founder Việt Nam chia sẻ bài học kiếm tiền với đồng nghiệp.
- **Nguyên tắc diễn đạt:**
  - Ưu tiên câu ngắn, động từ trực diện, ngôi xưng tự nhiên (**bạn**, **chúng ta**).
  - Tránh lối dịch máy và Hán-Việt nặng nề (ví dụ: không viết *"tiến hành biến hiện"* → viết *"kiếm tiền / thương mại hóa"*; không viết *"lập tức phục khắc"* → viết *"làm lại một bản y hệt"*).
  - Trong phần **nội dung chính của bản dịch**, tuyệt đối giữ nguyên 100% logic, bảng biểu, số liệu và bối cảnh Trung Quốc của tác giả; mọi thông tin nghiên cứu bổ sung cho lập trình viên Việt Nam được **lồng ghép xen kẽ trực tiếp ngay bên dưới từng mục/đoạn liên quan** bằng khung trích dẫn nổi bật `> 💡 **Góc dev Việt:** ...` để người đọc nắm ngay công cụ thay thế mà không phải kéo xuống cuối bài.

## 2. Quy chuẩn thuật ngữ, Bối cảnh Trung Quốc & Thông tin xen kẽ cho Lập trình viên Việt Nam

- **Phần chính (bản dịch trung thực):**
  - **Thuật ngữ công nghệ & khởi nghiệp tiếng Anh:** Giữ nguyên các từ quen thuộc với kỹ sư (API, CLI, SaaS, MVP, PMF, ROI, CAC, LTV, ARR, MRR, CTR, ROAS, KPI, OKR, Agent, Prompt, SEO, ERP, CRM, B2B, B2C, Git, Docker…). Với các chỉ số tài chính ít gặp hơn, có thể kèm giải thích ngắn trong ngoặc ở lần xuất hiện đầu trong chương.
  - **Nền tảng & khái niệm đặc thù Trung Quốc:** Giữ nguyên bối cảnh gốc trong lời tác giả (không sửa tên nền tảng TQ trong văn bản gốc để bảo toàn tính chân thực của case study). Tra và dùng nhất quán theo [GLOSSARY.md](GLOSSARY.md) kèm chú thích ngắn trong ngoặc khi cần.
  - **Trích chữ Hán (chỉ khi thật sự cần):** Mặc định không để sót chữ Hán trong thân bài. Nếu thật sự cần ghi chú thuật ngữ pháp lý/chuyên ngành gốc để tra cứu, dùng đúng cú pháp `(gốc: ...)` hoặc `("...", gốc: ...)` để bộ kiểm tra tự động nhận diện.
- **Khung thực hành xen kẽ cho lập trình viên Việt Nam (`> 💡 **Góc dev Việt:** ...` — áp dụng từ Batch 3 trở đi):**
  - **Vị trí:** Đặt ngay dưới đoạn/mục có nhắc tới nền tảng, công cụ, cổng thanh toán, kênh kéo traffic, mùa vụ hoặc quy định pháp lý đặc thù Trung Quốc (không gom dồn thành một mục tách rời cuối bài).
  - **Định dạng:** Dùng blockquote ngắn gọn (`> 💡 **Góc dev Việt:** ...`), không chèn thêm heading `##`/`###` hoặc bảng Markdown mới ngoài bản gốc để giữ mạch đọc mượt và bảo toàn cấu trúc đối chiếu tự động của `validate_vi.py`. *(Các chương cũ có thẻ `<!-- VN-ADAPTATION:START -->` vẫn được `validate_vi.py` hỗ trợ bình thường.)*
  - **Bắt buộc nghiên cứu công cụ thực tế trước khi viết:** Đối với mọi công cụ, nền tảng, cổng thanh toán, kênh traffic hoặc quy định pháp lý Trung Quốc mới xuất hiện trong chương, phải **tìm kiếm và kiểm chứng** công cụ tương đương đang hoạt động thực tế cho dev Việt (nêu rõ cả 2 hướng Nội địa VN & Quốc tế/Global khi phù hợp, tránh viết chung chung rập khuôn).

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
3. **Dịch đúng 3 chương & lồng ghép khung `> 💡 **Góc dev Việt:**` xen kẽ:** Dịch trung thực toàn bộ nội dung gốc, đồng thời chèn ngay bên dưới các đoạn có nền tảng/công cụ/pháp lý Trung Quốc những khung `> 💡 **Góc dev Việt:**` ngắn gọn, sát thực tế.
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
- **2026-12-10 (Góp ý trước Batch 3):** Người đọc yêu cầu **đưa phần thông tin cho lập trình viên Việt Nam xen kẽ trực tiếp trong bài viết chính** (dùng khung `> 💡 **Góc dev Việt:** ...` ngay dưới từng mục liên quan) thay vì tách thành mục riêng ở cuối bài, áp dụng từ Batch 3 (`ch0007`–`ch0009`) trở đi.
