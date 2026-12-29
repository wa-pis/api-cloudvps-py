## Why

OpenAPI monitoring stops on a v1 network error, hiding changes to v2. The
published package also predates the merged Requests minimum-version update.

## What Changes

- Independently compare both schemas, retry public downloads once, distinguish
  drift from unavailable/invalid schemas, and write an Actions summary.
- Update the reviewed immutable Action pins from Dependabot PRs.
- Release 0.2.1 with Requests >=2.34.2,<3 and unchanged client interfaces.

## Impact

No transport migration, async API, paid resources, or reseller operations.
Only public schema GETs are retried. Publishing keeps the existing protected
environment and OIDC identity. Rollback is a revert before publication or a
corrected patch release afterwards; published artifacts are never overwritten.
