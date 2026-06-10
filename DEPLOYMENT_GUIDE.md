# Deployment Guide

## Deployment Model

This project is a batch machine-learning CLI. It is not currently an HTTP
service, dashboard, or multi-user application. A deployment runs a command,
reads a dataset/model, and writes artifacts.

## Local Deployment

1. Install Python 3.11 or 3.12.
2. Create a virtual environment.
3. Install `requirements.txt`.
4. Export Kaggle credentials if automatic download is required.
5. Run `python main.py --help`.
6. Run the required `train`, `evaluate`, `explain`, or `full` mode.

Example:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py --mode full --download-data --epochs 25 --batch-size 64
```

On Windows PowerShell, activate with:

```powershell
.\.venv\Scripts\Activate.ps1
```

## Docker Deployment

Build:

```bash
docker compose build
```

Run the configured full pipeline:

```bash
docker compose run --rm ai-quality-inspection
```

The Compose file mounts:

- `./data` at `/app/data`.
- `./results` at `/app/results`.

The image runs as an unprivileged user, drops Linux capabilities, and enables
`no-new-privileges`. Ensure the host `data/` and `results/` directories permit
the container user to read input and write output. Use an immutable image tag
for production.

## Batch Inspection

For production inference, mount a read-only input directory and a writable
report directory:

```bash
python main.py --mode inspect \
  --model-path /models/cnn_casting_inspection_model.keras \
  --input-path /input \
  --recursive \
  --inference-batch-size 32 \
  --output-format json \
  --output-path /output/inspection_results.json
```

The command continues after unreadable images and records those failures in the
report. Treat a non-empty error list as an operational alert.

## Environment Variables

| Variable | Required | Purpose |
| --- | --- | --- |
| `KAGGLE_USERNAME` | For automatic download | Kaggle account identifier |
| `KAGGLE_KEY` | For automatic download | Kaggle API token |
| `TF_CPP_MIN_LOG_LEVEL` | No | TensorFlow log verbosity |
| `PYTHONUTF8` | Windows only, if needed | Enables UTF-8 console output |
| `PYTHONPATH` | Container only | Makes `/app` importable |

Store secrets in the platform's secret manager. Do not bake them into the image,
Compose file, shell history, CI logs, screenshots, or source control.

`.env.example` contains blank values and is documentation only. The Python
application does not call `load_dotenv()` or print credentials.

## Database Setup

No database is required. The application uses:

- Filesystem image directories as input.
- A Keras model archive as a model artifact.
- JSON, text, and image files as output.

For production, replace local persistence with mounted durable storage or object
storage as appropriate. Keep the expected directory structure when staging data.

## Production Deployment

Recommended production pattern:

1. Build an immutable container in CI.
2. Pin dependency versions and retain a software bill of materials.
3. Scan the image and dependencies for known vulnerabilities.
4. Pull data from approved object storage or a controlled dataset registry.
5. Inject Kaggle credentials only when Kaggle access is necessary.
6. Run the container as a non-root user with read-only source files.
7. Mount separate read-only input and writable output locations.
8. Upload models, metrics, and explanations to versioned artifact storage.
9. Record the code revision, image digest, dependency lock, dataset version,
   model checksum, and execution parameters.
10. Require human validation before manufacturing decisions rely on the model.

The current Dockerfile runs as root and installs unpinned dependencies. Those
are acceptable for development but should be hardened before production.

## Cloud Recommendations

### Managed Batch Compute

Use a batch service such as AWS Batch, Google Cloud Batch, Azure Machine
Learning jobs, or a Kubernetes Job. Configure CPU/GPU resources, timeouts,
durable output storage, and secret injection.

### Storage

- Dataset: versioned object storage, read-only during a run.
- Models: versioned model registry or object storage.
- Reports: immutable run-specific prefix or directory.
- Logs: centralized logging with credential redaction.

### GPU

Use a TensorFlow-compatible CUDA runtime and verify driver, CUDA, cuDNN, and
TensorFlow compatibility. Do not assume the development Dockerfile provides a
working GPU stack.

## Verification Steps

### Static Verification

```bash
python -m compileall -q main.py src
python main.py --help
python -m pip check
python -m unittest discover -s tests -v
```

### Dataset Verification

Confirm these directories contain images:

```text
data/casting_data/casting_data/train/ok_front
data/casting_data/casting_data/train/def_front
data/casting_data/casting_data/test/ok_front
data/casting_data/casting_data/test/def_front
```

### Smoke Training

```bash
python main.py --mode train --download-data \
  --epochs 1 --steps-per-epoch 2 --validation-steps 2 --batch-size 8
```

Confirm that a `.keras` model and log artifacts are created.

### Evaluation Verification

Run evaluation against the promoted model and compare metrics to an approved
baseline. Investigate changes in class balance, false negatives, false
positives, preprocessing, or thresholds.

The included model was measured at 78.46% accuracy on the included 715-image
test set during the June 10, 2026 enhancement pass. Do not use the original
99.44% README claim as a deployment gate without reproducing it.

### Container Verification

```bash
docker compose build
docker compose run --rm ai-quality-inspection python main.py --help
```

Docker was not installed in the publication-audit environment, so these commands
must be run before release.

## Rollback Procedures

1. Stop scheduling new runs of the affected image/model.
2. Restore the last approved container image digest.
3. Restore the last approved model and dependency lock.
4. Point input/output configuration to the last known-good dataset version and
   artifact location.
5. Re-run smoke training or evaluation.
6. Compare checksums and metrics with the approved baseline.
7. Document the incident, affected runs, and remediation.

Never overwrite the only copy of a promoted model or report. Use immutable,
versioned artifacts so rollback is a configuration change rather than a rebuild.

## Release Checklist

- Publication rights and source license confirmed.
- Dataset license and redistribution rights confirmed.
- Dependencies pinned and license/vulnerability review completed.
- Secrets stored outside source control and container layers.
- Container runs as a non-root user.
- Dataset, model, and output storage are durable and access-controlled.
- Smoke and baseline evaluation pass.
- Rollback image and model are available.
- Monitoring and run metadata retention are configured.
