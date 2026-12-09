import tempfile
import unittest
from pathlib import Path

from scripts.build_toc import (
    FEATURED_END,
    FEATURED_START,
    PROGRESS_END,
    PROGRESS_START,
    TOC_END,
    TOC_START,
    build_all_tocs,
)
from scripts.progress import mark_translated
from scripts.validate_vi import validate_all, validate_file


class TestBuildToc(unittest.TestCase):
    def test_idempotent_generation_preserves_prose_and_avoids_broken_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Root\n", encoding="utf-8")
            hb = root / "程序员的副业赚钱宝典"
            fd = root / "创业者早期的烦恼树洞"
            hb.mkdir()
            fd.mkdir()
            for n in (1, 2, 443):
                (hb / f"ch{n:04d}.md").write_text(f"# Ch {n}\nNội dung {n}\n", encoding="utf-8")
            (fd / "README.md").write_text("# Startup\n", encoding="utf-8")
            (fd / "ch0001.md").write_text("标题：\nQ1\n", encoding="utf-8")

            vi_root = root / "vi"
            vi_hb = vi_root / "cam-nang-kiem-tien-lap-trinh-vien"
            vi_hb.mkdir(parents=True)
            (vi_root / "README.md").write_text(
                f"# Bảo tàng kiếm tiền\n\n{PROGRESS_START}\n{PROGRESS_END}\n\n"
                f"## Bài viết nổi bật\n\n{FEATURED_START}\n{FEATURED_END}\n",
                encoding="utf-8",
            )
            (vi_root / "STYLE_GUIDE.md").write_text("# Style\n", encoding="utf-8")
            (vi_root / "GLOSSARY.md").write_text("# Glossary\n", encoding="utf-8")
            (vi_hb / "ch0001.md").write_text(
                "# Chương 0001: Đập vỡ tư duy kỹ thuật\n\nNội dung mở đầu rất chi tiết.\n",
                encoding="utf-8",
            )
            mark_translated(root, ["vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md"], auto_approve=False)

            build_all_tocs(root)
            first_root = (vi_root / "README.md").read_text(encoding="utf-8")
            first_hb = (vi_hb / "README.md").read_text(encoding="utf-8")
            first_fd = (vi_root / "goc-tam-su-founder/README.md").read_text(encoding="utf-8")

            # Idempotent re-run
            build_all_tocs(root)
            self.assertEqual((vi_root / "README.md").read_text(encoding="utf-8"), first_root)
            self.assertEqual((vi_hb / "README.md").read_text(encoding="utf-8"), first_hb)
            self.assertEqual((vi_root / "goc-tam-su-founder/README.md").read_text(encoding="utf-8"), first_fd)

            # Content assertions & zero broken links
            self.assertIn("[Chương 0001: Đập vỡ tư duy kỹ thuật](ch0001.md)", first_hb)
            self.assertIn("Chờ đọc & góp ý", first_hb)
            self.assertNotIn("(cam-nang-kiem-tien-lap-trinh-vien/ch0443.md)", first_root)
            self.assertIn("chưa dịch", first_root.lower())
            self.assertIn(TOC_START, first_fd)
            self.assertIn(TOC_END, first_fd)
            res = validate_file(root, vi_root / "README.md")
            self.assertTrue(res.ok, res.errors)
            all_results = validate_all(root)
            self.assertTrue(
                all(r.ok for r in all_results),
                [(r.target_relpath, r.errors) for r in all_results],
            )

            # Deleting ch0001 removes it cleanly from TOC on next build
            (vi_hb / "ch0001.md").unlink()
            build_all_tocs(root)
            updated_hb = (vi_hb / "README.md").read_text(encoding="utf-8")
            self.assertNotIn("ch0001.md", updated_hb)


if __name__ == "__main__":
    unittest.main()
