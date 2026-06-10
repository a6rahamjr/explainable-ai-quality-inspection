# Publication Audit and Changes

Audit date: June 10, 2026

## Executive Summary

The repository was reviewed for public GitHub preparation without changing its
model architecture, preprocessing, training, evaluation, explainability logic,
CLI behavior, or generated outputs.

Completed:

- Scanned source, configuration, documentation, model metadata, filenames, and
  image EXIF metadata for likely secrets and personal data.
- Removed a generated public CA certificate from `.gradio/`.
- Added credential placeholders and stronger ignore rules.
- Kept the local dataset and results available for existing offline use while
  excluding them from future Git publication.
- Added Kaggle to declared dependencies because the downloader imports it.
- Replaced and expanded project documentation.
- Added contribution and security guidance.
- Verified Python syntax, dataset loading, model construction, and model loading.

Publication is not fully cleared until source-code ownership/license permission
and the dataset license are confirmed.

## Security and Privacy Review

### Findings

No embedded API keys, access tokens, passwords, database credentials, private
keys, personal email addresses, phone numbers, student IDs, or private/internal
URLs were found in the reviewed text files.

Additional checks:

- The 8,648 local dataset images contained no EXIF metadata.
- The bundled Keras archive contained only `metadata.json`, `config.json`, and
  model weights; no obvious credential or personal-path patterns were found in
  its text metadata.
- `.gradio/certificate.pem` was the public ISRG Root X1 CA certificate, not a
  private certificate or key. It was removed because it was generated local
  state and unnecessary for the project.
- Required attribution is retained only in `NOTICE.md`; it is not a credential.
- The Kaggle dataset URL was retained because it is a public data source.

### Credential Rotation

No exposed credential was found, so no immediate rotation is required from the
reviewed working tree.

Rotate the Kaggle API token if any real token was ever included in:

- Earlier Git history.
- A public or shared archive.
- CI logs, screenshots, issues, or pull requests.
- A local `.env` or `kaggle.json` file that was shared.

The local folder is not a Git repository, so previous commit history could not
be scanned. Run a history-aware secret scanner against the actual publication
repository before release.

## Dependency Review

All direct packages declared in `requirements.txt` are open-source packages.
Installed package metadata indicates:

| Dependency | License family |
| --- | --- |
| TensorFlow, Keras | Apache-2.0 |
| scikit-learn, NumPy, pandas, SciPy | BSD-style |
| opencv-python | Apache-2.0 |
| Pillow | MIT-CMU |
| LIME | BSD-2-Clause |
| SHAP | MIT |
| Requests | Apache-2.0 |
| tqdm | MPL-2.0 and MIT |
| Matplotlib | PSF-based Matplotlib license |
| Seaborn | BSD-3-Clause |
| Plotly.py | MIT |
| PyYAML | MIT |
| python-dotenv | BSD-3-Clause |
| Click | BSD-3-Clause |
| Kaggle API | Apache-2.0 |

No obvious incompatible direct dependency license was identified for a
permissively licensed Python application. However, versions are unpinned and
transitive packages were not captured in a software bill of materials. Before a
formal release:

1. Create a tested lock file or fully pinned requirements set.
2. Generate an SBOM.
3. Run license and vulnerability scans against the locked versions.
4. Preserve required third-party notices in binary/container distributions.

## Licensing

Required attribution is preserved in `NOTICE.md`. This repository does not
currently include an open-source license. Public visibility does not grant
redistribution or relicensing rights.

No `LICENSE` file was added during this audit. Recommended action:

- If the publisher owns all rights, consider MIT for a short permissive license
  or Apache-2.0 when an explicit patent grant is desired.
- Obtain permission and preserve required license notices and attribution.
- Preserve legitimate authorship, contributor credits, and commit history.
- Confirm the separate Kaggle dataset license before distributing images.

## Modified Files

### `.gitignore`

- Change type: security and repository hygiene.
- Reason: the previous file ignored all Markdown except `README.md` and did not
  reliably exclude the dataset, Keras model, environment files, or certificates.
