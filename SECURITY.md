# Security Policy

## Supported Versions

This project is currently maintained from the default branch only. No stable
release or long-term support policy has been established.

## Reporting a Vulnerability

Do not open a public issue containing credentials, personal information, exploit
details, or private infrastructure data. Use GitHub's private vulnerability
reporting feature for the repository. If that feature is unavailable, ask the
repository owner to enable it before sharing sensitive details.

Include:

- Affected file, component, or dependency.
- Reproduction steps or a minimal proof of concept.
- Expected and observed impact.
- Suggested mitigation, if known.

## Credential Handling

- Keep Kaggle credentials outside the repository using environment variables,
  Kaggle's local configuration directory, or a managed secret store.
- Never commit `.env`, `kaggle.json`, certificates, private keys, datasets, or
  trained model artifacts.
- Do not add real values to `.env.example`.
- Rotate any credential immediately if it appears in a commit, build log, issue,
  pull request, screenshot, or shared archive.

## Model and Data Safety

Only load model files and datasets from trusted sources. Keras model archives and
third-party data should be treated as untrusted input until their origin, license,
and integrity have been verified.
