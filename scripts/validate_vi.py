"""Automated QA validator for Vietnamese translation files."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.catalog import BOOKS, SourceItem, discover_sources, normalize_relpath, target_to_source
from scripts.progress import load_state

STUB_MARKER = "<!-- AUTO-STUB -->"
VN_ADAPT_START = "<!-- VN-ADAPTATION:START -->"
VN_ADAPT_END = "<!-- VN-ADAPTATION:END -->"

_HAN_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")
_ORIGIN_NOTE_RE = re.compile(r"\([^()]*\bgốc:\s*[^()]+\)", re.IGNORECASE)
_INLINE_CODE_RE = re.compile(r"`[^`]+`")
_TABLE_SEP_RE = re.compile(r"^\s*\|?(?:\s*:?-{3,}:?\s*\|)+\s*:?-{3,}:?\s*\|?\s*$", re.MULTILINE)
_URL_RE = re.compile(r"https?://[^\s)>\]\"']+")
_MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
_HANDBOOK_H1_RE = re.compile(r"^# Chương \d{4}(?: — [^:]+)?:\s+.+")
_RAW_CH_SUFFIX_RE = re.compile(r"\(ch\d+\.md\)", re.IGNORECASE)
_FOUNDER_H1_RE = re.compile(r"^# Bài \d{2,4}:\s+.+")
_SUBHEADING_RE = re.compile(r"^#{2,3}\s+", re.MULTILINE)
_WAN_VI_RE = re.compile(r"0\.000|000|nghìn|triệu|tỷ|vạn", re.IGNORECASE)
_AUTO_PROGRESS_BLOCK_RE = re.compile(
    r"<!-- AUTO-PROGRESS:START -->.*?<!-- AUTO-PROGRESS:END -->",
    re.DOTALL,
)
_VN_ADAPT_BLOCK_RE = re.compile(
    r"<!-- VN-ADAPTATION:START -->.*?<!-- VN-ADAPTATION:END -->",
    re.DOTALL,
)


@dataclass
class ValidationResult:
    target_relpath: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0


def _extract_urls(text: str) -> set[str]:
    return {m.group(0).rstrip(".,;:!?") for m in _URL_RE.finditer(text)}


def _non_ws_len(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def _check_headings(
    item: SourceItem,
    dst_text: str,
    is_stub: bool,
    src_text: str | None,
    errors: list[str],
) -> None:
    first_nonempty = next((line.strip() for line in dst_text.splitlines() if line.strip()), "")
    filename = Path(item.target_relpath).name

    if item.book == "handbook" and filename.startswith("ch"):
        if not _HANDBOOK_H1_RE.match(first_nonempty):
            errors.append(
                f"Invalid handbook H1 (expected '# Chương XXXX: ...'): {first_nonempty!r}"
            )
        if _RAW_CH_SUFFIX_RE.search(first_nonempty):
            errors.append(f"Raw source filename suffix left in H1: {first_nonempty!r}")
    elif item.book == "founder" and filename.startswith("ch"):
        if not _FOUNDER_H1_RE.match(first_nonempty):
            errors.append(
                f"Invalid founder H1 (expected '# Bài XX: ...'): {first_nonempty!r}"
            )
        is_qa_source = src_text is None or ("网友投稿：" in src_text or "回复：" in src_text)
        if not is_stub and is_qa_source:
            if not re.search(r"^## Câu hỏi\s*$", dst_text, re.MULTILINE):
                errors.append("Missing required section heading: '## Câu hỏi'")
            if not re.search(r"^## Trả lời\s*$", dst_text, re.MULTILINE):
                errors.append("Missing required section heading: '## Trả lời'")
    else:
        if not re.match(r"^#\s+.+", first_nonempty):
            errors.append(f"Missing leading H1 heading '# ...': {first_nonempty!r}")


def _check_han_leaks(dst_text: str, errors: list[str]) -> None:
    for lineno, line in enumerate(dst_text.splitlines(), start=1):
        cleaned = _ORIGIN_NOTE_RE.sub("", line)
        cleaned = _INLINE_CODE_RE.sub("", cleaned)
        matches = _HAN_RE.findall(cleaned)
        if matches:
            snippet = ", ".join(matches[:5])
            errors.append(f"Line {lineno}: unintended Han/CJK character(s) found: {snippet}")


def _check_relative_links(target_file: Path, dst_text: str, errors: list[str]) -> None:
    for match in _MD_LINK_RE.finditer(dst_text):
        raw_href = match.group(1).strip()
        if not raw_href or raw_href.startswith(("http://", "https://", "mailto:", "#")):
            continue
        href = raw_href.split()[0].strip("<>")
        path_part = href.split("#", 1)[0]
        if not path_part:
            continue
        resolved = (target_file.parent / path_part).resolve()
        if not resolved.exists():
            errors.append(f"Broken relative link: {raw_href}")


def validate_file(repo_root: Path, target_path: Path) -> ValidationResult:
    root = repo_root.resolve()
    try:
        target_rel = normalize_relpath(root, target_path)
    except ValueError:
        return ValidationResult(target_relpath=str(target_path), errors=[f"Path outside repository: {target_path}"])

    target_file = root / target_rel
    result = ValidationResult(target_relpath=target_rel)

    if not target_file.is_file():
        result.errors.append(f"Target file does not exist: {target_rel}")
        return result

    try:
        dst_text = target_file.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        result.errors.append(f"Invalid UTF-8 encoding: {exc}")
        return result

    if not dst_text.strip():
        result.errors.append("Target file is empty")
        return result

    item = target_to_source(root, target_file)
    is_stub = STUB_MARKER in dst_text
    src_text: str | None = None
    if item is not None:
        src_file = root / item.source_relpath
        if src_file.is_file():
            src_text = src_file.read_text(encoding="utf-8")
        _check_headings(item, dst_text, is_stub, src_text, result.errors)
    else:
        first_nonempty = next((line.strip() for line in dst_text.splitlines() if line.strip()), "")
        if not re.match(r"^#\s+.+", first_nonempty):
            result.errors.append(f"Missing leading H1 heading '# ...': {first_nonempty!r}")

    _check_han_leaks(dst_text, result.errors)
    _check_relative_links(target_file, dst_text, result.errors)

    has_vn_start = VN_ADAPT_START in dst_text
    has_vn_end = VN_ADAPT_END in dst_text
    if has_vn_start != has_vn_end:
        result.errors.append("Unmatched VN-ADAPTATION marker block (missing START or END)")

    if item is None or is_stub:
        return result

    if src_text is None:
        result.errors.append(f"Source file missing: {item.source_relpath}")
        return result

    dst_for_parity = _VN_ADAPT_BLOCK_RE.sub("", dst_text)
    if item.book == "root":
        dst_for_parity = _AUTO_PROGRESS_BLOCK_RE.sub("", dst_for_parity)

    src_tables = len(_TABLE_SEP_RE.findall(src_text))
    dst_tables = len(_TABLE_SEP_RE.findall(dst_for_parity))
    if src_tables != dst_tables:
        result.errors.append(
            f"Markdown table count mismatch: source has {src_tables}, translation has {dst_tables}"
        )

    missing_urls = sorted(_extract_urls(src_text) - _extract_urls(dst_text))
    for url in missing_urls:
        result.errors.append(f"Missing external URL from source: {url}")

    src_len = _non_ws_len(src_text)
    dst_len = _non_ws_len(dst_for_parity)
    if src_len > 0:
        ratio = dst_len / src_len
        min_ratio = 0.7 if item.book == "root" else 0.9
        if ratio < min_ratio:
            result.errors.append(
                f"Low length ratio ({ratio:.2f} < {min_ratio:.2f}); possible truncated/dropped translation"
            )
        elif item.book != "root" and ratio > 5.5:
            result.warnings.append(
                f"High length ratio ({ratio:.2f} > 5.50); check for unintended extra commentary"
            )

    if "万" in src_text and not _WAN_VI_RE.search(dst_text):
        result.warnings.append(
            "Source mentions '万' (10,000 unit) but translation has no large-number marker (000/nghìn/triệu/tỷ/vạn)"
        )

    if item.book != "founder":
        src_subs = len(_SUBHEADING_RE.findall(src_text))
        dst_subs = len(_SUBHEADING_RE.findall(dst_for_parity))
        if abs(src_subs - dst_subs) > 2:
            result.warnings.append(
                f"Subheading (H2/H3) count drifted: source={src_subs}, translation={dst_subs}"
            )

    return result


def validate_all(repo_root: Path) -> list[ValidationResult]:
    root = repo_root.resolve()
    _ = load_state(root)  # ensures state module contract compatibility
    results: list[ValidationResult] = []
    seen: set[str] = set()
    for item in discover_sources(root):
        dst_file = root / item.target_relpath
        if dst_file.is_file():
            results.append(validate_file(root, dst_file))
            seen.add(item.target_relpath)
    extra_targets = ["README_vi.md", *(book.toc_relpath for book in BOOKS)]
    for rel in extra_targets:
        if rel in seen:
            continue
        extra_file = root / rel
        if extra_file.is_file():
            results.append(validate_file(root, extra_file))
            seen.add(rel)
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Vietnamese translated markdown files.")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd(), help="Repository root directory.")
    parser.add_argument("--all", dest="validate_all_flag", action="store_true", help="Validate all existing translated files.")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as errors.")
    parser.add_argument("targets", nargs="*", help="Specific target markdown file(s) to validate.")
    args = parser.parse_args(argv)

    root = args.repo_root.resolve()
    if args.validate_all_flag:
        results = validate_all(root)
    elif args.targets:
        results = [validate_file(root, Path(t)) for t in args.targets]
    else:
        parser.error("Provide --all or at least one target file path.")

    failed = 0
    for res in results:
        has_fail = (not res.ok) or (args.strict and bool(res.warnings))
        status = "FAIL" if has_fail else "PASS"
        print(f"[{status}] {res.target_relpath}")
        for err in res.errors:
            print(f"  ERROR: {err}")
        for warn in res.warnings:
            print(f"  WARN:  {warn}")
        if has_fail:
            failed += 1

    print(f"Validated {len(results)} file(s): {len(results) - failed} passed, {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
