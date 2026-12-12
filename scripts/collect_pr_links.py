"""Write newly introduced reader-facing HTTP(S) links to a Markdown manifest."""

import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
from urllib.parse import urlsplit

from markdown_it import MarkdownIt


# Share one parser so reference-style links and autolinks work like regular links.
markdown = MarkdownIt("gfm-like")


class HTMLLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if value and (tag, key) in {("a", "href"), ("img", "src")}:
                self.links.add(value)


def markdown_links(source):
    links = set()
    html = HTMLLinks()

    def walk(tokens):
        for token in tokens:
            if token.type in {"link_open", "image"}:
                target = token.attrGet("href" if token.type == "link_open" else "src")
                if target:
                    links.add(target)
            elif token.type in {"html_inline", "html_block"}:
                html.feed(token.content)
            walk(token.children or ())

    walk(markdown.parse(source))
    html.close()
    # Do not send local image paths, special schemes, or incomplete URLs to Lychee.
    result = set()
    for link in links | html.links:
        try:
            parsed = urlsplit(link)
        except ValueError:
            continue
        if parsed.scheme in {"http", "https"} and parsed.netloc:
            result.add(link)
    return result


def file_links(path, content):
    if path.endswith(".ipynb"):
        # Scan Markdown cells, not code samples, output, or notebook metadata.
        notebook = json.loads(content)
        return set().union(*(
            markdown_links("".join(cell.get("source", "")))
            for cell in notebook["cells"]
            if cell["cell_type"] == "markdown"
        ))
    if path.endswith(".md"):
        return markdown_links(content)
    return set()


def git(*args):
    return subprocess.check_output(["git", *args])


def new_links(base, head):
    # Compare with the merge base; changes already on main aren't part of the PR.
    start = git("merge-base", base, head).decode().strip()
    changes = iter(git("diff", "--name-status", "-z", "-M", start, head).split(b"\0"))
    additions = set()
    for status in changes:
        if not status:
            break
        before = next(changes).decode()
        after = next(changes).decode() if status.startswith(b"R") else before
        if status.startswith(b"D") or not after.endswith((".md", ".ipynb")):
            continue
        # Diff per file, so reusing a URL from some other document still tests it
        # when it appears for the first time in this one.
        prior = set()
        if not status.startswith(b"A") and before.endswith((".md", ".ipynb")):
            prior = file_links(before, git("show", f"{start}:{before}").decode())
        current = file_links(after, git("show", f"{head}:{after}").decode())
        additions.update(current - prior)
    return additions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base")
    parser.add_argument("head")
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    links = sorted(new_links(args.base, args.head))
    # Angle-bracket autolinks retain query strings, parentheses, and fragments.
    args.manifest.write_text(
        "".join(f"- <{link}>\n" for link in links),
        encoding="utf-8",
    )
    print(f"Found {len(links)} new or changed external link(s).")


if __name__ == "__main__":
    main()
