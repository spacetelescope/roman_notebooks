"""Give theme-generated sidebar disclosure controls accessible names."""


def label_sidebar_summaries(app, pagename, templatename, context, doctree):
    generate_toctree = context.get("generate_toctree_html")
    if generate_toctree is None:
        return

    def generate_labeled_toctree(kind, *args, **kwargs):
        toctree = generate_toctree(kind, *args, **kwargs)
        if kind == "sidebar" and not isinstance(toctree, str):
            for summary in toctree.select("li.has-children > details > summary"):
                if summary.get_text(strip=True) or any(
                    summary.get(attr) for attr in ("aria-label", "aria-labelledby", "title")
                ):
                    continue
                link = summary.parent.find_previous_sibling("a")
                section = link.get_text(" ", strip=True) if link else ""
                summary["aria-label"] = (
                    f"Toggle {section} navigation" if section else "Toggle navigation"
                )
        return toctree

    context["generate_toctree_html"] = generate_labeled_toctree


def setup(app):
    app.connect("html-page-context", label_sidebar_summaries, priority=900)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
