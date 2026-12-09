"""Shared catalog for Chinese source files and Vietnamese target mappings."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

_CHAPTER_RE = re.compile(r"^ch(\d+)(?:-[a-z0-9_-]+)?\.md$", re.IGNORECASE)


@dataclass(frozen=True)
class BookSpec:
    key: str
    source_dir: str
    target_dir: str
    title_vi: str
    toc_relpath: str


@dataclass(frozen=True)
class SourceItem:
    id: str
    book: str
    source_relpath: str
    target_relpath: str
    order: int


BOOKS: tuple[BookSpec, ...] = (
    BookSpec(
        key="handbook",
        source_dir="程序员的副业赚钱宝典",
        target_dir="vi/cam-nang-kiem-tien-lap-trinh-vien",
        title_vi="Cẩm nang kiếm tiền phụ cho lập trình viên",
        toc_relpath="vi/cam-nang-kiem-tien-lap-trinh-vien/README.md",
    ),
    BookSpec(
        key="founder",
        source_dir="创业者早期的烦恼树洞",
        target_dir="vi/goc-tam-su-founder",
        title_vi="Góc tâm sự của Founder giai đoạn đầu",
        toc_relpath="vi/goc-tam-su-founder/README.md",
    ),
)


def _book_file_sort_key(path: Path) -> tuple[int, int, str]:
    name = path.name
    if name == "README.md":
        return (0, 0, name)
    match = _CHAPTER_RE.match(name)
    if match:
        return (1, int(match.group(1)), name)
    return (2, 0, name)


def discover_sources(repo_root: Path) -> list[SourceItem]:
    root = repo_root.resolve()
    items: list[SourceItem] = []

    root_readme = root / "README.md"
    if root_readme.is_file():
        items.append(
            SourceItem(
                id="vi/README.md",
                book="root",
                source_relpath="README.md",
                target_relpath="vi/README.md",
                order=len(items),
            )
        )

    for book in BOOKS:
        src_dir = root / book.source_dir
        if not src_dir.is_dir():
            continue
        md_files = sorted(
            (p for p in src_dir.iterdir() if p.is_file() and p.suffix.lower() == ".md"),
            key=_book_file_sort_key,
        )
        for src_path in md_files:
            source_rel = src_path.relative_to(root).as_posix()
            target_rel = (Path(book.target_dir) / src_path.name).as_posix()
            items.append(
                SourceItem(
                    id=target_rel,
                    book=book.key,
                    source_relpath=source_rel,
                    target_relpath=target_rel,
                    order=len(items),
                )
            )

    return items


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_relpath(repo_root: Path, path: Path) -> str:
    root = repo_root.resolve()
    if path.is_absolute():
        return path.resolve().relative_to(root).as_posix()
    return (root / path).resolve().relative_to(root).as_posix()


def target_to_source(repo_root: Path, target_path: Path) -> SourceItem | None:
    try:
        rel = normalize_relpath(repo_root, target_path)
    except ValueError:
        return None
    for item in discover_sources(repo_root):
        if item.target_relpath == rel:
            return item
    return None
