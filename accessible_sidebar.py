"""Give generated sidebar disclosure controls accessible names."""

from bs4 import BeautifulSoup


def name_sidebar_controls(app, pagename, templatename, context, doctree):
    generate_toctree_html = context.get("generate_toctree_html")
    if generate_toctree_html is None:
        return

    def generate_named_toctree(*args, **kwargs):
        html = generate_toctree_html(*args, **kwargs)
        kind = args[0] if args else kwargs.get("kind")
        if kind != "sidebar" or not html:
            return html

        soup = BeautifulSoup(str(html), "html.parser")
        for summary in soup.select("li.has-children > a.reference + details > summary"):
            if summary.get_text(strip=True) or any(
                summary.get(attr) for attr in ("aria-label", "aria-labelledby", "title")
            ):
                continue
            link = summary.parent.find_previous_sibling("a", class_="reference")
            title = link.get_text(" ", strip=True)
            if title:
                summary["aria-label"] = f"Toggle navigation for {title}"
        return str(soup)

    context["generate_toctree_html"] = generate_named_toctree


def setup(app):
    app.connect("html-page-context", name_sidebar_controls, priority=900)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
