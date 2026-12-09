import tempfile
import unittest
from pathlib import Path

from scripts.catalog import BOOKS, compute_sha256, discover_sources, target_to_source


class TestCatalog(unittest.TestCase):
    def test_discover_sources_reading_order_and_ignores_non_md(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text("# Root\n", encoding="utf-8")
            hb = root / "程序员的副业赚钱宝典"
            fd = root / "创业者早期的烦恼树洞"
            hb.mkdir()
            fd.mkdir()
            (hb / "LICENSE").write_text("Apache", encoding="utf-8")
            (hb / "mystyle.css").write_text("body{}", encoding="utf-8")
            (hb / "ch0010.md").write_text("# 10\n", encoding="utf-8")
            (hb / "ch0002.md").write_text("# 2\n", encoding="utf-8")
            (hb / "ch0001.md").write_text("# 1\n", encoding="utf-8")
            (fd / "ch0002.md").write_text("标题：\nQ2\n", encoding="utf-8")
            (fd / "README.md").write_text("# Awesome\n", encoding="utf-8")
            (fd / "ch0001.md").write_text("标题：\nQ1\n", encoding="utf-8")

            items = discover_sources(root)
            self.assertEqual(
                [(i.book, i.source_relpath, i.target_relpath) for i in items],
                [
                    ("root", "README.md", "vi/README.md"),
                    ("handbook", "程序员的副业赚钱宝典/ch0001.md", "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md"),
                    ("handbook", "程序员的副业赚钱宝典/ch0002.md", "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0002.md"),
                    ("handbook", "程序员的副业赚钱宝典/ch0010.md", "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0010.md"),
                    ("founder", "创业者早期的烦恼树洞/README.md", "vi/goc-tam-su-founder/README.md"),
                    ("founder", "创业者早期的烦恼树洞/ch0001.md", "vi/goc-tam-su-founder/ch0001.md"),
                    ("founder", "创业者早期的烦恼树洞/ch0002.md", "vi/goc-tam-su-founder/ch0002.md"),
                ],
            )
            self.assertEqual([i.order for i in items], list(range(len(items))))
            self.assertEqual(len(BOOKS), 2)

    def test_real_repo_discovers_exact_516_sources_and_lookup(self):
        repo_root = Path(__file__).resolve().parents[1]
        items = discover_sources(repo_root)
        self.assertEqual(len(items), 516)
        self.assertEqual(sum(1 for i in items if i.book == "root"), 1)
        self.assertEqual(sum(1 for i in items if i.book == "handbook"), 444)
        self.assertEqual(sum(1 for i in items if i.book == "founder"), 71)
        found = target_to_source(repo_root, Path("vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md"))
        self.assertIsNotNone(found)
        self.assertEqual(found.source_relpath, "程序员的副业赚钱宝典/ch0001.md")
        self.assertEqual(len(compute_sha256(repo_root / found.source_relpath)), 64)
        found_abs = target_to_source(repo_root, repo_root / "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md")
        self.assertEqual(found_abs, found)

    def test_suffixed_chapters_sort_in_numeric_order(self):
        repo_root = Path(__file__).resolve().parents[1]
        hb_names = [
            Path(i.source_relpath).name
            for i in discover_sources(repo_root)
            if i.book == "handbook"
        ]
        self.assertLess(hb_names.index("ch0061.md"), hb_names.index("ch0062-f.md"))
        self.assertLess(hb_names.index("ch0062-f.md"), hb_names.index("ch0063.md"))
        self.assertLess(hb_names.index("ch0139.md"), hb_names.index("ch0140-f.md"))
        self.assertLess(hb_names.index("ch0140-f.md"), hb_names.index("ch0141.md"))


if __name__ == "__main__":
    unittest.main()
