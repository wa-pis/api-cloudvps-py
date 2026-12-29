import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

from tools import check_openapi_drift as drift


class OpenApiDriftTests(unittest.TestCase):
    def run_comparison(self, responses):
        with tempfile.TemporaryDirectory() as directory:
            summary = Path(directory) / "summary.md"
            with (
                patch.object(drift, "load_json", side_effect=responses) as fetch,
                patch.dict(os.environ, {"GITHUB_STEP_SUMMARY": str(summary)}),
                contextlib.redirect_stdout(io.StringIO()) as output,
            ):
                status = drift.main()
            self.assertEqual(fetch.call_count, 2)
            self.assertIn(output.getvalue().strip(), summary.read_text())
            return status, output.getvalue()

    def test_unavailable_v1_still_reports_v2_drift(self):
        status, report = self.run_comparison(
            [URLError("timed out"), {"paths": {"/v2/new": {"get": {}}}}]
        )
        self.assertEqual(status, 2)
        self.assertIn("v1: schema unavailable", report)
        self.assertIn("v2 OpenAPI drift detected", report)
        self.assertIn("added:   GET /new", report)

    def matching_schemas(self):
        manifest = json.loads(
            (Path(drift.__file__).parents[1] / "cloudvps/endpoints.json").read_text()
        )
        schemas = []
        for version in drift.SCHEMAS:
            paths = {}
            for method, path in manifest[version]:
                paths.setdefault(path, {})[method.lower()] = {}
            schemas.append({"paths": paths})
        return schemas

    def schemas_with_reseller(self):
        schemas = self.matching_schemas()
        schemas[1]["paths"].update(
            {
                "/v2/reseller/environments/consumption": {"get": {}},
                "/v2/reseller/get_reseller_client_balance": {"get": {}},
                "/v2/reseller/recharge": {"post": {}},
                "/v2/reseller/refund": {"post": {}},
            }
        )
        return schemas

    def test_matching_and_changed_schemas_have_distinct_results(self):
        schemas = self.matching_schemas()
        self.assertEqual(self.run_comparison(schemas)[0], 0)
        schemas[1]["paths"]["/new"] = {"post": {}}
        self.assertEqual(self.run_comparison(schemas)[0], 1)

    def test_known_reseller_operations_are_reported_without_drift(self):
        status, report = self.run_comparison(self.schemas_with_reseller())
        self.assertEqual(status, 0)
        self.assertNotIn("drift detected", report)
        for operation in (
            "GET /reseller/environments/consumption",
            "GET /reseller/get_reseller_client_balance",
            "POST /reseller/recharge",
            "POST /reseller/refund",
        ):
            self.assertIn(f"unsupported (excluded from drift): {operation}", report)

    def test_unlisted_reseller_operations_still_report_drift(self):
        for path, method in (
            ("/v2/reseller/new", "get"),
            ("/v2/reseller/refund", "delete"),
        ):
            with self.subTest(path=path, method=method):
                schemas = self.schemas_with_reseller()
                schemas[1]["paths"].setdefault(path, {})[method] = {}
                status, report = self.run_comparison(schemas)
                self.assertEqual(status, 1)
                self.assertIn(f"added:   {method.upper()} {path[3:]}", report)

    def test_reseller_exclusion_does_not_hide_removed_supported_operations(self):
        schemas = self.schemas_with_reseller()
        path = next(iter(schemas[1]["paths"]))
        del schemas[1]["paths"][path]
        status, report = self.run_comparison(schemas)
        self.assertEqual(status, 1)
        self.assertIn("removed:", report)

    def test_known_reseller_operations_do_not_hide_unavailable_schema(self):
        schemas = self.schemas_with_reseller()
        schemas[0] = URLError("timed out")
        status, report = self.run_comparison(schemas)
        self.assertEqual(status, 2)
        self.assertIn("v1: schema unavailable", report)
        self.assertIn("v2: unsupported (excluded from drift):", report)
        self.assertNotIn("drift detected", report)

    def test_supported_manifest_entry_takes_precedence_over_exclusion(self):
        schemas = self.matching_schemas()
        path = next(iter(schemas[1]["paths"]))
        method = next(iter(schemas[1]["paths"][path])).upper()
        operation = (method, path)
        with patch.dict(drift.UNSUPPORTED_OPERATIONS, {"v2": {operation}}):
            self.assertEqual(self.run_comparison(schemas)[0], 0)
            del schemas[1]["paths"][path]
            status, report = self.run_comparison(schemas)
        self.assertEqual(status, 1)
        self.assertIn(f"removed: {method} {path}", report)

    def test_malformed_schema_does_not_stop_other_version(self):
        status, report = self.run_comparison([{"paths": []}, {"paths": {}}])
        self.assertEqual(status, 2)
        self.assertIn("schema must contain a paths object", report)
        self.assertIn("v2 OpenAPI drift detected", report)

    def test_download_retries_are_bounded(self):
        with (
            patch.object(drift, "urlopen", side_effect=URLError("offline")) as fetch,
            patch.object(drift.time, "sleep") as sleep,
        ):
            with self.assertRaises(URLError):
                drift.load_json(drift.SCHEMAS["v1"])
        self.assertEqual(fetch.call_count, 2)
        sleep.assert_called_once_with(1)
