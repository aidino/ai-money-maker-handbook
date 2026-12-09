# Vietnamese Translation Workflow Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the reusable Vietnamese translation foundation (cleanup of daily bot workflow, Python stdlib tooling for progress/hash tracking, automated QA validation, TOC generation, style guide, corpus-grounded glossary, and Vietnamese README entry points) and deliver Batch 1 (`ch0001`–`ch0003`) ready for interactive reader review on `origin/main`.

**Architecture:** Three small Python stdlib scripts (`scripts/progress.py`, `scripts/validate_vi.py`, `scripts/build_toc.py`) share one catalog module (`scripts/catalog.py`) and one persistent JSON manifest (`vi/progress.json`) storing per-file review states and source SHA-256 hashes. All Vietnamese content lives in parallel under `vi/` plus root `README_vi.md`, keeping every original Chinese file 100% untouched for conflict-free future upstream syncs from `XiaomingX/ai-money-maker-handbook`.

**Tech Stack:** Python 3.14 (standard library only — `unittest`, `pathlib`, `json`, `hashlib`, `re`, `argparse`, `datetime`), GitHub-Flavored Markdown, Git.

**Spec:** `docs/superpowers/specs/2026-12-10-vietnamese-translation-design.md`

## Global Constraints

- Zero third-party Python dependencies; all tooling in `scripts/` and tests in `tests/` use Python 3 standard library only (`python3 -m unittest discover -s tests -v`).
- Never modify, rename, or delete any original Chinese source file (`README.md`, `程序员的副业赚钱宝典/**`, `创业者早期的烦恼树洞/**`) or auxiliary untouched files (`LICENSE`, `DATA_UPDATE.md`, `README_en.md`, `README_jp.md`, `README_kr.md`, `CLAUDE.md`).
- Delete `.github/workflows/task.yml` in Batch 0; commit and push directly to `origin/main`.
- Keep target filenames 1-to-1 (`ch####.md`) under `vi/cam-nang-kiem-tien-lap-trinh-vien/` and `vi/goc-tam-su-founder/`.
- Translation policy (Lựa chọn 1): 100% faithful to source logic/numbers/tables/examples, natural Vietnamese for a tech engineer, keep standard English tech/startup terms, brief parenthetical notes for China-specific platforms/concepts, keep original `¥`/`$` amounts with rough VND equivalents on key figures using fixed reference rates `1 ¥ ≈ 3.500 VND` and `1 $ ≈ 25.500 VND`.
- Strict reading cadence: exactly 3 chapters per batch in reading order (`README.md` first in Batch 0, then `handbook` `ch0001.md`–`ch0448.md` skipping missing `12, 13, 44, 135`, then `founder` `README.md` + `ch0001.md`–`ch0070.md`), stopping after each batch for reader feedback.

## Review Focus

1. **Unreviewed batch guard across sessions:** Running `progress.py --next 3` while any chapter is still `awaiting_review` must exit with code `2` and print the pending review list instead of advancing to the next 3 chapters *(pinned in Task 2)*.
2. **Upstream sync detection (`outdated` & new chapters):** When a previously `approved` source file's bytes change on disk or a new `ch0449.md` appears in a Chinese folder, `progress.py --scan` must flip the modified entry to `outdated`, register the new file as `pending` in numeric order, and continue ignoring non-Markdown files like `LICENSE` and `mystyle.css` *(pinned in Task 2)*.
3. **Missing translated file reconciliation:** If a tracked translated file under `vi/` is deleted from disk after being marked `approved` or `awaiting_review`, `progress.py --scan` must reset it to `pending` so `build_toc.py` never emits a broken relative link *(pinned in Task 2 & Task 4)*.
4. **CJK leak detection vs. intentional origin notes & structural parity:** `validate_vi.py` must reject unintended Han characters (while permitting explicit `(gốc: ...)` notes), catch dropped Markdown tables, dropped external URLs, broken relative links, invalid book H1/Q&A headings, and severely truncated translations (`len_vi / len_src < 0.9`) *(pinned in Task 3)*.
5. **Idempotent managed markers & zero broken links in `build_toc.py`:** Repeated runs of `build_toc.py` on a partial translation (e.g., `ch0001`–`ch0003` translated, `ch0443`–`ch0446` untranslated, `founder/README.md` untranslated) must preserve translated prose outside marker comments, emit zero broken relative links, and produce byte-identical output on re-runs *(pinned in Task 4)*.

