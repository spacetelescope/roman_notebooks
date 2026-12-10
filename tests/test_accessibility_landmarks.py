from pathlib import Path
import unittest

import yaml


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class AccessibilityLandmarksTest(unittest.TestCase):
    def test_theme_header_is_an_explicit_banner_landmark(self):
        layout = (REPOSITORY_ROOT / "_templates" / "layout.html").read_text()

        self.assertRegex(
            layout,
            r'<header id="pst-header"[^>]*role="banner">[\s\S]*?'
            r'include "sections/header.html"[\s\S]*?</header>',
        )

    def test_custom_theme_template_directory_is_configured(self):
        with (REPOSITORY_ROOT / "_config.yml").open() as config_file:
            config = yaml.safe_load(config_file)

        self.assertIn(
            "_templates", config["sphinx"]["config"]["templates_path"]
        )


if __name__ == "__main__":
    unittest.main()
