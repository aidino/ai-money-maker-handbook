import tempfile
import unittest
from pathlib import Path

from scripts.validate_vi import validate_all, validate_file


class TestValidateVi(unittest.TestCase):
    def _setup_pair(self, root: Path, book_dir: str, vi_dir: str, fname: str, src: str, dst: str) -> Path:
        s = root / book_dir / fname
        d = root / vi_dir / fname
        s.parent.mkdir(parents=True, exist_ok=True)
        d.parent.mkdir(parents=True, exist_ok=True)
        s.write_text(src, encoding="utf-8")
        d.write_text(dst, encoding="utf-8")
        return d

    def test_valid_handbook_chapter_with_explicit_origin_note_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = "# 第400章：测试标题\n\n这是关于二清和1万元成本的实战指南，参考 https://example.com/a 。\n\n| A | B |\n|---|---|\n| 1 | 2 |\n"
            dst = (
                "# Chương 0400: Tiêu đề thử nghiệm\n\n"
                "Đây là hướng dẫn thực chiến về quy định nhị thanh (gốc: 二清) và chi phí ¥10.000 (~35 triệu VND), "
                "tham khảo https://example.com/a để nắm rõ toàn bộ mô hình kinh doanh.\n\n"
                "| A | B |\n|---|---|\n| 1 | 2 |\n"
            )
            p = self._setup_pair(root, "程序员的副业赚钱宝典", "vi/cam-nang-kiem-tien-lap-trinh-vien", "ch0400.md", src, dst)
            res = validate_file(root, p)
            self.assertTrue(res.ok, res.errors)
            self.assertEqual(res.warnings, [])

    def test_leaked_han_dropped_table_missing_url_broken_link_and_truncation_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = (
                "# 测试标题\n\n"
                + ("这是一段很长的中文业务分析内容，用来测试截断检测和表格校验。" * 10)
                + "\nhttps://example.com/must-keep\n\n| C1 | C2 |\n|---|---|\n| x | y |\n"
            )
            dst = "# Chương 0001: Tiêu đề (ch001.md)\n\nĐoạn dịch ngắn và sót 微信 với [link gãy](ch9999.md).\n"
            p = self._setup_pair(root, "程序员的副业赚钱宝典", "vi/cam-nang-kiem-tien-lap-trinh-vien", "ch0001.md", src, dst)
            res = validate_file(root, p)
            self.assertFalse(res.ok)
            joined = "\n".join(res.errors)
            self.assertIn("ch001.md", joined)
            self.assertIn("微信", joined)
            self.assertIn("table", joined.lower())
            self.assertIn("https://example.com/must-keep", joined)
            self.assertIn("ch9999.md", joined)
            self.assertIn("ratio", joined.lower())

    def test_founder_qa_requires_standard_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = "标题：\n什么是PMF？\n\n网友投稿：\n请问如何判断PMF？\n\n回复：\n看留存率和自然增长。\n"
            bad_dst = "# Bài 01: PMF là gì?\n\nNội dung không chia mục Câu hỏi và Trả lời cho đủ độ dài tiếng Việt tương ứng.\n"
            p = self._setup_pair(root, "创业者早期的烦恼树洞", "vi/goc-tam-su-founder", "ch0001.md", src, bad_dst)
            res_bad = validate_file(root, p)
            self.assertFalse(res_bad.ok)
            self.assertTrue(any("Câu hỏi" in e or "Trả lời" in e for e in res_bad.errors))

            good_dst = (
                "# Bài 01: PMF là gì?\n\n"
                "## Câu hỏi\n\nLàm sao biết công ty đã đạt PMF?\n\n"
                "## Trả lời\n\nHãy nhìn vào tỷ lệ giữ chân người dùng và tăng trưởng tự nhiên.\n"
            )
            p.write_text(good_dst, encoding="utf-8")
            res_good = validate_file(root, p)
            self.assertTrue(res_good.ok, res_good.errors)

    def test_founder_non_qa_article_passes_without_qa_headings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = "## 内容\n\n### 创业公司里的那些事儿\n\n这是一篇关于早期创业经验的分享文章。\n\n## 阅后请思考\n\n请结合自身经历反思。\n"
            dst = (
                "# Bài 38: Những chuyện thường gặp ở công ty khởi nghiệp\n\n"
                "## Nội dung\n\n### Những chuyện thực tế ở startup\n\n"
                "Đây là bài chia sẻ kinh nghiệm thực tế trong giai đoạn khởi nghiệp ban đầu.\n\n"
                "## Câu hỏi suy ngẫm sau khi đọc\n\nHãy đối chiếu với trải nghiệm của chính bạn.\n"
            )
            p = self._setup_pair(root, "创业者早期的烦恼树洞", "vi/goc-tam-su-founder", "ch0038.md", src, dst)
            res = validate_file(root, p)
            self.assertTrue(res.ok, res.errors)

    def test_glossary_prefixed_origin_note_passes_while_leaked_han_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = "# 第400章：合规风险\n\n严禁触碰二清红线，必须走持牌支付。\n"
            good_dst = (
                "# Chương 0400: Rủi ro tuân thủ\n\n"
                'Tuyệt đối không chạm vào lằn ranh đỏ giữ hộ dòng tiền ("nhị thanh", gốc: 二清), '
                "bắt buộc đi qua cổng thanh toán có giấy phép.\n"
            )
            p = self._setup_pair(root, "程序员的副业赚钱宝典", "vi/cam-nang-kiem-tien-lap-trinh-vien", "ch0400.md", src, good_dst)
            res_good = validate_file(root, p)
            self.assertTrue(res_good.ok, res_good.errors)

            bad_dst = good_dst + "\nDòng này vô tình để sót 微信 ngoài ngoặc.\n"
            p.write_text(bad_dst, encoding="utf-8")
            res_bad = validate_file(root, p)
            self.assertFalse(res_bad.ok)
            self.assertTrue(any("微信" in e for e in res_bad.errors))

    def test_validate_all_checks_handbook_toc_and_root_readme_vi(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Root\n", encoding="utf-8")
            (root / "程序员的副业赚钱宝典").mkdir()
            (root / "README_vi.md").write_text("# Tiếng Việt\n\nSót chữ 微信 ở đây.\n", encoding="utf-8")
            toc = root / "vi/cam-nang-kiem-tien-lap-trinh-vien/README.md"
            toc.parent.mkdir(parents=True, exist_ok=True)
            toc.write_text("# Mục lục\n\n- [Gãy](ch9999.md)\n", encoding="utf-8")

            results = {r.target_relpath: r for r in validate_all(root)}
            self.assertIn("README_vi.md", results)
            self.assertFalse(results["README_vi.md"].ok)
            self.assertIn("vi/cam-nang-kiem-tien-lap-trinh-vien/README.md", results)
            self.assertFalse(results["vi/cam-nang-kiem-tien-lap-trinh-vien/README.md"].ok)

    def test_vn_adaptation_block_excluded_from_source_parity_but_checked_for_han_and_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = "# 第1章：测试\n\n这是一段正文，没有任何表格，只有纯文字说明。\n"
            good_dst = (
                "# Chương 0001: Thử nghiệm\n\n"
                "Đây là đoạn văn chính hoàn toàn bằng chữ, không có bảng biểu nào cả.\n\n"
                "---\n\n"
                "<!-- VN-ADAPTATION:START -->\n"
                "## 🇻🇳 Góc thực hành cho lập trình viên Việt Nam\n\n"
                "| Nền tảng gốc | Tương đương tại VN / Global |\n"
                "|---|---|\n"
                "| WeChat Pay | payOS / SePay (VietQR) |\n"
                "<!-- VN-ADAPTATION:END -->\n"
            )
            p = self._setup_pair(root, "程序员的副业赚钱宝典", "vi/cam-nang-kiem-tien-lap-trinh-vien", "ch0001.md", src, good_dst)
            res_good = validate_file(root, p)
            self.assertTrue(res_good.ok, res_good.errors)
            self.assertEqual(res_good.warnings, [])

            bad_dst = good_dst.replace("WeChat Pay", "微信支付").replace("SePay (VietQR)", "[link gãy](missing.md)")
            p.write_text(bad_dst, encoding="utf-8")
            res_bad = validate_file(root, p)
            self.assertFalse(res_bad.ok)
            joined = "\n".join(res_bad.errors)
            self.assertIn("微信支付", joined)
            self.assertIn("missing.md", joined)


if __name__ == "__main__":
    unittest.main()
