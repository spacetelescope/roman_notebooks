"""Prepare Roman release metadata using the version selected by CI.

Run from the repository root before committing or creating release tags.
--check is read-only and exits nonzero if files require changes.
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import subprocess
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

RELEASE_ZONE = ZoneInfo("America/New_York")

CALVER_RE = re.compile(r"20\d{2}\.[1-9]\d*\.(?:0|[1-9]\d*)")
KERNEL_RE = re.compile(
    r"(?:RomanNexus-|Roman Research Nexus[ \t]+)20\d{2}\.\d+(?:\.\d+)?",
    re.IGNORECASE,
)
REFERENCE_RE = re.compile(
    r"(?:RomanNexus-|Roman Research Nexus[ \t]+)"
    r"(\{VERSION\}|20\d{2}\.\d+(?:\.\d+)?)(?!\d|\.\d)",
    re.IGNORECASE,
)
UPDATED_RE = re.compile(
    r"^([ \t]*(?:\*\*)?Updated On:(?:\*\*)?[ \t]*)"
    r"([^\r\n]*?)([ \t]*(?:<br\s*/?>[ \t]*)?)(?=\r?$)",
    re.MULTILINE | re.IGNORECASE,
)
JSON_STRING = re.compile(r'"(?:[^"\\]|\\.)*"')
TEMPLATE = Path("contributing/notebook_template/notebook_template.ipynb")


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True, capture_output=True, text=True,
    ).stdout


def validate_calver(value: str) -> str:
    if not CALVER_RE.fullmatch(value):
        raise ValueError(f"Invalid Roman CalVer: {value!r}")
    return value


def replace_cff_field(text: str, key: str, value: str) -> str:
    """Replace a single root YAML field without rewriting the document."""
    pattern = re.compile(
        rf"^({re.escape(key)}:[ \t]*)"
        r'''("[^"\r\n]*"|'[^'\r\n]*'|[^#\r\n]*?)'''
        r"([ \t]*(?:#[^\r\n]*)?)(?=\r?$)",
        re.MULTILINE,
    )

    def replacement(match: re.Match) -> str:
        old = match.group(2)
        quote = old[0] if old and old[0] in ("'", '"') else ""
        return f"{match.group(1)}{quote}{value}{quote}{match.group(3)}"

    result, count = pattern.subn(replacement, text)
    if count != 1:
        raise ValueError(f"CITATION.cff must have exactly one root {key!r} field")
    return result


def update_citation(text: str, calver: str, release_date: str) -> str:
    before = yaml.safe_load(text)
    if not isinstance(before, dict):
        raise ValueError("CITATION.cff must contain a YAML mapping")
    result = replace_cff_field(text, "version", calver)
    result = replace_cff_field(result, "date-released", release_date)
    after = yaml.safe_load(result)

    if str(after.get("version")) != calver:
        raise ValueError("Citation version validation failed")
    if str(after.get("date-released")) != release_date:
        raise ValueError("Citation release date validation failed")

    ignored = {"version", "date-released"}
    if {k: v for k, v in before.items() if k not in ignored} != {
        k: v for k, v in after.items() if k not in ignored
    }:
        raise ValueError("Unrelated citation metadata changed")
    return result


def strings(value):
    """Yield JSON keys and string values in their original traversal order."""
    if isinstance(value, dict):
        for key, item in value.items():
            yield key
            yield from strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, str):
        yield value


def replace_json_strings(raw: str, before, after) -> str:
    """Edit only changed JSON string tokens; keep other bytes untouched.

    The updater must not add/remove/reorder keys or list items. A structural
    change or unsupported duplicate key fails closed instead of reformatting.
    """
    old = list(strings(before))
    new = list(strings(after))
    matches = list(JSON_STRING.finditer(raw))
    if not len(old) == len(new) == len(matches):
        raise ValueError("Notebook JSON string structure changed or has duplicate keys")
    chunks = []
    pos = 0
    for match, original, updated in zip(matches, old, new):
        token = match.group()
        if json.loads(token) != original:
            raise ValueError("Notebook JSON token order is inconsistent")
        if original != updated:
            chunks.append(raw[pos:match.start()])
            # Retain the token's existing Unicode representation where possible.
            escaped = bool(re.search(r"\\u[0-9a-fA-F]{4}", token)) and token.isascii()
            chunks.append(json.dumps(updated, ensure_ascii=escaped))
            pos = match.end()
    chunks.append(raw[pos:])
    result = "".join(chunks)
    if json.loads(result) != after:
        raise ValueError("Notebook metadata update did not round-trip")
    return result


def update_notebook(raw: str, calver: str, edited_on: str | None = None) -> str:
    before = json.loads(raw)
    after = copy.deepcopy(before)
    kernel = after.get("metadata", {}).get("kernelspec", {})
    name = kernel.get("name", "")
    display_name = kernel.get("display_name", "")

    # Don't overwrite custom or local Python kernels.
    if not any(
        isinstance(value, str) and KERNEL_RE.fullmatch(value)
        for value in (name, display_name)
    ):
        return raw
    if not all(isinstance(value, str) for value in (name, display_name)):
        raise ValueError("Roman kernelspec name and display_name must be strings")
    if not {"name", "display_name"} <= kernel.keys():
        raise ValueError("Roman kernelspec is missing name or display_name")

    year, major, _ = calver.split(".")
    display = f"RomanNexus-{year}.{major}"
    kernel["display_name"] = display
    kernel["name"] = display.lower()

    def update_markdown(source: str) -> str:
        source = REFERENCE_RE.sub(
            lambda m: "RomanNexus-{VERSION}" if m.group(1).upper() == "{VERSION}"
            else display,
            source,
        )
        if edited_on:
            source = UPDATED_RE.sub(
                lambda m: f"{m.group(1)}{edited_on}{m.group(3)}", source,
            )
        return source

    for cell in after["cells"]:
        if cell.get("cell_type") != "markdown":
            continue
        source = cell.get("source", "")
        if isinstance(source, list):
            cell["source"] = [update_markdown(line) for line in source]
        elif isinstance(source, str):
            cell["source"] = update_markdown(source)
        else:
            raise ValueError("Invalid Markdown source")

    if before == after:
        return raw
    return replace_json_strings(raw, before, after)


def previous_commit(root: Path, previous_calver: str) -> str | None:
    if not previous_calver:
        return None
    validate_calver(previous_calver)
    ref = f"refs/tags/{previous_calver}"
    commit = git(root, "rev-parse", "--verify", f"{ref}^{{commit}}").strip()
    # Refuse to silently use a release from another history.
    git(root, "merge-base", "--is-ancestor", commit, "HEAD")
    return commit


def last_edit_date(root: Path, baseline: str | None, path: Path) -> str | None:
    if not baseline or path == TEMPLATE:
        return None
    history = git(
        root, "log", "--format=%cI%x00%an%x00%ae%x00%cn%x00%ce",
        f"{baseline}..HEAD", "--", path.as_posix(),
    )
    for entry in history.splitlines():
        timestamp, *identities = entry.split("\0")
        # GitHub bots use a [bot] suffix. Keep normal GitHub web commits.
        if any(value.partition("@")[0].lower().endswith("[bot]") for value in identities):
            continue
        return datetime.fromisoformat(timestamp).astimezone(RELEASE_ZONE).date().isoformat()
    return None


def tracked_notebooks(root: Path) -> list[Path]:
    paths = [
        Path(path) for path in git(root, "ls-files", "-z", "--", "notebooks", str(TEMPLATE)).split("\0")
        if path.endswith(".ipynb")
    ]
    if TEMPLATE not in paths:
        raise ValueError(f"Missing tracked notebook template: {TEMPLATE}")
    if not any(path.parts[0] == "notebooks" for path in paths):
        raise ValueError("No tracked notebooks found")
    return sorted(set(paths))


def read_text(path: Path) -> str:
    # Preserve CRLF and any other existing newline formatting.
    return path.read_bytes().decode("utf-8")


def plan_updates(
    root: Path, calver: str, previous_calver: str, release_date: str,
) -> dict[Path, str]:
    validate_calver(calver)
    if date.fromisoformat(release_date).isoformat() != release_date:
        raise ValueError("Release date must use YYYY-MM-DD")
    baseline = previous_commit(root, previous_calver)
    citation = root / "CITATION.cff"
    original = read_text(citation)
    updated = update_citation(original, calver, release_date)
    changes = {citation: updated} if original != updated else {}

    for path in tracked_notebooks(root):
        absolute = root / path
        original = read_text(absolute)
        try:
            updated = update_notebook(original, calver, last_edit_date(root, baseline, path))
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"{path}: {exc}") from exc
        if original != updated:
            changes[absolute] = updated
    return changes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calver", required=True)
    parser.add_argument("--previous-calver", default="")
    parser.add_argument("--release-date", required=True)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    root = args.repo_root.resolve()
    changes = plan_updates(root, args.calver, args.previous_calver, args.release_date)
    for path, content in changes.items():
        print(f"{'Would update' if args.check else 'Updated'}: {path.relative_to(root)}")
        if not args.check:
            path.write_bytes(content.encode("utf-8"))
    print(f"{len(changes)} release metadata file(s) require changes.")
    return int(args.check and bool(changes))


if __name__ == "__main__":
    raise SystemExit(main())
