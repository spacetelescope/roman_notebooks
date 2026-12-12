"""Collect whole changed documents and report Lychee failures by kind."""

import argparse
from html import escape
import json
import os
from pathlib import Path
import shutil
import subprocess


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


def classify(report):
    # Lychee v0.24.2 puts timeouts beside, not inside, the main error map.
    blocking, unverified = [], []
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
                dest = unverified if transport else blocking
                dest.append(f'{path}:{line} | {entry["url"]} | {details or message}')
        if actual != report[count_key]:
            raise ValueError(f"Lychee {name} did not account for every reported result")
    return blocking, unverified


def summarize(report_path, exit_code, summary):
    if exit_code not in (0, 2):
        raise ValueError(f"Link checker did not complete normally (exit {exit_code})")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    blocking, unverified = classify(report)
    if bool(blocking or unverified) != (exit_code == 2):
        raise ValueError("Lychee exit code did not match the reported failures")

    with summary.open("a", encoding="utf-8") as out:
        print("## PR link check\n", file=out)
        print(
            f'{report["total"]} link references: {len(blocking)} blocking, '
            f'{len(unverified)} could not be verified.\n', file=out,
        )
        for heading, entries in (("Blocking link errors", blocking),
                                 ("Could not verify (not blocking)", unverified)):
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
    return summarize(args.report, args.exit_code, args.summary)


if __name__ == "__main__":
    raise SystemExit(main())
