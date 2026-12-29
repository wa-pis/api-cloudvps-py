#!/usr/bin/env python3
"""Compare the committed endpoint manifest with live REG.Cloud OpenAPI schemas."""

import json
import os
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

SCHEMAS = {
    "v1": "https://api.cloudvps.reg.ru/v1/openapi.json",
    "v2": "https://api.cloudvps.reg.ru/v2/api/swagger.json",
}
METHODS = {"GET", "POST", "PUT", "DELETE", "PATCH"}
# Reseller billing is intentionally outside SDK scope; do not ignore the whole namespace.
UNSUPPORTED_OPERATIONS = {
    "v2": {
        ("GET", "/reseller/environments/consumption"),
        ("GET", "/reseller/get_reseller_client_balance"),
        ("POST", "/reseller/recharge"),
        ("POST", "/reseller/refund"),
    },
}


def load_json(url):
    request = Request(url, headers={"User-Agent": "api-cloudvps-py-openapi-drift/0.2"})
    for attempt in range(2):
        try:
            with urlopen(request, timeout=15) as response:  # noqa: S310 - fixed HTTPS URLs
                return json.load(response)
        except (URLError, TimeoutError, OSError):
            if attempt == 1:
                raise
            time.sleep(1)


def inventory(version, schema):
    if not isinstance(schema, dict) or not isinstance(schema.get("paths"), dict):
        raise ValueError("schema must contain a paths object")
    operations = set()
    for path, path_item in schema["paths"].items():
        if not isinstance(path, str) or not isinstance(path_item, dict):
            raise ValueError("invalid OpenAPI path item")
        if version == "v2" and path.startswith("/v2/"):
            path = path[3:]
        for method in path_item:
            upper = method.upper()
            if upper in METHODS:
                operations.add((upper, path))
    return operations


def main():
    manifest_path = Path(__file__).parents[1] / "cloudvps" / "endpoints.json"
    manifest = json.loads(manifest_path.read_text())
    failed = False
    unavailable = False
    lines = []
    for version, url in SCHEMAS.items():
        expected = {tuple(operation) for operation in manifest[version]}
        try:
            actual = inventory(version, load_json(url))
        except (URLError, TimeoutError, OSError, ValueError) as error:
            unavailable = True
            lines.append(f"{version}: schema unavailable or invalid ({url}): {error}")
            continue
        unsupported = (actual - expected) & UNSUPPORTED_OPERATIONS.get(version, set())
        for operation in sorted(unsupported):
            lines.append(f"{version}: unsupported (excluded from drift): {' '.join(operation)}")
        added = sorted(actual - expected - unsupported)
        removed = sorted(expected - actual)
        if added or removed:
            failed = True
            lines.append(f"{version} OpenAPI drift detected")
            for operation in added:
                lines.append(f"  added:   {' '.join(operation)}")
            for operation in removed:
                lines.append(f"  removed: {' '.join(operation)}")
        else:
            lines.append(f"{version}: {len(actual - unsupported)} operations match")
    report = "\n".join(lines)
    print(report)
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as output:
            output.write(f"## OpenAPI comparison\n\n```text\n{report}\n```\n")
    return 2 if unavailable else int(failed)


if __name__ == "__main__":
    sys.exit(main())
