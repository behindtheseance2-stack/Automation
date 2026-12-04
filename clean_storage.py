import argparse
from datetime import datetime
import hashlib
from pathlib import Path
import shutil
import time

CACHE_DIRS = [
    Path.home() / ".cache",
]

SAFE_TEMP_DIRS = [
    Path.home() / "automation",
]

TEMP_EXTENSIONS = {".tmp", ".log", ".bak"}
MIN_FREE_PERCENT = 15.0
OLDER_THAN_DAYS = 7


def get_free_percent(path: Path) -> float:
    usage = shutil.disk_usage(path)
    return (usage.free / usage.total) * 100 if usage.total else 100.0


def file_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def clean_cache_and_temps(apply: bool) -> int:
    cutoff = time.time() - (OLDER_THAN_DAYS * 86400)
    freed = 0

    for folder in CACHE_DIRS:
        if not folder.exists():
            continue
        for item in folder.rglob("*"):
            if item.is_file():
                try:
                    st = item.stat()
                    if st.st_mtime < cutoff:
                        if apply:
                            item.unlink()
                        freed += st.st_size
                except OSError:
                    continue

    for folder in SAFE_TEMP_DIRS:
        if not folder.exists():
            continue
        for item in folder.rglob("*"):
            if item.is_file() and item.suffix.lower() in TEMP_EXTENSIONS:
                # Keep active cleanup_log.txt
                if item.name == "cleanup_log.txt":
                    continue
                try:
                    st = item.stat()
                    if st.st_mtime < cutoff:
                        if apply:
                            item.unlink()
                        freed += st.st_size
                except OSError:
                    continue

    return freed


def find_duplicates_report(scan_dir: Path, report_path: Path) -> int:
    if not scan_dir.exists():
        return 0

    by_size: dict[int, list[Path]] = {}
    for p in scan_dir.rglob("*"):
        if p.is_file():
            try:
                by_size.setdefault(p.stat().st_size, []).append(p)
            except OSError:
                continue

    duplicates_found = 0
    lines = [f"Duplicate scan for: {scan_dir} ({datetime.now().isoformat()})\n"]

    for size, paths in by_size.items():
        if size == 0 or len(paths) < 2:
            continue
        by_hash: dict[str, list[Path]] = {}
        for p in paths:
            try:
                by_hash.setdefault(file_sha256(p), []).append(p)
            except OSError:
                continue

        for digest, dupes in by_hash.items():
            if len(dupes) > 1:
                duplicates_found += len(dupes) - 1
                lines.append(f"\n[SHA256: {digest[:16]}... | {size} bytes]\n")
                for d in dupes:
                    lines.append(f"  - {d}\n")

    report_path.write_text("".join(lines), encoding="utf-8")
    return duplicates_found


def main():
    parser = argparse.ArgumentParser(description="Safe cache/temp cleaner + duplicate finder")
    parser.add_argument("--apply", action="store_true", help="Delete eligible cache/temp files when space is low")
    parser.add_argument("--scan-dupes", type=str, help="Folder path to scan for exact duplicate files (report only)")
    args = parser.parse_args()

    free_pct = get_free_percent(Path.home())
    print(f"Free space: {free_pct:.1f}% (threshold: {MIN_FREE_PERCENT}%)")

    if free_pct < MIN_FREE_PERCENT:
        freed = clean_cache_and_temps(apply=args.apply)
        mode = "Deleted" if args.apply else "Would free (dry-run)"
        msg = f"{datetime.now().isoformat()} | {mode}: {freed / (1024*1024):.2f} MB"
        print(msg)
        with open("cleanup_log.txt", "a", encoding="utf-8") as log:
            log.write(msg + "\n")
    else:
        print("Storage is above threshold; skipping cache/temp cleanup.")

    if args.scan_dupes:
        report = Path.home() / "automation" / "duplicates_report.txt"
        count = find_duplicates_report(Path(args.scan_dupes), report)
        print(f"Found {count} duplicate file(s). Report saved to {report}")


if __name__ == "__main__":
    main()
