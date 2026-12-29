# 0.2.1 release evidence

- Release: https://github.com/wa-pis/api-cloudvps-py/releases/tag/v0.2.1
- Reviewed PR: https://github.com/wa-pis/api-cloudvps-py/pull/17
- Release commit: f9374cc13eefd4e457958747bc76c18e193d1907
- CI: https://github.com/wa-pis/api-cloudvps-py/actions/runs/52575239076
- Release build, protected OIDC publish, and PyPI installation verification:
  https://github.com/wa-pis/api-cloudvps-py/actions/runs/52575540684 (success).
- Python 3.11–3.14 CI passed. Offline suite: 26 passed, 2 live tests skipped.
- Ruff, formatting, strict OpenSpec validation, wheel/sdist builds, and Twine passed.
- Dependabot #13 merged; #14–#16 were incorporated in #17 and closed as superseded.
- PyPI SHA-256: wheel `b48b2fc0f04eba32777f8db2165079a3a390f03c18c5be1f7dc7cf3da397aa0a`;
  sdist `1260e26d6525b1d8f0b11c621bc407b2cdefe00de136609cd46d0946286c83e4`.

## Known limitations

At initial release verification, the live public-schema check exited 2: v1 TLS
handshake timed out, while v2 reported four new reseller operations (consumption,
balance, recharge, refund).
These remain visible and are not included in the SDK manifest. No authenticated
provider smoke test or resource mutation was performed during the initial
maintenance release verification; client resource behavior was unchanged.

A local weekly Tuesday 12:00 Europe/Samara heartbeat checks CI, OpenAPI,
Dependabot PRs and PyPI/master differences. Future merges and publications require
a separate instruction. The automation depends on the local device being available.

## Follow-up verification — 2026-12-29 UTC

After PR #19 was merged, the manually dispatched public-schema monitoring run
[52611240014](https://github.com/wa-pis/api-cloudvps-py/actions/runs/52611240014)
passed on master commit `54ba750d3b859171bcf3f84d9f19a48a4dcb895d`:
39 supported v1 operations and 2 supported v2 operations matched. The four
known reseller operations were reported as unsupported, without drift failures.
Both schemas were available in that run.

The authenticated read-only smoke suite was then run against the existing
isolated PyPI installation of `api-cloudvps-py==0.2.1` on Python 3.13, not the
repository source tree. The test definition was loaded from master commit
`54ba750d3b859171bcf3f84d9f19a48a4dcb895d`; the test target was explicitly
`ReadOnlyLiveTests`, with full-integration mode unset. The catalog region was
`openstack-sam1`.

Result: **all 15 reads returned HTTP 200**, the unittest passed in 6.777 seconds,
and the request guard recorded **15 GET requests, zero mutations**:

```text
balance, billing_history, history, images_v1, images_v2, ips, plans_v2,
prices, random_name, removed_servers, servers, sizes, snapshots, ssh_keys, vpcs
```

The in-process request guard rejected non-GET methods and any destination other
than `https://api.cloudvps.reg.ru`. The token was supplied through hidden terminal
input and held only in process memory/environment; no token or account response
payload was saved in repository evidence. No resource was created, changed, or
deleted, and no reseller or full-lifecycle operation was invoked.

This confirms authenticated read-path availability and non-empty responses,
not exhaustive response-schema, pagination, or mutating lifecycle coverage.
Original modernization task 9.10 remains partial/deferred as documented in its
[verification scope](../2026-08-12-modernize-full-cloudvps-client/release-evidence.md#full-lifecycle-verification-status-task-910).
