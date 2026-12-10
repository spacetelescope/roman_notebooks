"""Provide accessible names for the theme's navigation disclosure controls."""


def name_navigation_summaries(app, pagename, templatename, context, doctree):
    generate_toctree_html = context.get("generate_toctree_html")
    if generate_toctree_html is None:
        return

    def generate_named_toctree(*args, **kwargs):
        navigation = generate_toctree_html(*args, **kwargs)
        if not hasattr(navigation, "select"):
            return navigation
        for summary in navigation.select("li.has-children > details > summary"):
            if summary.get_text(strip=True) or any(
                summary.get(attr) for attr in ("aria-label", "aria-labelledby", "title")
            ):
                continue
            link = summary.parent.parent.find("a", recursive=False)
            if link and (title := link.get_text(" ", strip=True)):
                summary["aria-label"] = f"Toggle navigation for {title}"
        return navigation

    context["generate_toctree_html"] = generate_named_toctree


def setup(app):
    app.connect("html-page-context", name_navigation_summaries, priority=900)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
