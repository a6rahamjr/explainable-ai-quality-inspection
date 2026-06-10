# Explainable AI Quality Inspection

A TensorFlow/Keras pipeline for classifying industrial casting images as
acceptable or defective and explaining predictions with LIME, SHAP, Grad-CAM,
and Integrated Gradients.

> Publication status: the technical repository is prepared for GitHub, but
> source-code publication rights still require confirmation. See
> [License and provenance](#license-and-provenance).

## Overview

The project demonstrates an end-to-end manufacturing quality-inspection
workflow:

1. Download or load the casting dataset.
2. Preprocess grayscale images and apply augmentation.
3. Train a custom convolutional neural network.
4. Evaluate binary classification performance.
5. Generate visual explanations for sample predictions.

The bundled model was evaluated on all 715 included test images on June 10,
2026 and produced:

| Metric | Verified result |
| --- | ---: |
| Accuracy | 78.46% |
| Precision | 92.11% |
| Recall | 72.19% |
| F1 score | 80.94% |

The verification used grayscale conversion, 300 x 300 nearest-neighbor resize,
`1/255` normalization, the documented class mapping, and a `0.5` threshold.

## Features

- Binary classification of `ok_front` and `def_front` casting images.
- Custom TensorFlow/Keras CNN for 300 x 300 grayscale input.
- Rotation, translation, shear, zoom, flip, and brightness augmentation.
- Evaluation reports, confusion matrices, ROC curves, and sample predictions.
- LIME, SHAP, Grad-CAM, and Integrated Gradients explanations.
- CLI modes for full execution, training, evaluation, explanation, and direct
  inspection.
- Single-image and directory inference with recursive scanning.
- Configurable defect threshold and batched prediction.
- JSON or CSV inspection reports with per-file error handling.
- Optional LIME/SHAP loading so help, training, evaluation, and inspection still
  work when those packages are unavailable.
- Deterministic test-data ordering and automated inference tests.
- Docker and Docker Compose configuration.
- Automatic Kaggle dataset download when credentials are available.

## Technology Stack

| Area | Technology |
| --- | --- |
| Language | Python |
| Machine learning | TensorFlow, Keras, scikit-learn |
| Image processing | OpenCV, Pillow |
| Explainability | LIME, SHAP |
| Data and plotting | NumPy, pandas, SciPy, Matplotlib, Seaborn, Plotly |
| Dataset access | Kaggle API |
| Packaging and deployment | pip, Docker, Docker Compose |

All declared direct dependencies are distributed as open-source packages.
Their licenses are generally permissive, but exact versions are not pinned.
Review dependency licenses and generate a locked dependency set before a formal
release.

## Project Structure

```text
.
|-- main.py
|-- requirements.txt
|-- Dockerfile
|-- docker-compose.yml
|-- src/
|   |-- data/
|   |-- inference/
|   |-- models/
|   |-- training/
|   |-- evaluation/
|   `-- explainability/
|-- tests/
|-- data/                  # Local dataset; excluded from Git
|-- results/               # Generated models/reports; excluded from Git
|-- USER_GUIDE.md
|-- DEPLOYMENT_GUIDE.md
|-- CONTRIBUTING.md
|-- SECURITY.md
`-- CHANGES_DOCUMENT.md
```

## Prerequisites

- Python 3.11 or 3.12.
- At least 8 GB RAM recommended.
- Approximately 2 GB free disk space for dependencies, data, and outputs.
- A Kaggle account and API credentials for automatic dataset download.
- Optional: NVIDIA GPU with a compatible TensorFlow/CUDA installation.
- Optional: Docker Desktop or Docker Engine with Compose.

## Installation

Clone the repository using the URL of the repository you are authorized to
publish:

```bash
git clone <repository-url>
cd explainable-ai-quality-inspection
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Setup

### Kaggle Credentials

The downloader uses the official Kaggle API. Configure authentication outside
the repository using process environment variables, a local untracked Kaggle
configuration file, or a managed secret store. Never place real values in
`.env.example`, source files, shell scripts, Dockerfiles, or Compose files.

`.env.example` contains blank variable names for reference. `main.py` does not
load `.env` files or print credential values.

The application downloads the
[Real-life Industrial Dataset of Casting Product](https://www.kaggle.com/datasets/ravirajsinh45/real-life-industrial-dataset-of-casting-product).
Confirm its current license and terms before redistributing any images.

Expected data layout:

```text
data/casting_data/casting_data/
|-- train/
|   |-- ok_front/
|   `-- def_front/
`-- test/
    |-- ok_front/
    `-- def_front/
```

## Usage

Run the complete pipeline:

```bash
python main.py --mode full --download-data --epochs 25 --batch-size 64
```

Train only:

```bash
python main.py --mode train --download-data --epochs 25 --batch-size 64
```

Evaluate an existing model:

```bash
python main.py --mode evaluate \
  --model-path results/models/cnn_casting_inspection_model.keras
```

Generate explanations:

```bash
python main.py --mode explain \
  --model-path results/models/cnn_casting_inspection_model.keras \
  --num-explanation-samples 2
```

Inspect one image:

```bash
python main.py --mode inspect \
  --model-path results/models/cnn_casting_inspection_model.keras \
  --input-path path/to/casting-image.jpeg
```

Inspect every supported image in a directory and save CSV output:

```bash
python main.py --mode inspect \
  --model-path results/models/cnn_casting_inspection_model.keras \
  --input-path path/to/images \
  --recursive \
  --threshold 0.5 \
  --inference-batch-size 32 \
  --output-format csv \
  --output-path results/reports/inspection_results.csv
```

Supported inspection formats are JPEG, PNG, BMP, and TIFF. Invalid files are
reported and skipped without stopping the remaining batch.
Inspection reports use paths relative to the selected input directory so local
account names and unrelated parent directories are not written to output.

Show all command options:

```bash
python main.py --help
```

Generated files are written below `results/`:

- `results/models/`: trained Keras models.
- `results/logs/`: training history and plots.
- `results/reports/`: evaluation and explanation reports.
- `results/explanations/`: explanation artifacts.

## Docker

Build the image:

```bash
docker compose build
```

Run the Compose service:

```bash
docker compose run --rm ai-quality-inspection
```

The service mounts `data/` and `results/` from the host. The application is a
batch CLI, not a web server, so the ports declared in the image are not required
for the current workflow. See `DEPLOYMENT_GUIDE.md` for credential handling,
production deployment, verification, and rollback guidance.

## Screenshots

Add publication screenshots without committing sensitive paths, usernames, or
credentials.

| Screenshot placeholder | Suggested content |
| --- | --- |
| `docs/images/training-curves.png` | Training and validation metrics |
| `docs/images/confusion-matrix.png` | Evaluation confusion matrix |
| `docs/images/explanation-dashboard.png` | LIME, SHAP, Grad-CAM, and Integrated Gradients comparison |

## Deployment

For local use, run the CLI in a virtual environment. For repeatable batch jobs,
use the provided container and mount dataset/output storage at runtime. In
production:

- Store Kaggle credentials in a managed secret service.
- Store datasets and model artifacts outside the container image.
- Pin and scan dependency versions.
- Restrict model and dataset inputs to trusted sources.
- Record model, dataset, code, and environment versions for each run.

Detailed instructions are in `DEPLOYMENT_GUIDE.md`.

## Troubleshooting

### `ModuleNotFoundError`

Activate the intended virtual environment and reinstall dependencies:

```bash
python -m pip install -r requirements.txt
```

### Kaggle Authentication Fails

Check that `KAGGLE_USERNAME` and `KAGGLE_KEY` exist in the same shell that runs
the command. Rotate the Kaggle token if it was ever exposed.

### Dataset Not Found

Use `--download-data` or verify the exact folder layout shown above. The code
does not use `data/casting_512x512/` for training.

### Model Not Found

Train first or pass a valid `.keras` path with `--model-path`.

### Inspection Report Contains Errors

Check the `errors` array in JSON output or rows with `status=error` in CSV
output. Files that are missing, unreadable, or not valid images are skipped
without discarding successful predictions.

### Out of Memory

Reduce `--batch-size`, `--steps-per-epoch`, or
`--num-explanation-samples`. SHAP and LIME can be memory intensive.

### `UnicodeEncodeError` on Windows

The current CLI prints Unicode status symbols. If the console uses a legacy
encoding, enable Python UTF-8 mode before running:

```powershell
$env:PYTHONUTF8 = "1"
```

### Docker Command Is Unavailable

Install Docker Desktop or Docker Engine with the Compose plugin. Docker was not
available in the audit environment, so the image build was not verified there.

## Security

No embedded API keys, access tokens, passwords, personal emails, phone numbers,
student IDs, or private URLs were found in the reviewed source/configuration
files. Local credentials, datasets, generated reports, model files, and
certificate files are excluded by `.gitignore`.

Credential templates contain blank values, Kaggle failures do not print raw
authentication exceptions, and inference reports avoid absolute local paths.

If credentials were present in any earlier Git history or shared archive, remove
them from history and rotate them. See `SECURITY.md`.

## License and Provenance

Source attribution and provenance are recorded in `NOTICE.md`. The identified
source repository did not contain a `LICENSE` file when checked on June 10,
2026. A public repository without a license does not automatically grant
permission to copy, modify, or redistribute its source code.

Before publication:

1. Confirm who owns the source code and whether this working tree may be
   republished.
2. Preserve original authorship, contributor history, and notices.
3. Obtain written permission or an upstream license when required.
4. If you are the sole rights holder, consider the MIT License for a simple
   permissive release or Apache License 2.0 if an explicit patent grant is
   preferred.
5. Confirm the dataset's separate license before distributing images.

No new `LICENSE` file was added during this audit because ownership and
relicensing authority were not established.

## Contributing

Read `CONTRIBUTING.md` before opening an issue or pull request. Do not submit
credentials, private data, dataset images, or generated model artifacts.

## Further Documentation

- `USER_GUIDE.md`: beginner-friendly installation and usage.
- `DEPLOYMENT_GUIDE.md`: local, container, cloud, verification, and rollback.
- `CHANGES_DOCUMENT.md`: publication audit and file-by-file impact.
- `NOTICE.md`: required source attribution and provenance.
- `SECURITY.md`: vulnerability reporting and credential handling.
