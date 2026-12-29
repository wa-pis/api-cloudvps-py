## Why

Reseller billing is outside the agreed SDK scope. Four known operations should
be visible as unsupported, not repeatedly fail monitoring as unexpected drift.

## What Changes

- Exclude exactly four known v2 method-path pairs from added-operation failures.
- Keep them visible as unsupported in console and Actions summaries.
- Preserve detection of other additions, supported-operation removals, and
  unavailable or invalid schemas. Document the scope and add regression tests.

## Impact

No public client, manifest, dependency, or credential changes. No reseller API
calls or cloud mutations. Roll out through the existing monitoring workflow;
revert this change to restore the previous reporting policy. No PyPI release
is required because the change only affects repository monitoring and docs.