---

## File Structure

- Delete: `.github/workflows/task.yml` (and remove empty `.github/workflows/` / `.github/` directories)
- Create: `scripts/__init__.py` — package marker for clean imports in scripts and tests
- Create: `scripts/catalog.py` — single source of truth for book registry, deterministic source discovery in reading order, target path mapping, and SHA-256 hashing
- Create: `scripts/progress.py` — persistent state manager (`vi/progress.json`), upstream change scanner, 3-chapter batch guard, and CLI
- Create: `scripts/validate_vi.py` — automated Vietnamese translation QA validator (UTF-8, H1/Q&A format, CJK leak guard, table/URL/relative-link/length/currency checks) and CLI
- Create: `scripts/build_toc.py` — idempotent generator for `vi/cam-nang-kiem-tien-lap-trinh-vien/README.md`, `vi/goc-tam-su-founder/README.md` TOC section, and `vi/README.md` progress block
- Create: `tests/test_catalog.py`, `tests/test_progress.py`, `tests/test_validate_vi.py`, `tests/test_build_toc.py` — stdlib `unittest` suites
- Create: `vi/STYLE_GUIDE.md` — tone, formatting, currency, 6-step batch runbook, and reader feedback log
- Create: `vi/GLOSSARY.md` — corpus-grounded terminology & China platform notes + extension log
- Create: `vi/progress.json` — initialized state manifest for all 516 source files
- Create: `vi/README.md` & `README_vi.md` — Batch 0 Vietnamese entry points
- Create: `vi/cam-nang-kiem-tien-lap-trinh-vien/README.md` & `vi/goc-tam-su-founder/README.md` — generated TOC pages
- Create: `vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md`, `ch0002.md`, `ch0003.md` — Batch 1 translations ready for reader review

---

### Task 1: Remove Bot Workflow & Build Shared Catalog Module (`scripts/catalog.py`)

**Files:**
- Delete: `.github/workflows/task.yml`
- Create: `scripts/__init__.py`
- Create: `scripts/catalog.py`
- Test: `tests/test_catalog.py`

**Interfaces:**
- Consumes: repository filesystem (`README.md`, `程序员的副业赚钱宝典/*.md`, `创业者早期的烦恼树洞/*.md`)
- Produces (`scripts/catalog.py`):
  - `BookSpec(dataclass, frozen=True)`: fields `key: str`, `source_dir: str`, `target_dir: str`, `title_vi: str`, `toc_relpath: str`
  - `SourceItem(dataclass, frozen=True)`: fields `id: str` (POSIX `target_relpath`, e.g. `vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md`), `book: str` (`"root" | "handbook" | "founder"`), `source_relpath: str`, `target_relpath: str`, `order: int`
  - `BOOKS: tuple[BookSpec, ...]` containing `"handbook"` (`程序员的副业赚钱宝典` -> `vi/cam-nang-kiem-tien-lap-trinh-vien`) and `"founder"` (`创业者早期的烦恼树洞` -> `vi/goc-tam-su-founder`)
  - `discover_sources(repo_root: Path) -> list[SourceItem]` — deterministic reading order: `root` (`README.md` -> `vi/README.md`), then `handbook` (`ch*.md` sorted numerically by chapter number, ignoring `LICENSE`, `mystyle.css`, non-`.md`), then `founder` (`README.md` first if present, then `ch*.md` sorted numerically)
  - `compute_sha256(path: Path) -> str` — lowercase 64-hex SHA-256 of raw file bytes
  - `target_to_source(repo_root: Path, target_path: Path) -> SourceItem | None` — lookup by relative or absolute target path

- [ ] **Step 1: Write the failing tests in `tests/test_catalog.py`**

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests/test_catalog.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts'`

- [ ] **Step 3: Remove `.github/workflows/task.yml` and implement `scripts/__init__.py` & `scripts/catalog.py`**

Delete `.github/workflows/task.yml` (and prune empty `.github/workflows` and `.github` directories). Create `scripts/__init__.py` (empty) and `scripts/catalog.py` implementing `BookSpec`, `SourceItem`, `BOOKS`, `discover_sources(repo_root: Path) -> list[SourceItem]`, `compute_sha256(path: Path) -> str`, and `target_to_source(repo_root: Path, target_path: Path) -> SourceItem | None`. Sort `ch*.md` by extracted integer chapter number (falling back to filename for any non-`ch` `.md` after `README.md`) and normalize all stored relpaths with `.as_posix()`.

