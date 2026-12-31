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

## Live verification scope

Run post-release reads against the exact published version in an isolated
environment, selecting only `ReadOnlyLiveTests` and leaving
`CLOUDVPS_FULL_INTEGRATION` unset. Record the version, check outcomes, and the
fact that no mutations were made; never record tokens or account payloads.

Original modernization task 9.10 remains partial/deferred because a complete
mutating-operation, cleanup, and cost report is not available. Provider-side
`locked` restrictions and VPC deletion returning HTTP 501 are known limitations,
not successful lifecycle checks. Read-only success does not complete that task.
Do not rerun paid-resource or undeletable-VPC creation automatically; any further
mutating verification needs an explicit scope and cleanup decision.

## Monitoring diagnostics

`python tools/check_openapi_drift.py` checks both schema versions independently.
Exit 0 means a match after explicit exclusions, 1 means added/removed operations,
and 2 means at least one schema was unavailable or invalid (other versions are
still reported).
The workflow summary includes the same report. Downloads are retried once;
client API mutations are never retried by this script.

The following v2 method-path pairs are intentionally unsupported. Monitoring
reports them as `unsupported (excluded from drift)` without failing the check:

- `GET /reseller/environments/consumption`
- `GET /reseller/get_reseller_client_balance`
- `POST /reseller/recharge`
- `POST /reseller/refund`

The exact exclusions are recorded in `UNSUPPORTED_OPERATIONS` in the monitoring
script, not the SDK endpoint manifest. New reseller paths or methods still fail
the check, as do removals of supported operations. If an excluded operation is
implemented later, its manifest entry takes precedence over the exclusion.

During 0.2.1 verification, the public v1 endpoint timed out. Schema availability
errors remain failures (exit 2); reseller exclusions do not suppress them.

## Hosted weekly maintenance

The existing `openapi-drift.yml` workflow keeps Monday 06:17 UTC OpenAPI checks
and adds Tuesday 08:00 UTC (12:00 Europe/Samara) maintenance reports. Manual
dispatch runs both checks. Tuesday's report runs even when the schema check
fails and distinguishes API drift (exit 1) from incomplete verification (exit 2).

The Russian Actions summary links the latest master push CI, all open Dependabot
PRs, and the comparison between the PyPI version tag and the checked-out commit.
Version differences, unreleased commits, and open dependency PRs are informational;
they do not cause merges or publication. Failed CI, API drift, or unavailable
sources fail the workflow. The report uses `gh` and the Python standard library,
with read-only contents/actions/pull-request permissions and no cloud/PyPI secrets.
It never runs authenticated cloud smoke tests or deferred lifecycle task 9.10.

Reports live in GitHub Actions, not automatic messages in the Codex chat. Configure
[Actions notifications](https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs)
to receive failures. The local heartbeat is paused only after the hosted
replacement is merged and manually verified; resume it if that migration is reverted.

[GitHub schedule limitations](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule)
still apply: execution may be delayed, and scheduled workflows in a public repo
can be disabled after 60 days without repository activity. Monitoring never
generates artificial commits to bypass that limit.

## Recovery

- Reject the environment deployment to stop a release before upload.
- PyPI artifacts cannot be replaced. If an uploaded release is broken, yank it,
  document the reason, and publish a corrected patch version.
- Do not delete the GitHub Release or workflow logs; preserve the audit trail.
- If publishing identity is suspect, remove the PyPI Trusted Publisher, revoke
  remaining tokens, audit workflow changes and maintainers, then register the
  exact trusted workflow again.
