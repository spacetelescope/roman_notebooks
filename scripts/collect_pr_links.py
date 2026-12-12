"""Collect whole changed documents and report Lychee failures by kind."""

import argparse
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import shutil
import subprocess
from urllib.parse import unquote, urldefrag, urlsplit


def collect(base, head, target):
    # Keep the entire changed document: unrelated edits must not hide stale URLs.
    start = subprocess.check_output(["git", "merge-base", base, head]).strip()
    paths = subprocess.check_output([
        "git", "diff", "--name-only", "--diff-filter=ACMR", "-z",
        os.fsdecode(start), head, "--", "*.md", "*.ipynb",
    ])
    count = 0
    for raw in paths.split(b"\0"):
        if not raw:
            continue
        source = Path(os.fsdecode(raw))
        folder = target / source.parent
        folder.mkdir(parents=True, exist_ok=True)
        if source.suffix == ".md":
            shutil.copyfile(source, folder / source.name)
        else:
            subprocess.run([
                "jupyter", "nbconvert", "--to", "markdown", "--output-dir",
                str(folder), "--output", source.stem + ".notebook.md",
                str(source),
            ], check=True)
        count += 1
    return count


# On the hosted runner, Lychee loses connections to these STScI hosts while
# curl verifies them successfully. Use a second client only for that case.
CURL_FALLBACK_HOSTS = {"roman-docs.stsci.edu", "outerspace.stsci.edu"}


class Anchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = set()

    def handle_starttag(self, tag, attrs):
        self.targets.update(
            value for key, value in attrs
            if value and (key == "id" or (tag == "a" and key == "name"))
        )


def allowed_curl_url(url):
    try:
        parsed = urlsplit(url)
    except ValueError:
        return False
    return parsed.scheme == "https" and parsed.netloc.lower() in CURL_FALLBACK_HOSTS


def fetch_with_curl(url):
    # Use the system trust store. Check each redirect before following it.
    # No proxy override, no TLS downgrade, and no configuration from a curlrc.
    for _ in range(6):
        if not allowed_curl_url(url):
            return None, "", b""
        r = subprocess.run([
            "curl", "-q", "--silent", "--show-error", "--proto", "=https",
            "--connect-timeout", "5", "--max-time", "12", "--max-filesize",
            str(8 * 1024 * 1024), "--write-out",
            "\nCURL_RESULT:%{http_code}\t%{content_type}\t%{redirect_url}",
            "--", url,
        ], capture_output=True, timeout=15)
        if r.returncode:
            return None, "", b""
        _, marker, trailer = r.stdout.rpartition(b"\nCURL_RESULT:")
        code, content_type, redirect = trailer.decode(errors="replace").split("\t", 2)
        if not marker:
            return None, "", b""
        if redirect and int(code) in {301, 302, 303, 307, 308}:
            url = redirect
            continue
        return int(code), content_type, r.stdout[:-(len(marker) + len(trailer))]
    return None, "", b""


def check_with_curl(url, cache):
    if not allowed_curl_url(url):
        return None
    page, fragment = urldefrag(url)
    if page not in cache:
        if len(cache) >= 12:
            return None  # Keep the retry budget bounded on larger PRs.
        try:
            cache[page] = fetch_with_curl(page)
        except (OSError, subprocess.TimeoutExpired, ValueError):
            cache[page] = (None, "", b"")
    code, content_type, body = cache[page]
    if code in (404, 410):
        return False, f"HTTP {code} confirmed by curl"
    if code is None or not 200 <= code < 300:
        return None
    if fragment:
        # This fallback verifies HTML anchors, not text directives or PDF fragments.
        if "html" not in content_type.lower() or fragment.startswith(":~:"):
            return None
        parser = Anchors()
        parser.feed(body.decode("utf-8", errors="replace"))
        if unquote(fragment) not in parser.targets:
            return False, "HTML anchor not found by curl"
    return True, f"HTTP {code} verified by curl" + (" (anchor found)" if fragment else "")


def classify(report, fallback=None):
    # Lychee v0.24.2 puts timeouts beside, not inside, the main error map.
    blocking, unverified, verified = [], [], []
    cache = {}
    for name, count_key in (("error_map", "errors"), ("timeout_map", "timeouts")):
        actual = 0
        for path, entries in report[name].items():
            for entry in entries:
                actual += 1
                status = entry["status"]
                message = status["text"]
                details = status.get("details", "")
                code = status.get("code")
                # Explicit HTTP responses (including 404/410) remain blocking.
                # Warn only on recognized transport failures, never unknown errors.
                transport = code is None and (
                    name == "timeout_map"
                    or message.startswith(("Network error:", "SSL ", "TLS "))
                    or details.startswith(("SSL ", "TLS "))
                )
                span = entry.get("span") or {}
                line = span.get("line", "?")
                url = entry["url"]
                retry = fallback(url, cache) if transport and fallback else None
                dest = unverified if transport else blocking
                explanation = details or message
                if retry is not None:
                    worked, explanation = retry
                    dest = verified if worked else blocking
                dest.append(f"{path}:{line} | {url} | {explanation}")
        if actual != report[count_key]:
            raise ValueError(f"Lychee {name} did not account for every reported result")
    return blocking, unverified, verified


def summarize(report_path, exit_code, summary, fallback=None):
    if exit_code not in (0, 2):
        raise ValueError(f"Link checker did not complete normally (exit {exit_code})")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    blocking, unverified, verified = classify(report, fallback)
    if bool(blocking or unverified or verified) != (exit_code == 2):
        raise ValueError("Lychee exit code did not match the reported failures")

    with summary.open("a", encoding="utf-8") as out:
        print("## PR link check\n", file=out)
        print(
            f'{report["total"]} link references: {len(blocking)} blocking, '
            f'{len(unverified)} could not be verified, '
            f'{len(verified)} verified by the second client.\n', file=out,
        )
        for heading, entries in (("Blocking link errors", blocking),
                                 ("Could not verify (not blocking)", unverified),
                                 ("Verified by curl after a Lychee error", verified)):
            if entries:
                print(f"### {heading}\n", file=out)
                print(f"<pre>{escape(chr(10).join(entries))}</pre>\n", file=out)
    if unverified:
        print(f"::warning::{len(unverified)} link references could not be verified; see the job summary.")
    return int(bool(blocking))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    gather = sub.add_parser("collect")
    gather.add_argument("base")
    gather.add_argument("head")
    gather.add_argument("target", type=Path)
    results = sub.add_parser("summarize")
    results.add_argument("report", type=Path)
    results.add_argument("exit_code", type=int)
    results.add_argument("summary", type=Path)
    args = parser.parse_args()
    if args.command == "collect":
        print(collect(args.base, args.head, args.target))
        return 0
    return summarize(args.report, args.exit_code, args.summary, check_with_curl)


if __name__ == "__main__":
    raise SystemExit(main())
