# Release runbook

1. Complete the OpenSpec tasks, offline CI, OpenAPI drift check, and authorized
   live verification. Confirm temporary resources were removed.
2. Set the unique version in `pyproject.toml`, update `CHANGELOG.md`, and run
   `python -m build && python -m twine check dist/*` from a clean checkout.
3. Verify PyPI Trusted Publisher matches owner `wa-pis`, repository
   `api-cloudvps-py`, workflow `release.yml`, and environment `pypi`.
4. Ensure the `pypi` environment permits only `v*` tags and has the available
   required-review/no-bypass protection. Confirm branch/tag rules and CI.
5. Create tag `vX.Y.Z` at the reviewed commit and publish the matching GitHub
   Release. Approve the `pypi` environment deployment after reviewing the build.
6. The release workflow installs the exact published version from PyPI in a clean
   environment. Verify wheel/sdist, SHA-256 hashes, repository provenance, Trusted
   Publisher identity, attestations, and installation from a clean environment.
7. Run the post-release read-only CloudVPS smoke test and check documentation links.

## Monitoring diagnostics

`python tools/check_openapi_drift.py` checks both schema versions independently.
Exit 0 means a complete match, 1 means added/removed operations, and 2 means at
least one schema was unavailable or invalid (other versions are still reported).
The workflow summary includes the same report. Downloads are retried once;
client API mutations are never retried by this script.

For 0.2.1, v1 verification is incomplete because the public endpoint times out.
The reachable v2 schema adds four reseller operations, which remain outside the
SDK manifest pending a separate scope decision. Monitoring intentionally stays
non-green until these conditions are resolved; they are not suppressed for release.

## Recovery

- Reject the environment deployment to stop a release before upload.
- PyPI artifacts cannot be replaced. If an uploaded release is broken, yank it,
  document the reason, and publish a corrected patch version.
- Do not delete the GitHub Release or workflow logs; preserve the audit trail.
- If publishing identity is suspect, remove the PyPI Trusted Publisher, revoke
  remaining tokens, audit workflow changes and maintainers, then register the
  exact trusted workflow again.
