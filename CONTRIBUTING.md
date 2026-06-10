# Contributing

Thank you for helping improve Explainable AI Quality Inspection.

## Before Contributing

The repository's source-code license and publication rights must be confirmed by
the copyright holder before outside contributions are accepted or redistributed.
See the License and Provenance section in `README.md`.

## Development Setup

1. Create a Python 3.11 or 3.12 virtual environment.
2. Install dependencies with `python -m pip install -r requirements.txt`.
3. Download the dataset with `python main.py --mode train --download-data`, or
   place it under `data/casting_data/casting_data/`.
4. Keep credentials, datasets, trained models, and generated reports out of Git.

## Change Guidelines

- Preserve the binary classification contract: `ok_front` is class `0` and
  `def_front` is class `1`.
- Do not change model behavior or reported outputs without explaining the change
  and providing before-and-after evidence.
- Keep pull requests focused and document user-visible changes.
- Add or update tests when changing shared behavior.
- Do not commit API keys, Kaggle credentials, private URLs, personal data, model
  artifacts, or dataset files.
- Preserve existing authorship and contributor attribution.

## Verification

Before opening a pull request:

```bash
python -m compileall -q main.py src
python main.py --help
python -m unittest discover -s tests -v
```

For model-affecting changes, also run the relevant train, evaluate, or explain
workflow and record the command, environment, and results.

## Pull Requests

Include:

- A concise problem statement and solution summary.
- Functional and security impact.
- Verification commands and results.
- Screenshots or generated plots when output presentation changes.
- Any dataset, model, or dependency licensing implications.
