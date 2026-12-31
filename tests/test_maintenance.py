import contextlib
import io
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

from tools import check_maintenance as maintenance


class MaintenanceTests(unittest.TestCase):
    def run_report(self, *, ci=None, pulls=None, comparison=None, pypi=None, schema="0"):
        responses = [
            ci
            if ci is not None
            else {
                "workflow_runs": [
                    {
                        "status": "completed",
                        "conclusion": "success",
                        "html_url": "https://ci",
                    }
                ]
            },
            pulls if pulls is not None else [[]],
            comparison if comparison is not None else {"status": "ahead", "ahead_by": 3},
        ]
        if pypi is None:
            pypi = {"info": {"version": "0.2.1"}}
        with tempfile.TemporaryDirectory() as directory:
            summary = Path(directory) / "summary.md"
            with (
                patch.object(maintenance, "github_json", side_effect=responses) as github,
                patch.object(maintenance, "load_json", side_effect=[pypi]),
                patch.dict(
                    os.environ, {"OPENAPI_EXIT_CODE": schema, "GITHUB_STEP_SUMMARY": str(summary)}
                ),
                contextlib.redirect_stdout(io.StringIO()) as stdout,
            ):
                result = maintenance.main()
            self.assertIn(stdout.getvalue().strip(), summary.read_text())
            return result, stdout.getvalue(), github

    def test_healthy_report_and_paginated_dependabot(self):
        status, report, github = self.run_report(
            pulls=[
                [
                    {"number": 21, "user": {"login": "owner"}},
                ],
                [
                    {"number": 22, "user": {"login": "dependabot[bot]"}},
                ],
            ]
        )
        self.assertEqual(status, 0)
        self.assertIn("Dependabot: 1", report)
        self.assertIn("/pull/22", report)
        self.assertNotIn("/pull/21", report)
        self.assertIn("после опубликованного тега: 3", report)
        self.assertTrue(github.call_args_list[1].kwargs["paginate"])

    def test_api_drift_and_outage_remain_distinct(self):
        for schema, expected in (("1", 1), ("2", 2), ("", 2)):
            with self.subTest(schema=schema):
                status, report, github = self.run_report(schema=schema)
                self.assertEqual(status, expected)
                self.assertEqual(github.call_count, 3)
                self.assertIn("drift" if schema == "1" else "неполна", report)

    def test_failed_pending_and_missing_ci(self):
        for state, conclusion, expected in (
            ("completed", "failure", 1),
            ("in_progress", None, 2),
        ):
            with self.subTest(state=state):
                status, _, _ = self.run_report(
                    ci={
                        "workflow_runs": [
                            {
                                "status": state,
                                "conclusion": conclusion,
                                "html_url": "https://ci",
                            }
                        ]
                    }
                )
                self.assertEqual(status, expected)
        self.assertEqual(self.run_report(ci={"workflow_runs": []})[0], 2)

    def test_unavailable_sources_do_not_hide_other_results(self):
        status, report, _ = self.run_report(
            ci=subprocess.CalledProcessError(1, ["gh", "api"]),
            pypi=URLError("offline"),
        )
        self.assertEqual(status, 2)
        self.assertIn("CI: данные недоступны", report)
        self.assertIn("Dependabot: 0", report)
        self.assertIn("PyPI/сравнение: данные недоступны", report)

    def test_version_difference_is_information_not_automatic_release(self):
        status, report, _ = self.run_report(pypi={"info": {"version": "0.2.0"}})
        self.assertEqual(status, 0)
        self.assertIn("Версии различаются", report)

    def test_diverged_history_and_invalid_pull_pages_fail(self):
        self.assertEqual(self.run_report(comparison={"status": "diverged", "ahead_by": 1})[0], 1)
        self.assertEqual(self.run_report(pulls={"message": "unavailable"})[0], 2)

    def test_github_requests_are_bounded_read_only_cli_calls(self):
        with patch.object(maintenance.subprocess, "run") as run:
            run.return_value.stdout = "[]"
            self.assertEqual(maintenance.github_json("repos/owner/repo/pulls", paginate=True), [])
        args, kwargs = run.call_args
        self.assertEqual(args[0], ["gh", "api", "repos/owner/repo/pulls", "--paginate", "--slurp"])
        self.assertEqual(kwargs["timeout"], 45)
        self.assertNotIn("shell", kwargs)