- Security impact: prevents common credentials, private keys, local app state,
  datasets, and generated models/reports from accidental commits.
- Functional impact: none at runtime. Local files remain available.

### `.dockerignore`

- Change type: security hardening.
- Reason: exclude broader environment files, Kaggle credentials, certificates,
  keys, and `.gradio` state from Docker build contexts.
- Security impact: reduces the risk of secrets being copied into image layers.
- Functional impact: none for the current Docker build.

### `requirements.txt`

- Change type: dependency declaration.
- Reason: added `kaggle`, which is imported by the automatic dataset downloader
  but was not declared.
- Security impact: makes the intended dependency explicit and reviewable.
- Functional impact: preserves intended behavior and avoids runtime-only
  installation when dependencies are installed from the file.

### `README.md`

- Change type: complete documentation rewrite.
- Reason: add required overview, features, stack, setup, installation, usage,
  screenshot placeholders, deployment, troubleshooting, security, license,
  attribution, and contribution sections.
- Security impact: documents safe credential handling and publication limits.
- Functional impact: none.

### `.env.example`

- Change type: new configuration template.
- Reason: document Kaggle and optional runtime environment variables with
  placeholders.
- Security impact: discourages embedding real credentials.
- Functional impact: none. The program does not automatically load this file.

### `USER_GUIDE.md`

- Change type: new beginner documentation.
- Reason: explain prerequisites, installation, each mode, expected results,
  common mistakes, and FAQs.
- Security impact: warns against committing credentials, datasets, and models.
- Functional impact: none.

### `DEPLOYMENT_GUIDE.md`

- Change type: new deployment documentation.
- Reason: cover local, Docker, production, environment variables, storage,
  database status, cloud patterns, verification, and rollback.
- Security impact: documents secret managers, immutable artifacts, scanning, and
  access controls.
- Functional impact: none.

### `CONTRIBUTING.md`

- Change type: new contribution policy.
- Reason: add development, verification, pull request, attribution, and secure
  contribution guidance.
- Security impact: prohibits sensitive files and data in contributions.
- Functional impact: none.

### `SECURITY.md`

- Change type: new security policy.
- Reason: define private vulnerability reporting and credential/model/data
  handling expectations.
- Security impact: improves responsible disclosure and response guidance.
- Functional impact: none.

### `.gradio/certificate.pem` and `.gradio/`

- Change type: removed generated file.
- Reason: unrelated local Gradio certificate state; the application does not use
  Gradio. The empty generated directory was also removed.
- Security impact: removes unnecessary certificate material from publication.
  The removed file was a public root certificate, not a private key.
- Functional impact: none.

### `CHANGES_DOCUMENT.md`

- Change type: new audit report.
- Reason: provide file-by-file transparency and publication status.
- Security impact: records review scope, findings, and remaining risks.
- Functional impact: none.

### Security and Git-readiness pass

- Removed credential-like example values from `.env.example` and user guides.
- Removed runtime Kaggle package installation.
- Sanitized Kaggle authentication/download failures so raw exceptions are not
  printed.
- Sanitized inspection paths so local account names are not stored in reports
  or printed for external output locations.
- Added broader credential-file exclusions to Git and Docker contexts.
- Removed unused direct dependencies.
- Added `.gitattributes`, `.editorconfig`, and publication-hygiene tests.
- Hardened Docker execution with an unprivileged user, dropped capabilities,
  and `no-new-privileges`.
- Moved required attribution into `NOTICE.md` so it remains transparent without
  being repeated throughout user-facing documentation.
- Initialized a Git repository on `main` and staged only the sanitized public
  source, tests, documentation, and empty result placeholders.

## Enhancement Pass

An additional feature and reliability pass was completed on June 10, 2026.

### `main.py`

- Change type: CLI feature and error-handling improvement.
- Reason: added `inspect` mode for image/folder inference, threshold control,
  recursive scans, batched prediction, and JSON/CSV output.
- Security impact: generated reports remain under ignored output directories;
  input and model errors are presented without exposing tracebacks.
