# Branch verification

- PR: https://github.com/wa-pis/api-cloudvps-py/pull/21
- Implementation commit: `beefdc262bcb2dd600cd894ae7e2e24f7247ab54`
- Required CI: https://github.com/wa-pis/api-cloudvps-py/actions/runs/52790393458
  All six checks passed (Python 3.11–3.14, package, CI gate).
- Local suite: 38 passed, 2 opt-in live tests skipped; Ruff lint/format and
  strict OpenSpec validation passed.
- Manual hosted run:
  https://github.com/wa-pis/api-cloudvps-py/actions/runs/52790388608/attempts/1
  GitHub accepted the workflow syntax and enforced contents/actions/pull-request
  read permissions. The summary reported successful master CI, zero open
  Dependabot PRs, matching PyPI/checkout version 0.2.1, and four commits since
  the published tag.
- The initial hosted run intentionally remained failed with exit 2 because the
  public v2 schema TLS handshake timed out, while all 39 v1 operations matched.
  The downstream report still ran, received the exact schema status 2, and
  reported incomplete verification rather than drift or a false green result.

The default-branch cutover is not complete in this branch. The local heartbeat
remains active until the reviewed change is merged and production verification
is recorded. No cloud credentials, resources, release, or task 9.10 operations
were involved.
