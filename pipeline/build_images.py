import argparse

from core.docker import build_image, ensure_image
from stages.baseline import BASELINE_IMAGE
from stages.openrewrite import OPENREWRITE_IMAGE

STAGE_IMAGES = (
    BASELINE_IMAGE,
    OPENREWRITE_IMAGE,
)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build standardized Docker images for pipeline stages.",
    )
    parser.add_argument(
        "--if-missing",
        action="store_true",
        help="Only build images that are not yet in the local Docker cache",
    )
    parser.add_argument(
        "--pull",
        action="store_true",
        help="Always attempt to pull newer upstream base images before building",
    )
    args = parser.parse_args()

    for image in STAGE_IMAGES:
        if args.if_missing:
            ensure_image(image)
        else:
            build_image(image, pull=args.pull)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