- Functional impact: adds backward-compatible CLI options. Existing modes and
  algorithms remain available.

### `src/inference/__init__.py`

- Change type: new inference package.
- Reason: expose reusable inspection classes.
- Security impact: none.
- Functional impact: new public inference API.

### `src/inference/predict.py`

- Change type: new inference implementation.
- Reason: support validated model loading, preprocessing, batched predictions,
  structured results, directory scanning, and per-file failures.
- Security impact: rejects unsupported/missing inputs and does not execute file
  contents beyond image decoding.
- Functional impact: adds inference without changing the trained model.

### `src/data/dataset.py`

- Change type: deterministic evaluation fix.
- Reason: disable shuffling for the test generator so predictions and labels
  remain in stable order, and handle dataset filenames correctly on both `/`
  and `\` path separators.
- Security impact: none.
- Functional impact: evaluation ordering is deterministic; training and
  validation shuffling are unchanged.

### `src/explainability/explain_model.py`

- Change type: optional dependency and platform compatibility fix.
- Reason: missing LIME or SHAP previously prevented every CLI mode, including
  help, from starting. LIME timeout handling also assumed Unix `SIGALRM`.
- Security impact: none.
- Functional impact: available explainability methods behave as before;
  unavailable optional methods now return a clear message instead of crashing.

### `tests/test_inference.py`

- Change type: new regression tests.
- Reason: verify label mapping, thresholds, recursive scans, invalid image
  handling, and JSON/CSV report writing.
- Security impact: none.
- Functional impact: none at runtime.

The enhancement pass preserved:

- CNN architecture and trained weights.
- Image size, grayscale input, and normalization.
- Class labels and default threshold.
- Training augmentation and optimizer behavior.
- Evaluation visualizations and explainability algorithms.
- Existing command names and model artifact format.

## Verification Results

Passed:

- Parsed all application and test Python files with Python's AST parser.
- `python -m pip check`: no broken installed-package requirements.
- `python main.py --help`: completed successfully without LIME or SHAP installed.
- Six inference regression tests passed.
- Three publication-hygiene tests passed.
- Created the CNN successfully: input `(None, 300, 300, 1)`, output `(None, 1)`,
  and 676,945 model parameters.
- Loaded the bundled Keras model successfully with the same input/output shape.
- Loaded dataset generators in UTF-8 mode:
  - Training: 5,307 images.
  - Validation: 1,326 images.
  - Test: 715 images.
  - Classes: `ok_front` = 0 and `def_front` = 1.
- Confirmed the test generator uses deterministic ordering.
- Confirmed enhanced preprocessing is exactly equal to Keras preprocessing for
  the same image (`max absolute difference = 0.0`).
- Inspected all 715 test images in batches with zero input errors.
- Confirmed all 715 inspection report paths are relative rather than absolute.
- Confirmed Git ignores local environment files, Kaggle configuration, datasets,
  trained models, and generated reports.
- Confirmed the staged index contains no credential signatures or local account
  paths outside the required attribution notice.
- Cross-checked enhanced inference metrics against a separate Keras generator:
  - Accuracy: 78.46%.
  - Precision: 92.11%.
  - Recall: 72.19%.
  - F1 score: 80.94%.
  - Confusion matrix: `[[234, 28], [126, 327]]`.
- Verified one known acceptable image and one known defective image through the
  CLI.
- Verified missing model paths exit with a controlled message and no traceback.
- Completed the existing evaluation CLI and generated metrics/plots.
- Completed the existing explanation CLI with Grad-CAM and Integrated Gradients;
  unavailable LIME/SHAP methods were reported without stopping the workflow.
- Visually inspected the generated explanation dashboard.
- Secret-signature scan returned no matches.
- Confirmed 8,648 images had no EXIF metadata.

Not completed:

- Docker build/run verification was unavailable because Docker is not installed.
- Full model retraining was not rerun because it is computationally expensive.
- LIME and SHAP explanation generation was not run because those optional
  packages are not installed in the current environment.
- Git status/history checks were unavailable because the supplied folder has no
  `.git` directory.

Existing compatibility note:

- CLI output is configured as UTF-8 with replacement fallback to avoid legacy
  Windows console encoding crashes.

## Documentation Improvements

- Replaced corrupted-looking console-rendered README text with ASCII-safe
  Markdown.
- Added beginner instructions and expected results.
- Added secure Kaggle credential setup.
- Added local, Docker, batch-cloud, verification, and rollback guidance.
- Added screenshot locations without committing generated reports.
- Distinguished reported metrics from independently verified results.
- Added security, contribution, licensing, and attribution sections.
- Added direct inspection instructions and structured report examples.
- Replaced unverified performance language with measured bundled-model results.

### Post-publication attribution wording cleanup

- File name: `README.md`
- Change type: documentation cleanup.
- Reason: simplify repeated licensing language and direct readers to the concise
  notice.
- Security impact: none.
- Functional impact: none.

- File name: `USER_GUIDE.md`
- Change type: documentation cleanup.
- Reason: replace repository-history wording with the current license status.
- Security impact: none.
- Functional impact: none.

- File name: `CONTRIBUTING.md`
- Change type: documentation cleanup.
- Reason: update the section reference after renaming the README license section.
- Security impact: none.
- Functional impact: none.

- File name: `NOTICE.md`
- Change type: attribution wording cleanup.
- Reason: retain the required credit in a shorter, factual form.
- Security impact: none.
- Functional impact: none.

- File name: `CHANGES_DOCUMENT.md`
- Change type: audit documentation update.
- Reason: record this documentation-only publication update.
- Security impact: none.
- Functional impact: none.

## Remaining Manual Review Items

1. Confirm source ownership and redistribution permission.
2. Confirm and document the dataset license and attribution requirements.
3. Decide on and add a source license only with proper authority.
4. Preserve contributor history and attribution records.
5. Inspect staged files before each future publication update.
6. Scan complete Git history with a tool such as Gitleaks or TruffleHog.
7. Install dependencies in a clean environment and run the full verification
   commands.
8. Pin dependencies, generate an SBOM, and run vulnerability/license scans.
9. Build and run the Docker image.
10. Retrain or replace the bundled model if higher verified performance is
    required.
11. Add sanitized screenshots.
12. Harden the production container to run as a non-root user.

## Final GitHub Publication Checklist

- [x] Source/configuration secret scan completed.
- [x] Image EXIF scan completed.
- [x] Model text metadata scan completed.
- [x] Credential placeholders added.
- [x] Sensitive/local file ignore rules added.
- [x] Dataset and generated outputs excluded from future Git adds.
- [x] README improved.
- [x] Beginner user guide added.
- [x] Deployment and rollback guide added.
- [x] Contribution guidelines added.
- [x] Security policy added.
- [x] Generated certificate removed.
- [x] Python syntax verified.
- [x] Dataset loader and model artifact verified.
- [x] Direct image and directory inspection added.
- [x] JSON and CSV inspection reports added.
- [x] Inference regression tests added and passed.
- [x] Bundled model metrics independently cross-checked.
- [x] Git repository initialized on `main`.
- [x] Sanitized public file set staged.
- [x] Staged-content credential and personal-path scan completed.
- [x] Public GitHub repository created and `main` published.
- [x] Published file tree and commit SHA verified.
- [ ] Source ownership and publication permission confirmed.
- [ ] Source `LICENSE` file added by an authorized rights holder.
- [ ] Dataset license and redistribution rights confirmed.
- [ ] Complete contributor history confirmed and preserved.
- [ ] Clean environment dependency installation completed.
- [ ] Full retraining and optional LIME/SHAP explanation run completed.
- [ ] Docker build and runtime verification completed.
- [ ] Dependency versions pinned and SBOM generated.
- [ ] Complete Git history secret scan completed.
- [ ] Sanitized screenshots added.

The repository is published for technical review, but it should not be
represented as legally cleared or fully release-verified until the unchecked
items above are resolved.
