"""Persistent translation/review progress tracker with upstream SHA-256 sync detection."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.catalog import BOOKS, SourceItem, compute_sha256, discover_sources, normalize_relpath

STATE_RELPATH = "vi/progress.json"
VALID_STATUSES = ("pending", "awaiting_review", "approved", "outdated")


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_state(repo_root: Path) -> dict:
    state_path = repo_root.resolve() / STATE_RELPATH
    if not state_path.is_file():
        return {"version": 1, "updated_at": _utc_now(), "items": {}}
    return json.loads(state_path.read_text(encoding="utf-8"))


def save_state(repo_root: Path, state: dict) -> None:
    state_path = repo_root.resolve() / STATE_RELPATH
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state["version"] = 1
    state["updated_at"] = _utc_now()
    payload = json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    state_path.write_text(payload, encoding="utf-8")


def scan_state(repo_root: Path) -> dict:
    root = repo_root.resolve()
    sources = discover_sources(root)
    state = load_state(root)
    old_items: dict = state.get("items", {})
    new_items: dict = {}

    new_files: list[str] = []
    outdated_files: list[str] = []
    missing_targets: list[str] = []

    for item in sources:
        prev = old_items.get(item.target_relpath)
        src_path = root / item.source_relpath
        dst_path = root / item.target_relpath

        if prev is None:
            entry = {
                "book": item.book,
                "source": item.source_relpath,
                "status": "pending",
                "source_sha256": None,
                "translated_at": None,
                "approved_at": None,
            }
            new_files.append(item.target_relpath)
        else:
            entry = {
                "book": item.book,
                "source": item.source_relpath,
                "status": prev.get("status", "pending"),
                "source_sha256": prev.get("source_sha256"),
                "translated_at": prev.get("translated_at"),
                "approved_at": prev.get("approved_at"),
            }
            if entry["status"] not in VALID_STATUSES:
                entry["status"] = "pending"

            if entry["status"] in ("awaiting_review", "approved", "outdated"):
                if not dst_path.is_file():
                    entry["status"] = "pending"
                    entry["source_sha256"] = None
                    entry["translated_at"] = None
                    entry["approved_at"] = None
                    missing_targets.append(item.target_relpath)
                else:
                    current_hash = compute_sha256(src_path)
                    if entry["source_sha256"] != current_hash:
                        entry["status"] = "outdated"
                        outdated_files.append(item.target_relpath)

        new_items[item.target_relpath] = entry

    state_path = root / STATE_RELPATH
    if not state_path.is_file() or state.get("version") != 1 or new_items != old_items:
        state["items"] = new_items
        save_state(root, state)

    counts = {status: 0 for status in VALID_STATUSES}
    for entry in new_items.values():
        counts[entry["status"]] += 1

    return {
        "total": len(new_items),
        **counts,
        "new_files": new_files,
        "outdated_files": outdated_files,
        "missing_targets": missing_targets,
    }


def _matches_book(item: SourceItem, book: str) -> bool:
    if book == "all":
        return True
    if book == "reading":
        return item.book in ("handbook", "founder")
    return item.book == book


def get_next_batch(
    repo_root: Path,
    count: int = 3,
    book: str = "reading",
    include_outdated: bool = False,
) -> tuple[list[SourceItem], list[str]]:
    root = repo_root.resolve()
    scan_state(root)
    sources = discover_sources(root)
    items_state = load_state(root)["items"]

    blocked = [
        item.target_relpath
        for item in sources
        if item.book != "root" and items_state[item.target_relpath]["status"] == "awaiting_review"
    ]
    if blocked:
        return ([], blocked)

    eligible_statuses = {"pending", "outdated"} if include_outdated else {"pending"}
    selected: list[SourceItem] = []
    for item in sources:
        if not _matches_book(item, book):
            continue
        if items_state[item.target_relpath]["status"] in eligible_statuses:
            selected.append(item)
            if len(selected) >= count:
                break
    return (selected, [])


def mark_translated(
    repo_root: Path,
    target_paths: list[str],
    auto_approve: bool = False,
) -> list[str]:
    root = repo_root.resolve()
    scan_state(root)
    state = load_state(root)
    items_state = state["items"]
    now = _utc_now()
    updated: list[str] = []

    for raw in target_paths:
        rel = normalize_relpath(root, Path(raw))
        if rel not in items_state:
            raise ValueError(f"Target path is not in translation catalog: {rel}")
        dst_path = root / rel
        if not dst_path.is_file():
            raise FileNotFoundError(f"Translated file does not exist: {rel}")
        src_path = root / items_state[rel]["source"]
        entry = items_state[rel]
        entry["source_sha256"] = compute_sha256(src_path)
        entry["translated_at"] = now
        if auto_approve:
            entry["status"] = "approved"
            entry["approved_at"] = now
        else:
            entry["status"] = "awaiting_review"
            entry["approved_at"] = None
        updated.append(rel)

    save_state(root, state)
    return updated


def approve_entries(
    repo_root: Path,
    target_paths: list[str] | None = None,
) -> list[str]:
    root = repo_root.resolve()
    scan_state(root)
    state = load_state(root)
    items_state = state["items"]
    now = _utc_now()
    approved: list[str] = []

    if target_paths is None:
        targets = [
            rel
            for rel, entry in items_state.items()
            if entry["status"] == "awaiting_review"
        ]
    else:
        targets = [normalize_relpath(root, Path(p)) for p in target_paths]

    for rel in targets:
        if rel not in items_state:
            raise ValueError(f"Target path is not in translation catalog: {rel}")
        entry = items_state[rel]
        if entry["status"] != "awaiting_review":
            raise ValueError(f"Cannot approve {rel}: status is '{entry['status']}' (expected 'awaiting_review')")
        if not (root / rel).is_file():
            raise FileNotFoundError(f"Translated file missing on disk: {rel}")
        entry["status"] = "approved"
        entry["approved_at"] = now
        approved.append(rel)

    save_state(root, state)
    return approved


def _format_status(repo_root: Path) -> dict:
    root = repo_root.resolve()
    summary = scan_state(root)
    items_state = load_state(root)["items"]
    by_book: dict[str, dict[str, int]] = {}
    for key in ("root",) + tuple(b.key for b in BOOKS):
        counts = {s: 0 for s in VALID_STATUSES}
        counts["total"] = 0
        by_book[key] = counts
    for entry in items_state.values():
        b = by_book.setdefault(entry["book"], {s: 0 for s in VALID_STATUSES} | {"total": 0})
        b["total"] += 1
        b[entry["status"]] += 1
    return {"summary": summary, "by_book": by_book}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Manage Vietnamese translation progress and 3-chapter batches.")
    parser.add_argument("--repo-root", type=Path, default=Path.cwd(), help="Repository root directory.")
    parser.add_argument("--scan", action="store_true", help="Scan disk, sync hashes, and report summary.")
    parser.add_argument("--status", action="store_true", help="Show per-book progress summary.")
    parser.add_argument("--next", dest="next_count", type=int, metavar="N", help="Return next N chapters to translate.")
    parser.add_argument("--book", choices=("reading", "handbook", "founder", "all"), default="reading")
    parser.add_argument("--include-outdated", action="store_true", help="Include outdated items when selecting --next.")
    parser.add_argument("--mark-translated", nargs="+", metavar="PATH", help="Mark translated target files.")
    parser.add_argument("--auto-approve", action="store_true", help="With --mark-translated, mark directly as approved.")
    parser.add_argument("--approve-current", action="store_true", help="Approve all awaiting_review entries.")
    parser.add_argument("--approve", nargs="+", metavar="PATH", help="Approve specific awaiting_review target files.")
    parser.add_argument("--json", dest="as_json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args(argv)

    repo_root = args.repo_root.resolve()

    if args.mark_translated:
        updated = mark_translated(repo_root, args.mark_translated, auto_approve=args.auto_approve)
        if args.as_json:
            print(json.dumps({"updated": updated, "auto_approve": args.auto_approve}, ensure_ascii=False))
        else:
            status_label = "approved" if args.auto_approve else "awaiting_review"
            print(f"Marked {len(updated)} file(s) as {status_label}:")
            for p in updated:
                print(f"  - {p}")
        return 0

    if args.approve_current or args.approve:
        targets = None if args.approve_current else args.approve
        approved = approve_entries(repo_root, targets)
        if args.as_json:
            print(json.dumps({"approved": approved}, ensure_ascii=False))
        else:
            print(f"Approved {len(approved)} file(s):")
            for p in approved:
                print(f"  - {p}")
        return 0

    if args.next_count is not None:
        items, blocked = get_next_batch(
            repo_root,
            count=args.next_count,
            book=args.book,
            include_outdated=args.include_outdated,
        )
        if blocked:
            if args.as_json:
                print(json.dumps({"blocked": True, "awaiting_review": blocked}, ensure_ascii=False))
            else:
                print("BLOCKED: Previous batch is still awaiting reader review:", file=sys.stderr)
                for p in blocked:
                    print(f"  - {p}", file=sys.stderr)
                print("Run --approve-current once reader confirms to proceed.", file=sys.stderr)
            return 2
        if args.as_json:
            print(
                json.dumps(
                    {
                        "blocked": False,
                        "items": [
                            {
                                "book": i.book,
                                "source": i.source_relpath,
                                "target": i.target_relpath,
                            }
                            for i in items
                        ],
                    },
                    ensure_ascii=False,
                )
            )
        else:
            if not items:
                print("No pending files left for selection.")
            else:
                print(f"Next {len(items)} file(s) [{args.book}]:")
                for i in items:
                    print(f"  {i.source_relpath} -> {i.target_relpath}")
        return 0

    if args.status:
        data = _format_status(repo_root)
        if args.as_json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        else:
            s = data["summary"]
            print(
                f"Total: {s['total']} | Approved: {s['approved']} | "
                f"Awaiting review: {s['awaiting_review']} | Outdated: {s['outdated']} | Pending: {s['pending']}"
            )
            for key, b in data["by_book"].items():
                print(
                    f"  - {key}: {b['approved'] + b['awaiting_review']}/{b['total']} translated "
                    f"(approved={b['approved']}, awaiting_review={b['awaiting_review']}, "
                    f"outdated={b['outdated']}, pending={b['pending']})"
                )
        return 0

    summary = scan_state(repo_root)
    if args.as_json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(
            f"Scanned {summary['total']} source files: "
            f"approved={summary['approved']}, awaiting_review={summary['awaiting_review']}, "
            f"outdated={summary['outdated']}, pending={summary['pending']}"
        )
        if summary["new_files"]:
            print(f"  New source files registered: {len(summary['new_files'])}")
        if summary["outdated_files"]:
            print(f"  Outdated (source changed upstream): {summary['outdated_files']}")
        if summary["missing_targets"]:
            print(f"  Reset to pending (target missing): {summary['missing_targets']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