- [ ] **Step 4: Run test to verify it passes and confirm `.github/workflows/task.yml` is gone**

Run: `python3 -m unittest tests/test_catalog.py -v && test ! -e .github/workflows/task.yml`
Expected: 2 tests PASS, exit code 0

- [ ] **Step 5: Commit**

```bash
git add -A .github scripts/__init__.py scripts/catalog.py tests/test_catalog.py
git commit -m "chore: remove daily bot workflow and add shared source catalog"
```

---

### Task 2: Persistent Progress, Batch Guard & Upstream Sync Scanner (`scripts/progress.py`)

**Files:**
- Create: `scripts/progress.py`
- Test: `tests/test_progress.py`

**Interfaces:**
- Consumes (`scripts/catalog.py`): `SourceItem`, `discover_sources`, `compute_sha256`
- Produces (`scripts/progress.py`):
  - `STATE_RELPATH = "vi/progress.json"`
  - `VALID_STATUSES = ("pending", "awaiting_review", "approved", "outdated")`
  - `load_state(repo_root: Path) -> dict` — returns `{"version": 1, "updated_at": str, "items": {target_relpath: {"book": str, "source": str, "status": str, "source_sha256": str | None, "translated_at": str | None, "approved_at": str | None}}}`
  - `save_state(repo_root: Path, state: dict) -> None` — deterministic sorted-key JSON with UTF-8 (`ensure_ascii=False, indent=2`) + trailing newline
  - `scan_state(repo_root: Path) -> dict` — reconciles `discover_sources(repo_root)` against `vi/progress.json` and disk:
    - Adds newly discovered source files as `pending` (`source_sha256=None`).
    - Removes entries whose Chinese source file no longer exists.
    - If an entry is `awaiting_review` or `approved` and its `target_relpath` file is missing on disk, resets it to `pending` (`source_sha256=None`, clears timestamps).
    - If an entry is `awaiting_review` or `approved` and its current source SHA-256 differs from stored `source_sha256`, flips status to `outdated`.
    - Saves updated `vi/progress.json` and returns a summary dict (`total`, `pending`, `awaiting_review`, `approved`, `outdated`, `new_files`, `outdated_files`, `missing_targets`).
  - `get_next_batch(repo_root: Path, count: int = 3, book: str = "reading", include_outdated: bool = False) -> tuple[list[SourceItem], list[str]]` — calls `scan_state` first; if any chapter item (`book != "root"`) is `awaiting_review`, returns `([], awaiting_review_paths)`; otherwise returns next `count` items in reading order matching `book` (`"reading"` = `handbook` then `founder`, `"handbook"`, `"founder"`, or `"all"` including `"root"`) whose status is `"pending"` (plus `"outdated"` when `include_outdated=True`).
  - `mark_translated(repo_root: Path, target_paths: list[str], auto_approve: bool = False) -> list[str]` — validates each target exists on disk and belongs to catalog, records current source SHA-256, sets `awaiting_review` (or `approved` if `auto_approve=True`), saves state.
  - `approve_entries(repo_root: Path, target_paths: list[str] | None = None) -> list[str]` — if `target_paths` is `None`, promotes all `awaiting_review` entries whose target exists and source hash matches to `approved`; saves state.
  - CLI (`python3 scripts/progress.py`): `--repo-root PATH`, `--scan`, `--status`, `--next N`, `--book {reading,handbook,founder,all}`, `--include-outdated`, `--json`, `--mark-translated PATH...`, `--auto-approve`, `--approve-current`, `--approve PATH...`. Exits `2` when `--next` is blocked by unreviewed `awaiting_review` items.

