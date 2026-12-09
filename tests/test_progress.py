import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.progress import approve_entries, get_next_batch, load_state, mark_translated, scan_state


def _make_mini_repo(root: Path) -> None:
    (root / "README.md").write_text("# Root\n", encoding="utf-8")
    hb = root / "程序员的副业赚钱宝典"
    fd = root / "创业者早期的烦恼树洞"
    hb.mkdir()
    fd.mkdir()
    (hb / "LICENSE").write_text("Apache", encoding="utf-8")
    for n in (1, 2, 3, 4, 14):  # simulates missing chapter numbers
        (hb / f"ch{n:04d}.md").write_text(f"# Ch {n}\nContent {n}\n", encoding="utf-8")
    (fd / "README.md").write_text("# Startup\n", encoding="utf-8")
    (fd / "ch0001.md").write_text("标题：\nQ1\n", encoding="utf-8")


class TestProgress(unittest.TestCase):
    def test_next_batch_blocks_when_awaiting_review_and_cli_exits_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_mini_repo(root)
            scan_state(root)
            items, blocked = get_next_batch(root, count=3, book="reading")
            self.assertEqual(blocked, [])
            self.assertEqual(
                [i.target_relpath for i in items],
                [
                    "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md",
                    "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0002.md",
                    "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0003.md",
                ],
            )
            for item in items:
                p = root / item.target_relpath
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("# Chương\n", encoding="utf-8")
            mark_translated(root, [i.target_relpath for i in items])

            next_items, blocked_after = get_next_batch(root, count=3, book="reading")
            self.assertEqual(next_items, [])
            self.assertEqual(len(blocked_after), 3)

            proc = subprocess.run(
                [sys.executable, "-m", "scripts.progress", "--repo-root", str(root), "--next", "3"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("ch0001.md", proc.stdout + proc.stderr)

            approved = approve_entries(root)
            self.assertEqual(len(approved), 3)
            items2, blocked2 = get_next_batch(root, count=3, book="reading")
            self.assertEqual(blocked2, [])
            self.assertEqual(
                [i.target_relpath for i in items2],
                [
                    "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0004.md",
                    "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0014.md",
                    "vi/goc-tam-su-founder/README.md",
                ],
            )

    def test_upstream_edit_marks_outdated_and_new_chapter_becomes_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_mini_repo(root)
            t1 = "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md"
            (root / t1).parent.mkdir(parents=True, exist_ok=True)
            (root / t1).write_text("# Chương 0001: Test\n", encoding="utf-8")
            mark_translated(root, [t1], auto_approve=True)

            # Simulate upstream edit + newly added chapter
            (root / "程序员的副业赚钱宝典/ch0001.md").write_text("# Ch 1 REVISED\n", encoding="utf-8")
            (root / "程序员的副业赚钱宝典/ch0449.md").write_text("# Ch 449 NEW\n", encoding="utf-8")
            summary = scan_state(root)
            state = load_state(root)
            self.assertEqual(state["items"][t1]["status"], "outdated")
            self.assertIn(t1, summary["outdated_files"])
            self.assertEqual(
                state["items"]["vi/cam-nang-kiem-tien-lap-trinh-vien/ch0449.md"]["status"],
                "pending",
            )

    def test_deleted_translated_file_resets_to_pending(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_mini_repo(root)
            t1 = "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md"
            (root / t1).parent.mkdir(parents=True, exist_ok=True)
            (root / t1).write_text("# Chương 0001: Test\n", encoding="utf-8")
            mark_translated(root, [t1], auto_approve=True)

            (root / t1).unlink()
            summary = scan_state(root)
            self.assertIn(t1, summary["missing_targets"])
            self.assertEqual(load_state(root)["items"][t1]["status"], "pending")

    def test_book_filter_switches_to_founder_cleanly(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_mini_repo(root)
            items, blocked = get_next_batch(root, count=3, book="founder")
            self.assertEqual(blocked, [])
            self.assertEqual(
                [i.target_relpath for i in items],
                [
                    "vi/goc-tam-su-founder/README.md",
                    "vi/goc-tam-su-founder/ch0001.md",
                ],
            )

    def test_read_only_and_blocked_commands_do_not_mutate_progress_json(self):
        from scripts.build_toc import build_all_tocs

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_mini_repo(root)
            t1 = "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md"
            (root / t1).parent.mkdir(parents=True, exist_ok=True)
            (root / t1).write_text("# Chương 0001: Mở đầu\n\nNội dung chi tiết.\n", encoding="utf-8")
            mark_translated(root, [t1], auto_approve=False)
            build_all_tocs(root)

            state_path = root / "vi/progress.json"
            state_data = state_path.read_text(encoding="utf-8")
            # Force a distinct old timestamp so any spurious write is caught deterministically
            import json
            parsed = json.loads(state_data)
            parsed["updated_at"] = "2000-01-01T00:00:00+00:00"
            sentinel = json.dumps(parsed, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            state_path.write_text(sentinel, encoding="utf-8")

            scan_state(root)
            self.assertEqual(state_path.read_text(encoding="utf-8"), sentinel)
            get_next_batch(root, count=3, book="reading")
            self.assertEqual(state_path.read_text(encoding="utf-8"), sentinel)
            build_all_tocs(root)
            self.assertEqual(state_path.read_text(encoding="utf-8"), sentinel)

    def test_direct_script_invocation_works_for_all_clis(self):
        repo_root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_mini_repo(root)
            for script_name, extra_args in (
                ("progress.py", ["--status"]),
                ("build_toc.py", []),
                ("validate_vi.py", ["--all"]),
            ):
                proc = subprocess.run(
                    [sys.executable, str(repo_root / "scripts" / script_name), "--repo-root", str(root), *extra_args],
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, f"{script_name} failed: {proc.stderr}\n{proc.stdout}")


if __name__ == "__main__":
    unittest.main()
