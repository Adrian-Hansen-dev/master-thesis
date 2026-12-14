import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

from core.types import StageStatus
from pipeline.run_repo import run_repo


def load_dataset(csv_path: Path) -> list[tuple[str, str]]:
    """Read (repo, base_commit) pairs from a dataset CSV file."""
    with csv_path.open(newline="", encoding="utf-8") as handle:
        rows: list[tuple[str, str]] = []
        for row in csv.DictReader(handle):
            repo = (row.get("repo") or "").strip()
            base_commit = (row.get("base_commit") or "").strip()
            if repo and base_commit:
                rows.append((repo, base_commit))
        return rows


def run_dataset(
    csv_path: Path,
    run_dir: Path,
    keep_repos: bool = False,
) -> int:
    """Run the pipeline across all repositories in `csv_path`."""
    if not csv_path.is_file():
        print(f"Error: Dataset CSV not found: {csv_path}", file=sys.stderr)
        return 3

    entries = load_dataset(csv_path)
    if not entries:
        print(f"Warning: No repositories found in {csv_path}")
        return 0

    total = len(entries)
    counts: Counter[StageStatus] = Counter()

    print("=" * 60)
    print(f"Dataset Runner: {csv_path} ({total} repositories)")
    print(f"Run directory:  {run_dir.resolve()}")
    print("=" * 60)

    for idx, (repo, base_commit) in enumerate(entries, start=1):
        print(f"\n[{idx}/{total}] {repo} @ {base_commit}")
        status = run_repo(
            repo=repo,
            base_commit=base_commit,
            run_dir=run_dir,
            keep_repo=keep_repos or total == 1,
        )
        counts[status] += 1
        print(f"-> {status.value}")

    print("\n" + "=" * 60)
    print("DATASET SUMMARY")
    print("=" * 60)
    print(f"Total: {total}")
    for status in StageStatus:
        print(f"  {status.value:<8}: {counts[status]}")
    print("=" * 60)

    return 0 if counts[StageStatus.OK] == total else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Run pipeline over a CSV dataset.")
    parser.add_argument(
        "csv_path",
        nargs="?",
        type=Path,
        default=Path("dataset/test.csv"),
        help="Path to dataset CSV (default: dataset/test.csv)",
    )
    parser.add_argument(
        "--run-dir",
        type=Path,
        default=Path("runs/baseline"),
        help="Directory for run outputs (default: runs/baseline)",
    )
    parser.add_argument(
        "--keep-repos",
        action="store_true",
        help="Keep cloned repositories even when running multiple repos",
    )
    args = parser.parse_args()
    return run_dataset(args.csv_path, args.run_dir, keep_repos=args.keep_repos)


if __name__ == "__main__":
    raise SystemExit(main())
