import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import conf


class TestWebpackMacrosAccessibility(unittest.TestCase):
    def test_build_adds_level_one_heading_to_webpack_macros(self):
        with tempfile.TemporaryDirectory() as output_dir:
            macros_path = Path(output_dir) / '_static' / 'webpack-macros.html'
            macros_path.parent.mkdir()
            macros_path.write_text('{% macro body_post() %}{% endmacro %}\n', encoding='utf-8')

            connected_events = {}
            app = SimpleNamespace(
                outdir=output_dir,
                connect=lambda event, callback: connected_events.update({event: callback}),
            )
            conf.setup(app)
            connected_events['build-finished'](app, None)
            connected_events['build-finished'](app, None)

            content = macros_path.read_text(encoding='utf-8')
            self.assertIn('{% macro body_post() %}{% endmacro %}', content)
            self.assertEqual(content.count('<h1>Page assets</h1>'), 1)


if __name__ == '__main__':
    unittest.main()
