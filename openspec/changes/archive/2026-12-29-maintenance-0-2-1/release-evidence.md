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

Live public-schema verification exits 2: v1 TLS handshake times out, while v2
reports four new reseller operations (consumption, balance, recharge, refund).
These remain visible and are not included in the SDK manifest. No authenticated
provider smoke test or resource mutation was performed for this maintenance
release; client resource behavior is unchanged.

A local weekly Tuesday 12:00 Europe/Samara heartbeat checks CI, OpenAPI,
Dependabot PRs and PyPI/master differences. Future merges and publications require
a separate instruction. The automation depends on the local device being available.
