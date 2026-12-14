import shutil
import subprocess
import uuid
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class DockerImage:
    """Maps a standardized stage image tag to its Dockerfile."""

    tag: str
    dockerfile: Path
    context_dir: Path = REPO_ROOT

    def resolved_dockerfile(self) -> Path:
        if self.dockerfile.is_absolute():
            return self.dockerfile
        return REPO_ROOT / self.dockerfile

    def resolved_context(self) -> Path:
        if self.context_dir.is_absolute():
            return self.context_dir
        return REPO_ROOT / self.context_dir


@dataclass(frozen=True)
class ContainerRunResult:
    """Output and termination state of a single isolated container run."""

    exit_code: int
    output: str
    timed_out: bool = False


def find_docker() -> str:
    """Locate the Docker CLI binary, including common macOS install paths."""
    if found := shutil.which("docker"):
        return found

    candidates = (
        Path("/usr/local/bin/docker"),
        Path("/opt/homebrew/bin/docker"),
        Path.home() / ".docker/bin/docker",
    )
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)

    raise FileNotFoundError("Docker CLI not found in PATH or standard macOS locations.")


def ensure_docker_running(docker_bin: str | None = None) -> str:
    """Verify the Docker daemon is reachable and return the Docker binary path."""
    bin_path = docker_bin or find_docker()
    proc = subprocess.run(
        [bin_path, "info"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    if proc.returncode != 0:
        detail = proc.stderr.strip() or "unknown error"
        raise RuntimeError(f"Docker daemon is not running: {detail}")
    return bin_path


def image_exists(image: DockerImage, docker_bin: str | None = None) -> bool:
    """Return True if the target image tag already exists in the local Docker cache."""
    bin_path = docker_bin or find_docker()
    proc = subprocess.run(
        [bin_path, "image", "inspect", image.tag],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return proc.returncode == 0


def build_image(
    image: DockerImage,
    docker_bin: str | None = None,
    pull: bool = False,
) -> None:
    """Build a Docker image from its Dockerfile."""
    bin_path = ensure_docker_running(docker_bin)
    dockerfile = image.resolved_dockerfile()
    context_dir = image.resolved_context()
    if not dockerfile.is_file():
        raise FileNotFoundError(f"Dockerfile not found: {dockerfile}")

    cmd = [bin_path, "build", "-f", str(dockerfile), "-t", image.tag]
    if pull:
        cmd.append("--pull")
    cmd.append(str(context_dir))

    print(f"Building Docker image '{image.tag}' from {dockerfile}...")
    subprocess.run(cmd, check=True)


def ensure_image(
    image: DockerImage,
    docker_bin: str | None = None,
    rebuild: bool = False,
) -> None:
    """Ensure the image exists locally, building it automatically if missing."""
    bin_path = ensure_docker_running(docker_bin)
    if rebuild or not image_exists(image, bin_path):
        build_image(image, bin_path)


def _decode_output(data: str | bytes | None) -> str:
    """Normalize subprocess stdout from str/bytes/None to a UTF-8 string."""
    if data is None:
        return ""
    if isinstance(data, bytes):
        return data.decode("utf-8", errors="replace")
    return data


def run_container(
    image: DockerImage,
    command: Sequence[str],
    *,
    volumes: Mapping[str | Path, str] | None = None,
    workdir: str = "/workspace",
    env: Mapping[str, str] | None = None,
    timeout_s: int = 600,
    container_prefix: str = "stage",
    network: str | None = None,
    cpus: str | None = None,
    memory: str | None = None,
) -> ContainerRunResult:
    """Run an ephemeral isolated Docker container and capture combined stdout/stderr."""
    docker_bin = ensure_docker_running()
    ensure_image(image, docker_bin)

    container_name = f"{container_prefix}-{uuid.uuid4().hex[:12]}"
    cmd = [docker_bin, "run", "--rm", "--name", container_name, "-w", workdir]

    if network is not None:
        cmd.extend(["--network", network])
    if cpus is not None:
        cmd.extend(["--cpus", cpus])
    if memory is not None:
        cmd.extend(["--memory", memory])

    if env:
        for key, value in env.items():
            cmd.extend(["-e", f"{key}={value}"])

    if volumes:
        for host_src, container_dst in volumes.items():
            src = str(host_src.resolve()) if isinstance(host_src, Path) else str(host_src)
            cmd.extend(["-v", f"{src}:{container_dst}"])

    cmd.append(image.tag)
    cmd.extend(command)

    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=timeout_s,
        )
        return ContainerRunResult(
            exit_code=proc.returncode,
            output=proc.stdout or "",
        )
    except subprocess.TimeoutExpired as exc:
        # Ensure the detached container is stopped if the CLI client timed out
        subprocess.run(
            [docker_bin, "rm", "-f", container_name],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return ContainerRunResult(
            exit_code=124,
            output=_decode_output(exc.stdout),
            timed_out=True,
        )
