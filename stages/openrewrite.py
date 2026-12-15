import subprocess
from collections.abc import Sequence
from pathlib import Path

from core.docker import DockerImage, run_container
from core.types import StageContext, StageResult, StageStatus

OPENREWRITE_IMAGE = DockerImage(
    tag="thesis-openrewrite:latest",
    dockerfile=Path("docker/openrewrite.Dockerfile"),
)

DEFAULT_REWRITE_PLUGIN_VERSION = "6.46.1"
DEFAULT_RECIPE_COORDINATES = "org.openrewrite.recipe:rewrite-migrate-java:3.42.1"
DEFAULT_RECIPES = ("org.openrewrite.java.migrate.UpgradeToJava21",)


def _capture_git_diff(project_dir: Path, patch_path: Path) -> int:
    """Write tracked git changes in `project_dir` to `patch_path` and return changed file count."""
    diff_proc = subprocess.run(
        ["git", "diff"],
        cwd=project_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if diff_proc.returncode != 0:
        return 0

    patch_path.write_text(diff_proc.stdout, encoding="utf-8")

    names_proc = subprocess.run(
        ["git", "diff", "--name-only"],
        cwd=project_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    if names_proc.returncode != 0:
        return 0

    return len([line for line in names_proc.stdout.splitlines() if line.strip()])


class OpenRewriteStage:
    """Runs an OpenRewrite Maven recipe inside an isolated Docker container."""

    name = "openrewrite"

    def __init__(
        self,
        recipes: Sequence[str] = DEFAULT_RECIPES,
        recipe_artifact_coordinates: str = DEFAULT_RECIPE_COORDINATES,
        plugin_version: str = DEFAULT_REWRITE_PLUGIN_VERSION,
    ) -> None:
        self.recipes = tuple(recipes)
        if not self.recipes:
            raise ValueError("At least one OpenRewrite recipe must be specified.")
        self.recipe_artifact_coordinates = recipe_artifact_coordinates
        self.plugin_version = plugin_version

    def run(self, ctx: StageContext) -> StageResult:
        """Execute the configured OpenRewrite recipe(s) against `ctx.project_dir`."""
        log_path = ctx.artifacts_dir / "02_openrewrite.log"
        patch_path = ctx.artifacts_dir / "02_openrewrite.patch"

        mvn_command = [
            "mvn",
            "-B",
            f"org.openrewrite.maven:rewrite-maven-plugin:{self.plugin_version}:run",
            f"-Drewrite.recipeArtifactCoordinates={self.recipe_artifact_coordinates}",
            f"-Drewrite.activeRecipes={','.join(self.recipes)}",
        ]

        result = run_container(
            image=OPENREWRITE_IMAGE,
            command=mvn_command,
            volumes={
                ctx.project_dir: "/workspace",
                "openrewrite_m2_cache": "/root/.m2",
            },
            timeout_s=ctx.timeout_s,
            container_prefix="openrewrite",
        )
        log_path.write_text(result.output, encoding="utf-8")

        files_changed = _capture_git_diff(ctx.project_dir, patch_path)
        metrics = {
            "recipes": list(self.recipes),
            "files_changed": files_changed,
        }
        output_file = patch_path if patch_path.exists() else None

        if result.timed_out:
            return StageResult(
                status=StageStatus.TIMEOUT,
                exit_code=result.exit_code,
                log_path=log_path,
                output_file=output_file,
                metrics=metrics,
            )

        status = StageStatus.OK if result.exit_code == 0 else StageStatus.ERROR
        return StageResult(
            status=status,
            exit_code=result.exit_code,
            log_path=log_path,
            output_file=output_file,
            metrics=metrics,
        )
