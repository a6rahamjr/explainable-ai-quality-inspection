# User Guide

This guide explains how to run Explainable AI Quality Inspection from a clean
computer with no prior project knowledge.

## 1. What the Application Does

The application learns from pictures of industrial castings. It labels each
image as:

- `ok_front`: the product appears acceptable.
- `def_front`: the product appears defective.

It can train a model, measure model performance, and create visual explanations
showing which image areas influenced a prediction.

## 2. Prerequisites

Install:

- Python 3.11 or 3.12.
- Git, if you will clone the repository.
- At least 8 GB RAM and about 2 GB free disk space.
- Optional: Docker Desktop.

Create a free Kaggle account if you want the application to download the
dataset automatically.

## 3. Install the Project

Open PowerShell, Terminal, or another command shell and enter:

```bash
git clone <repository-url>
cd explainable-ai-quality-inspection
python -m venv .venv
```

Activate the environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Activate it on macOS or Linux:

```bash
source .venv/bin/activate
```

Install the required packages:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Keep the environment active whenever you run the application.

## 4. Configure Kaggle Access

Create a Kaggle API token from your Kaggle account settings. Configure it
outside this repository using your operating system environment, Kaggle's local
configuration directory, or a secret manager. Do not paste real credentials
into documentation, scripts, `.env.example`, Docker configuration, issues, or
commits.

`.env.example` lists the accepted variable names with blank values. The program
does not automatically load `.env` or print credential values.

## 5. Run the Application

### See Available Commands

```bash
python main.py --help
```

Expected result: a list of modes and options such as `--epochs`,
`--batch-size`, and `--model-path`.

### Run Everything

```bash
python main.py --mode full --download-data --epochs 25 --batch-size 64
```

Expected result:

1. The dataset is downloaded if it is missing.
2. Data folders are checked.
3. The CNN is trained.
4. The test dataset is evaluated.
5. Explanation images are created.
6. Outputs appear under `results/`.

Training can take a long time on a CPU.

### Train Only

```bash
python main.py --mode train --download-data --epochs 25 --batch-size 64
```

Expected result: a model named
`results/models/cnn_casting_inspection_model.keras` plus training logs.

For a quick smoke run, reduce the workload:

```bash
python main.py --mode train --download-data \
  --epochs 1 --steps-per-epoch 2 --validation-steps 2 --batch-size 8
```

This checks the workflow but does not produce a production-quality model.

### Evaluate a Trained Model

```bash
python main.py --mode evaluate \
  --model-path results/models/cnn_casting_inspection_model.keras
```

Expected result: accuracy, precision, recall, F1 score, a confusion matrix, and
plots in `results/reports/`.

### Explain Predictions

```bash
python main.py --mode explain \
  --model-path results/models/cnn_casting_inspection_model.keras \
  --num-explanation-samples 2
```

Expected result: comparison plots for LIME, SHAP, Grad-CAM, and Integrated
Gradients. Some methods may fall back or take several minutes.

### Inspect a New Image

```bash
python main.py --mode inspect \
  --model-path results/models/cnn_casting_inspection_model.keras \
  --input-path path/to/casting-image.jpeg
```

Expected result: the terminal prints `OK` or `Defective`, confidence, and
defective probability. A JSON report is saved to
`results/reports/inspection_results.json`.

### Inspect a Folder

```bash
python main.py --mode inspect \
  --model-path results/models/cnn_casting_inspection_model.keras \
  --input-path path/to/images \
  --recursive \
  --output-format csv \
  --output-path results/reports/folder_inspection.csv
```

The command processes images in batches. Invalid images are listed as errors,
while valid images still receive predictions.

Use `--threshold` to change the point at which an image is labeled defective.
Tune thresholds on validation data, not on the final test set.

## 6. Understand the Results

- Accuracy: overall percentage of correct predictions.
- Precision: how often a predicted defect is truly defective.
- Recall: how many actual defects the model finds.
- F1 score: balance between precision and recall.
- Confusion matrix: counts correct and incorrect decisions by class.
- Explanation heatmap: highlights image regions that influenced a prediction.

High test metrics do not guarantee safe real-world manufacturing use. Validate
the model with representative production data and human review.

The bundled model's verified result on the included test set is 78.46% accuracy,
92.11% precision, 72.19% recall, and 80.94% F1.

## 7. Run with Docker

Build:

```bash
docker compose build
```

Run:

```bash
docker compose run --rm ai-quality-inspection
```

The container uses the host `data/` and `results/` directories. If automatic
download is needed, pass Kaggle credentials through the runtime environment or
download the dataset on the host first.

## 8. Common Mistakes

- Running commands outside the project directory.
- Forgetting to activate `.venv`.
- Saving real credentials in `.env.example`.
- Using the wrong dataset folder names.
- Evaluating before a model has been trained.
- Committing `data/`, `results/`, `.keras`, `.env`, or `kaggle.json`.
- Expecting the reported accuracy to reproduce on a different split or system.
- Running from a Windows console that cannot print the CLI's Unicode status
  symbols. Set `$env:PYTHONUTF8 = "1"` in PowerShell if this occurs.

## 9. Frequently Asked Questions

### Do I need a GPU?

No. A CPU works, but training and explanations will be slower.

### Is there a web interface?

No. The current application is a command-line batch pipeline.

### Does the project use a database?

No. It reads image files and writes model/report files.

### Where are my outputs?

Look in `results/models/`, `results/logs/`, `results/reports/`, and
`results/explanations/`.

### What does the inspection confidence mean?

For an `OK` result, confidence is `1 - defective probability`. For a
`Defective` result, confidence is the defective probability. Confidence is a
model score, not a guarantee that the physical part is safe.

### Can I use my own images?

Yes, if you preserve the expected class folder layout and compatible image
formats. Validate preprocessing and labels carefully before relying on results.

### Why did Kaggle reject my credentials?

The token may be missing, expired, revoked, or set in a different terminal.
Create a new token if necessary and never post it publicly.

### Can I publish the project as MIT licensed?

Only if you own all relevant rights or have permission from the rights holder.
The upstream repository identified during the audit did not include a license.
