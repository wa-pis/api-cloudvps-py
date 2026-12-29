## Implementation

- [x] Isolate schema failures and preserve reporting from the remaining version.
- [x] Bound download retries and workflow duration; write the Actions summary.
- [x] Add offline regression checks for success, drift, invalid data, and outages.
- [x] Prepare 0.2.1 metadata and changelog with the existing Requests dependency.
- [x] Carry forward reviewed Dependabot Action pins.

## Verification and delivery

- [x] Validate OpenSpec, offline checks, distributions, and installed wheel.
- [x] Merge after required CI and publish through the protected PyPI workflow.
- [x] Verify the published package and document the unresolved provider outage/drift.
