import argparse
import subprocess
from pathlib import Path

from core.types import Stage, StageContext, StageResult, StageStatus
from core.workspace import cleanup_workspace, prepare_workspace
from stages.baseline import BaselineStage
from stages.openrewrite import OpenRewriteStage


def execute_and_record(stage: Stage, ctx: StageContext) -> StageResult:
    """Run a stage and act as the central hook for timing and metrics."""
    # TODO: Add timing and SQLite persistence here
    return stage.run(ctx)


def run_repo(
    repo: str,
    base_commit: str,
    run_dir: Path,
    keep_repo: bool = True,
) -> StageStatus:
    """Execute the migration pipeline for a single repository."""
    slug = repo.replace("/", "__")
    artifacts_dir = (run_dir / slug / "artifacts").resolve()
    repo_root = (run_dir / slug / "repo").resolve()
    artifacts_dir.mkdir(parents=True, exist_ok=True)

    try:
        try:
            project_dir = prepare_workspace(repo, base_commit, repo_root)
        except subprocess.CalledProcessError as exc:
            error_log = artifacts_dir / "00_workspace_error.log"
            error_log.write_text(exc.stdout or str(exc), encoding="utf-8")
            return StageStatus.ERROR
        except FileNotFoundError as exc:
            error_log = artifacts_dir / "00_workspace_error.log"
            error_log.write_text(str(exc), encoding="utf-8")
            return StageStatus.ERROR

        ctx = StageContext(
            repo=repo,
            project_dir=project_dir,
            artifacts_dir=artifacts_dir,
        )

        # 1. Baseline verification (Java 8 build + tests)
        baseline_res = execute_and_record(BaselineStage(), ctx)
        if baseline_res.status != StageStatus.OK:
            return baseline_res.status

        # 2. Rule-based modernization (OpenRewrite)
        openrewrite_res = execute_and_record(OpenRewriteStage(), ctx)
        if openrewrite_res.status != StageStatus.OK:
            return openrewrite_res.status

        return StageStatus.OK
    finally:
        if not keep_repo:
            cleanup_workspace(repo_root)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run pipeline for a single repository.")
    parser.add_argument("repo", help="GitHub repository in 'owner/name' format")
    parser.add_argument("base_commit", help="Git commit SHA to check out")
    parser.add_argument(
        "--run-dir",
        type=Path,
        default=Path("runs/manual"),
        help="Output directory for logs and workspaces",
    )
    parser.add_argument(
        "--cleanup",
        action="store_true",
        help="Delete cloned repository after execution",
    )
    args = parser.parse_args()

    status = run_repo(
        repo=args.repo,
        base_commit=args.base_commit,
        run_dir=args.run_dir,
        keep_repo=not args.cleanup,
    )
    print(f"{args.repo} @ {args.base_commit}: {status.value}")
    return 0 if status == StageStatus.OK else 1


if __name__ == "__main__":
    raise SystemExit(main())
