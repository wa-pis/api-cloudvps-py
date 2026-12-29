import contextlib
import io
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

    def test_matching_and_changed_schemas_have_distinct_results(self):
        import json

        manifest = json.loads(
            (Path(drift.__file__).parents[1] / "cloudvps/endpoints.json").read_text()
        )
        schemas = []
        for version in drift.SCHEMAS:
            paths = {}
            for method, path in manifest[version]:
                paths.setdefault(path, {})[method.lower()] = {}
            schemas.append({"paths": paths})
        self.assertEqual(self.run_comparison(schemas)[0], 0)
        schemas[1]["paths"]["/new"] = {"post": {}}
        self.assertEqual(self.run_comparison(schemas)[0], 1)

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
