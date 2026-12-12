import json
from pathlib import Path
import tempfile
import unittest

from collect_pr_links import classify, summarize


def result(status):
    return {"url": "https://example.test/a", "status": status,
            "span": {"line": 8, "column": 1}}


def report(errors=(), timeouts=()):
    return {
        "total": len(errors) + len(timeouts),
        "errors": len(errors),
        "timeouts": len(timeouts),
        "error_map": {"tutorial.md": list(errors)},
        "timeout_map": {"tutorial.md": list(timeouts)},
    }


class ReportTests(unittest.TestCase):
    def test_explicit_http_errors_stay_blocking(self):
        failures = [result({"code": code, "text": f"Rejected status code: {code}"})
                    for code in (404, 410, 500)]
        blocking, unverified = classify(report(failures))
        self.assertEqual(len(blocking), 3)
        self.assertEqual(unverified, [])

    def test_network_tls_and_timeout_are_unverified(self):
        failures = [
            result({"text": "Network error: Connection closed"}),
            result({"text": "Error", "details": "SSL certificate not trusted"}),
        ]
        timeout = result({"text": "Timeout", "details": "Request timed out"})
        blocking, unverified = classify(report(failures, [timeout]))
        self.assertEqual(blocking, [])
        self.assertEqual(len(unverified), 3)

    def test_mixed_results_block_and_still_report_network_problem(self):
        payload = report([
            result({"text": "Rejected status code: 404", "code": 404}),
            result({"text": "Network error: Connection closed"}),
        ])
        with tempfile.TemporaryDirectory() as root:
            doc = Path(root) / "report.json"
            summary = Path(root) / "summary.md"
            doc.write_text(json.dumps(payload))
            self.assertEqual(summarize(doc, 2, summary), 1)
            self.assertIn("Blocking link errors", summary.read_text())
            self.assertIn("Could not verify", summary.read_text())

    def test_transport_only_succeeds_but_keeps_warning_in_summary(self):
        payload = report([result({"text": "Network error: Connection closed"})])
        with tempfile.TemporaryDirectory() as root:
            doc = Path(root) / "report.json"
            summary = Path(root) / "summary.md"
            doc.write_text(json.dumps(payload))
            self.assertEqual(summarize(doc, 2, summary), 0)
            self.assertIn("Could not verify", summary.read_text())

    def test_unknown_failure_and_bad_reports_do_not_pass(self):
        payload = report([result({"text": "Something unexpected"})])
        self.assertEqual(len(classify(payload)[0]), 1)
        payload["errors"] = 2
        with self.assertRaises(ValueError):
            classify(payload)
        with self.assertRaises(ValueError):
            summarize(Path("missing.json"), 1, Path("unused.md"))

    def test_checker_crash_or_missing_json_cannot_be_treated_as_clean(self):
        with tempfile.TemporaryDirectory() as root:
            doc = Path(root) / "report.json"
            summary = Path(root) / "summary.md"
            with self.assertRaises(FileNotFoundError):
                summarize(doc, 2, summary)
            doc.write_text(json.dumps(report()))
            with self.assertRaises(ValueError):
                summarize(doc, 2, summary)


if __name__ == "__main__":
    unittest.main()
