from pathlib import Path

from core.docker import DockerImage, run_container
from core.types import StageContext, StageResult, StageStatus

BASELINE_IMAGE = DockerImage(
    tag="thesis-java8-baseline:latest",
    dockerfile=Path("docker/java8-baseline.Dockerfile"),
)


class BaselineStage:
    """Runs Java 8 Maven compile and test verification inside Docker."""

    name = "baseline"

    def run(self, ctx: StageContext) -> StageResult:
        log_path = ctx.artifacts_dir / "01_baseline.log"
        result = run_container(
            image=BASELINE_IMAGE,
            command=[
                "bash",
                "-lc",
                "mvn clean test-compile -B || exit 1; mvn test -B || exit 2",
            ],
            volumes={
                ctx.project_dir: "/workspace",
                "java8_m2_cache": "/root/.m2",
            },
            timeout_s=ctx.timeout_s,
            container_prefix="baseline",
        )
        log_path.write_text(result.output, encoding="utf-8")

        if result.timed_out:
            return StageResult(
                status=StageStatus.TIMEOUT,
                exit_code=result.exit_code,
                log_path=log_path,
            )

        status_map = {
            0: StageStatus.OK,
            1: StageStatus.ERROR,   # Build failed
            2: StageStatus.FAIL,    # Tests failed
        }
        status = status_map.get(result.exit_code, StageStatus.ERROR)
        return StageResult(status=status, exit_code=result.exit_code, log_path=log_path)