- [ ] **Step 1: Write the failing tests in `tests/test_progress.py` (covering Review Focus #1, #2, #3)**

```python
import json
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
            self.assertEqual([i.target_relpath for i in items], [
                "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md",
                "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0002.md",
                "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0003.md",
            ])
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
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 2)
            self.assertIn("ch0001.md", proc.stdout + proc.stderr)

            approved = approve_entries(root)
            self.assertEqual(len(approved), 3)
            items2, blocked2 = get_next_batch(root, count=3, book="reading")
            self.assertEqual(blocked2, [])
            self.assertEqual([i.target_relpath for i in items2], [
                "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0004.md",
                "vi/cam-nang-kiem-tien-lap-trinh-vien/ch0014.md",
                "vi/goc-tam-su-founder/README.md",
            ])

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
            self.assertEqual([i.target_relpath for i in items], [
                "vi/goc-tam-su-founder/README.md",
                "vi/goc-tam-su-founder/ch0001.md",
            ])
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests/test_progress.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts.progress'`

- [ ] **Step 3: Implement `scripts/progress.py`**

Implement `load_state`, `save_state`, `scan_state`, `get_next_batch`, `mark_translated`, `approve_entries`, and the `argparse` CLI matching the exact interface above. Use `datetime.now(timezone.utc).isoformat(timespec="seconds")` for timestamps. Normalize user-supplied target paths relative to `repo_root` via `.as_posix()`.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python3 -m unittest tests/test_catalog.py tests/test_progress.py -v`
Expected: All 6 tests PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/progress.py tests/test_progress.py
git commit -m "feat: add persistent progress tracker with batch guard and upstream hash detection"
```

---

### Task 3: Automated Translation QA Validator (`scripts/validate_vi.py`)

**Files:**
- Create: `scripts/validate_vi.py`
- Test: `tests/test_validate_vi.py`

**Interfaces:**
- Consumes (`scripts/catalog.py`, `scripts/progress.py`): `SourceItem`, `discover_sources`, `target_to_source`, `load_state`
- Produces (`scripts/validate_vi.py`):
  - `STUB_MARKER = "<!-- AUTO-STUB -->"`
  - `ValidationResult(dataclass)`: fields `target_relpath: str`, `errors: list[str]`, `warnings: list[str]` with property `ok -> bool` (`len(self.errors) == 0`)
  - `validate_file(repo_root: Path, target_path: Path) -> ValidationResult`
  - `validate_all(repo_root: Path) -> list[ValidationResult]` — validates every existing translated file mapped by `discover_sources(repo_root)` (files containing `STUB_MARKER` still get UTF-8, H1, CJK-leak, and relative-link validation, while skipping source-parity URL/table/length checks until actually translated)
  - CLI (`python3 scripts/validate_vi.py`): `--repo-root PATH`, `--all`, optional positional `targets...`, `--strict` (treat warnings as errors). Exits `0` if all pass, `1` if any fail.

Validation rules pinned by spec & Review Focus #4:
1. Target exists, decodes as UTF-8, non-empty.
2. Heading rules by `item.book` & filename:
   - `handbook` (`ch####.md`): first non-empty line matches `^# Chương \d{4}(?: — [^:]+)?:\s+.+` and must NOT contain a raw source filename suffix like `(ch\d+\.md)`.
   - `founder` (`ch####.md`): first non-empty line matches `^# Bài \d{2,4}:\s+.+`, and body contains both `^## Câu hỏi\s*$` and `^## Trả lời\s*$`.
   - `README.md` (`root` or `founder`): first non-empty line matches `^#\s+.+`.
3. **Han/CJK leak check:** Strip explicit origin-note spans matching `\(gốc:\s*[^)]+\)` and inline code spans `` `[^`]+` `` before scanning for CJK Unified Ideographs (`[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]`). Any remaining Han character is a hard **error** reporting the line number and matched snippet.
4. **Markdown table count parity:** Count table separator lines (`^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$`) in source and target; mismatch is a hard **error**.
5. **External URL preservation:** Extract all `https?://[^\s)>\]"']+` (trimming trailing punctuation `.,;:`) from source and target; any source URL missing from target is a hard **error**.
6. **Relative internal link check:** For every Markdown link `[label](href)` in target where `href` does not start with `http://`, `https://`, `mailto:`, or `#`, strip `#anchor` and verify `(target_file.parent / href).resolve()` exists; missing file is a hard **error**.
7. **Truncation & bloat check:** Compare non-whitespace char counts (`len_vi / len_src`): `< 0.9` is a hard **error** (truncated/dropped content); `> 5.5` is a **warning** (possible bloat/added commentary). For `vi/README.md` (which embeds the auto-generated progress table), check `< 0.7` only and skip the upper bloat warning. For untranslated stub files containing `<!-- AUTO-STUB -->`, skip source-parity rules 4, 5, 7, 8 while still enforcing rules 1, 2, 3, 6.
8. **Soft structural warnings:** Warn if source contains `万` and target contains none of `0.000`, `000`, `nghìn`, `triệu`, `tỷ`, `vạn`; warn on non-founder chapters if H2/H3 heading count differs from source by `> 2`.

