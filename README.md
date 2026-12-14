# Hybrid Migration Pipeline

Automated pipeline for benchmarking rule-based, LLM agent, and hybrid Java 8 to Java 21 Maven repository migrations. Each stage executes inside its own standardized Docker container (`docker/*.Dockerfile`) for reproducible, isolated runs.

---

## Pipeline Usage

```bash
# Run baseline checks on test dataset (default: dataset/test.csv)
python3 -m pipeline.run_dataset

# Run baseline checks on full dataset
python3 -m pipeline.run_dataset dataset/dataset.csv

# Run pipeline for a single repository
python3 -m pipeline.run_repo owner/repo <commit_sha>

# (Optional) Pre-build or rebuild all stage Docker images
python3 -m pipeline.build_images
```

> **Note:** Stage Docker images are built automatically from `docker/*.Dockerfile` on first use if not already present in the local Docker cache. Run `python3 -m pipeline.build_images` whenever you modify a Dockerfile.

---

## Stage Statuses

| Status | Meaning |
|---|---|
| `OK` | Stage completed successfully (baseline compiled and all tests passed). |
| `ERROR` | Workspace error, missing `pom.xml`, compilation error, or unexpected container failure. |
| `FAIL` | Project compiled, but one or more tests failed. |
| `TIMEOUT` | Stage exceeded `timeout_s` (default `600s`) and its container was terminated. |

---

## CLI Exit Codes

| Code | Scope | Meaning |
|---|---|---|
| `0` | All CLI scripts | Success (`StageStatus.OK` for all processed repositories, or empty dataset CSV in `run_dataset`). |
| `1` | `run_dataset`, `run_repo` | One or more repositories did not finish with `StageStatus.OK` (`ERROR`, `FAIL`, or `TIMEOUT`). |
| `2` | All CLI scripts | Invalid CLI arguments (returned automatically by `argparse`). |
| `3` | `run_dataset` | Dataset CSV file was not found at the given path. |

---

## Dataset
**Dataset source:** [AmazonScience/migration-bench-java-selected](https://huggingface.co/datasets/AmazonScience/migration-bench-java-selected)
