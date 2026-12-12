import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from collect_pr_links import check_with_curl, classify, summarize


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
        blocking, unverified, _ = classify(report(failures))
        self.assertEqual(len(blocking), 3)
        self.assertEqual(unverified, [])

    def test_network_tls_and_timeout_are_unverified(self):
        failures = [
            result({"text": "Network error: Connection closed"}),
            result({"text": "Error", "details": "SSL certificate not trusted"}),
        ]
        timeout = result({"text": "Timeout", "details": "Request timed out"})
        blocking, unverified, _ = classify(report(failures, [timeout]))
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


class CurlFallbackTests(unittest.TestCase):
    def test_html_anchors_and_cache(self):
        page = "https://roman-docs.stsci.edu/example"
        with patch("collect_pr_links.fetch_with_curl", return_value=(
            200, "text/html", b'<h2 id="correct">Section</h2>',
        )) as fetch:
            cache = {}
            self.assertTrue(check_with_curl(page + "#correct", cache)[0])
            self.assertFalse(check_with_curl(page + "#stale", cache)[0])
            fetch.assert_called_once_with(page)

    def test_out_of_scope_and_transport_remain_unverified(self):
        with patch("collect_pr_links.fetch_with_curl", return_value=(None, "", b"")) as fetch:
            self.assertIsNone(check_with_curl("https://example.test/a", {}))
            self.assertIsNone(check_with_curl("http://roman-docs.stsci.edu/example", {}))
            self.assertIsNone(check_with_curl("https://roman-docs.stsci.edu/example", {}))
            fetch.assert_called_once()

    def test_verified_fallback_does_not_mask_a_confirmed_http_failure(self):
        payload = report([
            result({"text": "Network error: Connection closed"}),
            result({"text": "404 Not Found", "code": 404}),
        ])
        blocking, unverified, verified = classify(payload, lambda url, cache: (True, "OK"))
        self.assertEqual(len(blocking), 1)
        self.assertEqual(unverified, [])
        self.assertEqual(len(verified), 1)


if __name__ == "__main__":
    unittest.main()
