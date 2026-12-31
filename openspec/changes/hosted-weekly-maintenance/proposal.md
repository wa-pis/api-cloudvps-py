## Why

The local weekly heartbeat depends on the maintainer's computer being available.
Maintenance checks should run on GitHub-hosted runners instead.

## What Changes

- Extend the existing read-only OpenAPI workflow with a Tuesday 08:00 UTC
  (12:00 Europe/Samara) schedule and a manually dispatchable maintenance report.
- Report API drift/availability, latest master push CI, paginated Dependabot PRs,
  PyPI/checkout versions, and commits since the published version tag.
- Publish a Russian Actions summary even after schema failure, without cloud
  credentials, paid resources, automatic merges, issues, or releases.
- Pause the existing local heartbeat only after the hosted replacement is
  merged and its manual verification succeeds.

## Impact

No public SDK, dependencies, package version, or task 9.10 changes. Use only
read-only contents/actions/pull-request permissions and existing immutable
Action pins. Open PRs, version differences, and unreleased commits are
informational; failed CI/drift and incomplete checks are failures. Reports and
notification delivery move from the local chat to GitHub Actions.

Roll out through a reviewed PR and manual dispatch; keep the local heartbeat
active until cutover. Rollback reverts the workflow and resumes that heartbeat.
GitHub schedules may be delayed and public-repository schedules can be disabled
after 60 days without repository activity; no artificial activity is created.