- [ ] **Step 1: Write the failing tests in `tests/test_validate_vi.py` (covering Review Focus #4)**

```python
import tempfile
import unittest
from pathlib import Path
from scripts.validate_vi import validate_file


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
                "# 测试标题\n\n" + ("这是一段很长的中文业务分析内容，用来测试截断检测和表格校验。" * 10)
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests/test_validate_vi.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts.validate_vi'`

- [ ] **Step 3: Implement `scripts/validate_vi.py`**

Implement `ValidationResult`, `validate_file`, `validate_all`, and the CLI matching the exact signatures and 8 validation rules above.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python3 -m unittest tests/test_validate_vi.py -v`
Expected: All 3 tests PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/validate_vi.py tests/test_validate_vi.py
git commit -m "feat: add automated Vietnamese translation QA validator"
```

---

### Task 4: Idempotent Vietnamese TOC & Progress Builder (`scripts/build_toc.py`)

**Files:**
- Create: `scripts/build_toc.py`
- Test: `tests/test_build_toc.py`

**Interfaces:**
- Consumes (`scripts/catalog.py`, `scripts/progress.py`, `scripts/validate_vi.py`): `BOOKS`, `discover_sources`, `scan_state`, `load_state`, `STUB_MARKER`
- Produces (`scripts/build_toc.py`):
  - `PROGRESS_START = "<!-- AUTO-PROGRESS:START -->"` / `PROGRESS_END = "<!-- AUTO-PROGRESS:END -->"`
  - `TOC_START = "<!-- AUTO-TOC:START -->"` / `TOC_END = "<!-- AUTO-TOC:END -->"`
  - `FEATURED_START = "<!-- AUTO-FEATURED:START -->"` / `FEATURED_END = "<!-- AUTO-FEATURED:END -->"`
  - `extract_h1(path: Path) -> str` — returns first `# ` heading text (stripped of leading `# `)
  - `build_all_tocs(repo_root: Path) -> list[Path]` — runs `scan_state(repo_root)` first, then deterministically writes/updates:
    1. `vi/cam-nang-kiem-tien-lap-trinh-vien/README.md`: full managed file listing every existing translated chapter (`ch####.md`) in order with clickable relative link `[<H1>](ch####.md)` and status badge (`✅ Đã duyệt`, `🔍 Chờ đọc & góp ý`, `⚠️ Bản gốc đã đổi`), plus counts and note on total remaining chapters.
    2. `vi/goc-tam-su-founder/README.md`: preserves any translated `awesome-startup` prose outside `AUTO-TOC` markers (creating a clean stub header containing `<!-- AUTO-STUB -->` if the file does not yet exist) and renders the translated Q&A list inside `AUTO-TOC` markers.
    3. `vi/README.md` (if it exists): updates the `AUTO-PROGRESS` block (table of both books with Total / Đã dịch / Đã duyệt / Cần cập nhật / Còn lại + fixed reference exchange rates `1 ¥ ≈ 3.500 VND`, `1 $ ≈ 25.500 VND` + links to both book TOCs, `STYLE_GUIDE.md`, `GLOSSARY.md`) AND updates the `AUTO-FEATURED` block for featured chapters `ch0443`–`ch0446` (rendering plain text *"chưa dịch"* when absent on disk, switching automatically to clickable relative link `cam-nang-kiem-tien-lap-trinh-vien/ch044X.md` once translated so there are NEVER broken links).
  - CLI (`python3 scripts/build_toc.py`): `--repo-root PATH`.

- [ ] **Step 1: Write the failing tests in `tests/test_build_toc.py` (covering Review Focus #3 & #5)**

```python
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
            (vi_hb / "ch0001.md").write_text("# Chương 0001: Đập vỡ tư duy kỹ thuật\n\nNội dung mở đầu rất chi tiết.\n", encoding="utf-8")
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
            self.assertTrue(all(r.ok for r in all_results), [(r.target_relpath, r.errors) for r in all_results])

            # Deleting ch0001 removes it cleanly from TOC on next build
            (vi_hb / "ch0001.md").unlink()
            build_all_tocs(root)
            updated_hb = (vi_hb / "README.md").read_text(encoding="utf-8")
            self.assertNotIn("ch0001.md", updated_hb)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python3 -m unittest tests/test_build_toc.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts.build_toc'`

- [ ] **Step 3: Implement `scripts/build_toc.py`**

Implement `extract_h1`, marker replacement helper, `build_all_tocs`, and CLI matching the exact interface above. Replace content strictly between `START` and `END` markers (appending the marker block if absent in `vi/goc-tam-su-founder/README.md`).

- [ ] **Step 4: Run full unit test suite to verify everything passes**

Run: `python3 -m unittest discover -s tests -v`
Expected: All tests across `test_catalog.py`, `test_progress.py`, `test_validate_vi.py`, `test_build_toc.py` PASS

- [ ] **Step 5: Commit**

```bash
git add scripts/build_toc.py tests/test_build_toc.py
git commit -m "feat: add idempotent Vietnamese TOC and progress generator"
```

---

### Task 5: Batch 0 Foundation — Style Guide, Corpus Glossary, Vietnamese README & Push

**Files:**
- Create: `vi/STYLE_GUIDE.md`
- Create: `vi/GLOSSARY.md`
- Create: `vi/README.md`
- Create: `README_vi.md`
- Create (generated): `vi/progress.json`, `vi/cam-nang-kiem-tien-lap-trinh-vien/README.md`, `vi/goc-tam-su-founder/README.md`

**Interfaces:**
- Consumes: `scripts/progress.py`, `scripts/validate_vi.py`, `scripts/build_toc.py`, `README.md`
- Produces:
  - `vi/STYLE_GUIDE.md` containing: reader persona, voice rules, Lựa chọn 1 localization rules, fixed exchange rates (`1 ¥ ≈ 3.500 VND`, `1 $ ≈ 25.500 VND`), Markdown H1 & founder Q&A templates, the 6-step Batch-3 runbook (including upstream `XiaomingX` sync workflow), and `## Nhật ký điều chỉnh` section.
  - `vi/GLOSSARY.md` containing: structured tables of ~45 highest-frequency recurring Chinese business terms & Chinese platforms from the repo (verified earlier: `转化`, `北极星指标`, `痛点`, `回本周期`, `避坑`, `引流`, `毛利`, `副业`, `公域/私域`, `获客`, `垂直/赛道`, `变现`, `留存`, `交付`, `闭环`, `冷启动`, `客单价`, `复购`, `出海/跨境`, `刚需`, `信息差`, `护城河`, `备案`, `卖铲子`, `套壳站`, `二清`, `中转站`, plus platforms `微信`, `小红书`, `抖音`, `知乎`, `小程序`, `公众号`, `B站`, `闲鱼`, `掘金`, `飞书`, `淘宝`, `企业微信/企微`, `百度`, `快手`, `知识星球`) with standard Vietnamese rendering and short explanatory note, plus `## Nhật ký thuật ngữ bổ sung`.
  - `vi/README.md` (complete faithful Vietnamese translation of `README.md` with `AUTO-PROGRESS` and `AUTO-FEATURED` marker blocks; preserves all 31 external CSDN/Juejin links and 6 GitHub resource links).
  - `README_vi.md` (concise Vietnamese landing page at root pointing into `vi/README.md`, `vi/cam-nang-kiem-tien-lap-trinh-vien/README.md`, `vi/goc-tam-su-founder/README.md`, without touching root `README.md`).

- [ ] **Step 1: Author `vi/STYLE_GUIDE.md` and `vi/GLOSSARY.md`**

Write both documents in crisp, natural Vietnamese directly reflecting Section 5.4 & 5.5 of the spec and the corpus term table listed in `Interfaces`.

- [ ] **Step 2: Translate `README.md` → `vi/README.md` and create `README_vi.md`**

Read `README.md` in full (`lines 1–124`), translate every section naturally into `vi/README.md` keeping all external URLs intact, embed `<!-- AUTO-PROGRESS:START -->` / `<!-- AUTO-PROGRESS:END -->` near the top and `<!-- AUTO-FEATURED:START -->` / `<!-- AUTO-FEATURED:END -->` for the 4 featured chapters (`ch0443`–`ch0446`). Create root `README_vi.md` linking cleanly to `vi/README.md` and both book directories.

- [ ] **Step 3: Initialize state, generate TOCs, and run full verification gate**

Run:
```bash
python3 -m scripts.progress --scan
python3 -m scripts.progress --mark-translated vi/README.md --auto-approve
python3 -m scripts.build_toc
python3 -m scripts.validate_vi --all
python3 -m unittest discover -s tests -v
git diff --name-only README.md 程序员的副业赚钱宝典 创业者早期的烦恼树洞
```
Expected: `validate_vi --all` PASS (0 errors), all unit tests PASS, `git diff` on original Chinese files is empty, and `python3 -m scripts.progress --next 3` returns `ch0001.md`, `ch0002.md`, `ch0003.md`.

- [ ] **Step 4: Commit and push Batch 0 to `origin/main`**

```bash
git add README_vi.md vi/STYLE_GUIDE.md vi/GLOSSARY.md vi/README.md vi/progress.json vi/cam-nang-kiem-tien-lap-trinh-vien/README.md vi/goc-tam-su-founder/README.md
git commit -m "feat(vi): initialize translation foundation, glossary, and Vietnamese README (Batch 0)"
git pull --rebase origin main
git push origin main
```
Expected: push succeeds cleanly on `origin/main`.

---

### Task 6: Execute Batch 1 (`ch0001`–`ch0003`) & Pause for Reader Feedback

**Files:**
- Create: `vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md`
- Create: `vi/cam-nang-kiem-tien-lap-trinh-vien/ch0002.md`
- Create: `vi/cam-nang-kiem-tien-lap-trinh-vien/ch0003.md`
- Modify: `vi/progress.json`, `vi/cam-nang-kiem-tien-lap-trinh-vien/README.md`, `vi/README.md`, and `vi/GLOSSARY.md` (if new recurring terms appear)

**Interfaces:**
- Consumes: `vi/STYLE_GUIDE.md`, `vi/GLOSSARY.md`, `scripts/progress.py`, `scripts/validate_vi.py`, `scripts/build_toc.py`
- Produces: First 3 translated chapters (`ch0001`–`ch0003`) marked `awaiting_review`, validated, TOC-indexed, committed, and pushed to `origin/main` — then **STOP** and present clickable links + 1-line summaries for reader review before translating `ch0004`–`ch0006`.

- [ ] **Step 1: Select Batch 1 via `progress.py`**

Run: `python3 -m scripts.progress --next 3`
Expected: Exit code `0`, lists `程序员的副业赚钱宝典/ch0001.md`, `ch0002.md`, `ch0003.md`.

- [ ] **Step 2: Read source chapters `ch0001.md`–`ch0003.md` and translate into `vi/cam-nang-kiem-tien-lap-trinh-vien/`**

Read `vi/STYLE_GUIDE.md`, `vi/GLOSSARY.md`, and the 3 Chinese source files in full. Translate all 3 chapters following Lựa chọn 1 (natural Vietnamese for a tech engineer, consistent glossary terms, brief parenthetical notes for China-specific concepts, rough VND equivalents on major monetary figures, clean `# Chương 000X: ...` H1). Append any newly encountered recurring terms to `vi/GLOSSARY.md`.

- [ ] **Step 3: Run QA gate, update progress to `awaiting_review`, and rebuild TOCs**

Run:
```bash
python3 -m scripts.validate_vi vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md vi/cam-nang-kiem-tien-lap-trinh-vien/ch0002.md vi/cam-nang-kiem-tien-lap-trinh-vien/ch0003.md
python3 -m scripts.progress --mark-translated vi/cam-nang-kiem-tien-lap-trinh-vien/ch0001.md vi/cam-nang-kiem-tien-lap-trinh-vien/ch0002.md vi/cam-nang-kiem-tien-lap-trinh-vien/ch0003.md
python3 -m scripts.build_toc
python3 -m scripts.validate_vi --all
```
Expected: All files pass with 0 errors. Verify `python3 -m scripts.progress --next 3` now exits with code `2` (batch guard active!).

- [ ] **Step 4: Commit and push Batch 1 to `origin/main`**

```bash
git add vi/
git commit -m "feat(vi): translate Batch 1 (ch0001-ch0003)"
git push origin main
```
Expected: Push succeeds cleanly to `origin/main`; `git status` is clean.

- [ ] **Step 5: Hand over Batch 1 to reader and STOP**

Present clickable links to `ch0001.md`, `ch0002.md`, `ch0003.md` (and `vi/README.md`), 1-line topic summaries, newly added glossary terms (if any), and current progress (`3 / 444 chương — Cẩm nang kiếm tiền`), then stop and wait for reader feedback before approving Batch 1 (`--approve-current`) and starting Batch 2 (`ch0004`–`ch0006`).
