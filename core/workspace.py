import shutil
import subprocess
from pathlib import Path


def prepare_workspace(repo: str, base_commit: str, target_dir: Path) -> Path:
    """Clone `repo` at `base_commit` and return the directory containing `pom.xml`."""
    target_dir = target_dir.resolve()  # Docker -v mounts require absolute paths

    if target_dir.exists():
        shutil.rmtree(target_dir)
    target_dir.parent.mkdir(parents=True, exist_ok=True)

    # 1. Clone
    subprocess.run(
        ["git", "clone", f"https://github.com/{repo}.git", str(target_dir)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=True,
    )

    # 2. Checkout base_commit
    subprocess.run(
        ["git", "checkout", "--force", base_commit],
        cwd=target_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=True,
    )

    # 3. Locate pom.xml (repo root or 1 subdirectory deep)
    if (target_dir / "pom.xml").is_file():
        return target_dir

    for pom in sorted(target_dir.glob("*/pom.xml")):
        return pom.parent

    raise FileNotFoundError(f"No pom.xml found in {repo} @ {base_commit}")


def cleanup_workspace(target_dir: Path) -> None:
    """Remove a cloned repository directory if it exists."""
    if target_dir.exists():
        shutil.rmtree(target_dir)