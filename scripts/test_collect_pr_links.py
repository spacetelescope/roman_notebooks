import json
import os
from pathlib import Path
import tempfile
import unittest

from collect_pr_links import file_links, git, markdown_links, new_links


class LinkParsingTests(unittest.TestCase):
    def test_markdown_html_reference_and_autolinks(self):
        links = markdown_links(
            '[reference][doc] and <https://example.test/auto>\n\n'
            '<div><a href="https://example.test/html?a=1&amp;b=2">HTML</a>'
            '<img src="https://example.test/image.png"></div>\n\n'
            '[doc]: https://example.test/reference\n\n'
            '[parentheses](https://example.test/a_(b)#x)\n'
            'https://example.test/plain\n'
        )
        self.assertEqual(links, {
            'https://example.test/auto',
            'https://example.test/html?a=1&b=2',
            'https://example.test/image.png',
            'https://example.test/reference',
            'https://example.test/a_(b)#x',
            'https://example.test/plain',
        })

    def test_notebook_does_not_scan_local_images_metadata_or_code(self):
        source = json.dumps({
            'metadata': {'url': 'https://example.test/meta'},
            'cells': [
                {'cell_type': 'code', 'source': ['https://example.test/code']},
                {'cell_type': 'markdown', 'source': [
                    '![plot](plot.png) <img src="plot.png">\n',
                    '`https://example.test/inline-code`\n',
                    '[read](https://example.test/doc)\n',
                ]},
            ],
        })
        self.assertEqual(file_links('guide.ipynb', source), {
            'https://example.test/doc',
        })


class GitDiffTests(unittest.TestCase):
    def setUp(self):
        home = os.getcwd()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        os.chdir(directory.name)
        self.addCleanup(os.chdir, home)
        git('init', '-q')
        git('config', 'user.name', 'Fixture')
        git('config', 'user.email', 'fixture@example.test')
        Path('existing.md').write_text('[old](https://example.test/old)\n')
        Path('rename me.md').write_text('[same](https://example.test/same)\n')
        Path('deleted.md').write_text('[gone](https://example.test/gone)\n')
        self.base = self.commit('base')

    @staticmethod
    def commit(message):
        git('add', '-A')
        git('commit', '-qm', message)
        return git('rev-parse', 'HEAD').decode().strip()

    def test_prose_rename_deletion_and_local_image_are_not_new_links(self):
        Path('existing.md').write_text(
            'New prose and ![plot](plot.png). [old](https://example.test/old)\n'
        )
        git('mv', 'rename me.md', 'renamed.md')
        Path('deleted.md').unlink()
        self.assertEqual(new_links(self.base, self.commit('edit')), set())

    def test_replacement_and_link_in_new_file_are_checked(self):
        Path('existing.md').write_text('[new](https://example.test/new#section)\n')
        Path('added.md').write_text('[reused](https://example.test/same)\n')
        self.assertEqual(new_links(self.base, self.commit('edit')), {
            'https://example.test/new#section',
            'https://example.test/same',
        })


if __name__ == '__main__':
    unittest.main()
