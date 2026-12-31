# Changelog

## Unreleased

- Move weekly maintenance checks to GitHub-hosted Actions with a Russian summary
  of CI, API monitoring, Dependabot PRs, and PyPI/repository differences.
- Treat four explicitly listed reseller billing operations as intentionally
  unsupported in OpenAPI monitoring. Report them without drift failures while
  retaining checks for all other changes and schema availability errors.

## 0.2.1 — 2026-12-29

- Require Requests 2.34.2 or newer, below version 3.
- Check both OpenAPI versions even if one schema is unavailable or invalid.
- Retry public schema downloads once, bound monitoring runtime, and write a
  GitHub Actions summary. Exit code 1 means API drift; 2 means incomplete verification.
- Keep newly discovered reseller operations visible as drift pending a separate
  SDK scope decision; no reseller methods are introduced in this patch.

## 0.2.0 — 2026-08-12

### Added

- Complete live REG.Cloud CloudVPS API v1 and v2 operation coverage.
- Versioned `api.v1` and `api.v2` resource namespaces.
- Billing, IP, Kubernetes kubeconfig, removed-server, VPC, and regional catalog resources.
- Configurable timeouts, context-manager lifecycle, structured safe errors, and OpenAPI drift checks.
- Python 3.11–3.14 CI and PyPI Trusted Publishing workflow.

### Changed

- Modern PEP 517 packaging through `pyproject.toml`.
- Empty successful responses return `None`; HTTP failures raise `CloudVpsAPIError`.
- Tokens and headers are isolated per client instance.

### Removed

- Python 2–3.10, Travis CI, Nose, and the `future` dependency.

### Deprecated

- The `provider` constructor argument and public calls targeting endpoints absent from live OpenAPI.
