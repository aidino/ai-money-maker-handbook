"""Idempotent generator for Vietnamese TOC pages and progress dashboard."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.catalog import BOOKS, BookSpec, SourceItem, discover_sources
from scripts.progress import load_state, scan_state
from scripts.validate_vi import STUB_MARKER

PROGRESS_START = "<!-- AUTO-PROGRESS:START -->"
PROGRESS_END = "<!-- AUTO-PROGRESS:END -->"
TOC_START = "<!-- AUTO-TOC:START -->"
TOC_END = "<!-- AUTO-TOC:END -->"
FEATURED_START = "<!-- AUTO-FEATURED:START -->"
FEATURED_END = "<!-- AUTO-FEATURED:END -->"

_STATUS_BADGES = {
    "approved": "✅ Đã duyệt",
    "awaiting_review": "🔍 Chờ đọc & góp ý",
    "outdated": "⚠️ Bản gốc đã đổi",
    "pending": "📝 Chưa ghi nhận",
}

_FEATURED_CHAPTERS: tuple[tuple[str, str], ...] = (
    ("ch0443.md", "Chương 0443: Xây dựng công cụ AI hỗ trợ sáng tạo ảnh & chữ thu phí thuê bao"),
    ("ch0444.md", "Chương 0444: Dịch vụ cài đặt OpenClaw và Claude Code cho khách hàng để thu phí"),
    ("ch0445.md", "Chương 0445: Xây dựng website giao nhận vận tải quốc tế ăn chênh lệch và phí dịch vụ"),
    ("ch0446.md", "Chương 0446: Dùng Agent tích hợp API quảng cáo quốc tế kiếm hoa hồng cao"),
)


def extract_h1(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return path.stem


def _replace_marker_block(content: str, start_marker: str, end_marker: str, body: str) -> str:
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        re.DOTALL,
    )
    replacement = f"{start_marker}\n{body.rstrip()}\n{end_marker}"
    if pattern.search(content):
        return pattern.sub(lambda _: replacement, content, count=1)
    sep = "\n\n" if content.endswith("\n") else "\n\n"
    return content.rstrip() + sep + replacement + "\n"


def _book_counts(items: list[SourceItem], items_state: dict) -> dict[str, int]:
    counts = {
        "total": len(items),
        "translated": 0,
        "approved": 0,
        "awaiting_review": 0,
        "outdated": 0,
        "pending": 0,
    }
    for item in items:
        status = items_state.get(item.target_relpath, {}).get("status", "pending")
        counts[status] += 1
        if status in ("approved", "awaiting_review", "outdated"):
            counts["translated"] += 1
    return counts


def _render_chapter_list(root: Path, chapter_items: list[SourceItem], items_state: dict) -> str:
    rows: list[str] = []
    for item in chapter_items:
        dst_file = root / item.target_relpath
        if not dst_file.is_file():
            continue
        status = items_state.get(item.target_relpath, {}).get("status", "pending")
        badge = _STATUS_BADGES.get(status, status)
        title = extract_h1(dst_file)
        rows.append(f"- [{title}]({dst_file.name}) — {badge}")
    if not rows:
        return "_Chưa có chương nào được dịch trong mục này._"
    return "\n".join(rows)


def _write_handbook_toc(
    root: Path,
    book: BookSpec,
    book_items: list[SourceItem],
    items_state: dict,
) -> Path:
    counts = _book_counts(book_items, items_state)
    toc_path = root / book.toc_relpath
    toc_path.parent.mkdir(parents=True, exist_ok=True)
    chapter_list = _render_chapter_list(root, book_items, items_state)
    back_line = "- Quay về: [Mục lục tổng](../README.md)\n" if (root / "vi/README.md").is_file() else ""
    content = (
        f"# {book.title_vi}\n\n"
        f"- **Tổng số chương nguồn:** {counts['total']}\n"
        f"- **Đã dịch:** {counts['translated']} / {counts['total']} "
        f"(✅ Đã duyệt: {counts['approved']} | 🔍 Chờ đọc & góp ý: {counts['awaiting_review']} | "
        f"⚠️ Cần cập nhật: {counts['outdated']} | Còn lại: {counts['pending']})\n"
        f"{back_line}\n"
        f"## Mục lục các chương đã dịch\n\n"
        f"{TOC_START}\n{chapter_list}\n{TOC_END}\n"
    )
    toc_path.write_text(content, encoding="utf-8")
    return toc_path


def _write_founder_toc(
    root: Path,
    book: BookSpec,
    book_items: list[SourceItem],
    items_state: dict,
) -> Path:
    toc_path = root / book.toc_relpath
    toc_path.parent.mkdir(parents=True, exist_ok=True)
    qa_items = [i for i in book_items if Path(i.target_relpath).name != "README.md"]
    counts = _book_counts(qa_items, items_state)
    qa_list = _render_chapter_list(root, qa_items, items_state)

    toc_body = (
        f"## Mục lục các bài hỏi-đáp đã dịch ({counts['translated']} / {counts['total']})\n\n"
        f"- ✅ Đã duyệt: {counts['approved']} | 🔍 Chờ đọc & góp ý: {counts['awaiting_review']} | "
        f"⚠️ Cần cập nhật: {counts['outdated']} | Còn lại: {counts['pending']}\n\n"
        f"{qa_list}"
    )

    if toc_path.is_file():
        existing = toc_path.read_text(encoding="utf-8")
        updated = _replace_marker_block(existing, TOC_START, TOC_END, toc_body)
    else:
        back_ref = " Quay về [Mục lục tổng](../README.md)." if (root / "vi/README.md").is_file() else ""
        updated = (
            f"# {book.title_vi}\n\n"
            f"{STUB_MARKER}\n\n"
            f"> Bộ tài nguyên khởi nghiệp và 70 bài hỏi-đáp sẽ được dịch lần lượt theo thứ tự đọc.{back_ref}\n\n"
            f"{TOC_START}\n{toc_body}\n{TOC_END}\n"
        )
    toc_path.write_text(updated, encoding="utf-8")
    return toc_path


def _render_progress_block(root: Path, sources: list[SourceItem], items_state: dict) -> str:
    hb_items = [i for i in sources if i.book == "handbook"]
    fd_items = [i for i in sources if i.book == "founder"]
    hb_c = _book_counts(hb_items, items_state)
    fd_c = _book_counts(fd_items, items_state)
    total_all = hb_c["total"] + fd_c["total"]
    trans_all = hb_c["translated"] + fd_c["translated"]
    appr_all = hb_c["approved"] + fd_c["approved"]
    review_all = hb_c["awaiting_review"] + fd_c["awaiting_review"]
    out_all = hb_c["outdated"] + fd_c["outdated"]
    pend_all = hb_c["pending"] + fd_c["pending"]

    lines = [
        "## Tiến độ dịch & Mục lục nhanh",
        "",
        "| Bộ tài liệu | Tổng | Đã dịch | Đã duyệt | Chờ đọc | Cần cập nhật | Còn lại |",
        "|---|---:|---:|---:|---:|---:|---:|",
        f"| [Cẩm nang kiếm tiền phụ cho lập trình viên](cam-nang-kiem-tien-lap-trinh-vien/README.md) | {hb_c['total']} | {hb_c['translated']} | {hb_c['approved']} | {hb_c['awaiting_review']} | {hb_c['outdated']} | {hb_c['pending']} |",
        f"| [Góc tâm sự của Founder giai đoạn đầu](goc-tam-su-founder/README.md) | {fd_c['total']} | {fd_c['translated']} | {fd_c['approved']} | {fd_c['awaiting_review']} | {fd_c['outdated']} | {fd_c['pending']} |",
        f"| **Tổng cộng (2 bộ sách)** | **{total_all}** | **{trans_all}** | **{appr_all}** | **{review_all}** | **{out_all}** | **{pend_all}** |",
        "",
        "- **Tỷ giá quy đổi tham khảo cố định:** `1 ¥ ≈ 3.500 VND` | `1 $ ≈ 25.500 VND`",
    ]
    ref_links: list[str] = []
    if (root / "vi/STYLE_GUIDE.md").is_file():
        ref_links.append("[Quy chuẩn dịch & Nhật ký góp ý](STYLE_GUIDE.md)")
    if (root / "vi/GLOSSARY.md").is_file():
        ref_links.append("[Bảng thuật ngữ & Nền tảng Trung Quốc](GLOSSARY.md)")
    if ref_links:
        lines.append("- **Tài liệu quy chuẩn:** " + " | ".join(ref_links))
    return "\n".join(lines)


def _render_featured_block(root: Path) -> str:
    hb_dir = root / "vi/cam-nang-kiem-tien-lap-trinh-vien"
    lines: list[str] = []
    for idx, (fname, fallback_title) in enumerate(_FEATURED_CHAPTERS, start=1):
        dst = hb_dir / fname
        if dst.is_file():
            title = extract_h1(dst)
            lines.append(f"{idx}. [{title}](cam-nang-kiem-tien-lap-trinh-vien/{fname})")
        else:
            lines.append(f"{idx}. {fallback_title} *(chưa dịch — sẽ tự gắn link khi dịch tới)*")
    return "\n".join(lines)


def build_all_tocs(repo_root: Path) -> list[Path]:
    root = repo_root.resolve()
    scan_state(root)
    sources = discover_sources(root)
    items_state = load_state(root)["items"]
    written: list[Path] = []

    book_map = {b.key: b for b in BOOKS}
    hb_items = [i for i in sources if i.book == "handbook"]
    fd_items = [i for i in sources if i.book == "founder"]

    written.append(_write_handbook_toc(root, book_map["handbook"], hb_items, items_state))
    written.append(_write_founder_toc(root, book_map["founder"], fd_items, items_state))

    vi_readme = root / "vi/README.md"
    if vi_readme.is_file():
        content = vi_readme.read_text(encoding="utf-8")
        if PROGRESS_START in content and PROGRESS_END in content:
            content = _replace_marker_block(
                content,
                PROGRESS_START,
                PROGRESS_END,
                _render_progress_block(root, sources, items_state),
            )
        if FEATURED_START in content and FEATURED_END in content:
            content = _replace_marker_block(
                content,
                FEATURED_START,
                FEATURED_END,
                _render_featured_block(root),
            )
        vi_readme.write_text(content, encoding="utf-8")
        written.append(vi_readme)

    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build Vietnamese TOC pages and update progress blocks.")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd(), help="Repository root directory.")
    args = parser.parse_args(argv)
    written = build_all_tocs(args.repo_root.resolve())
    for p in written:
        print(f"Updated: {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
