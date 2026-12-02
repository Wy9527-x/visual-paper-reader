from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.build_reader import (  # noqa: E402
    DataError, render_document, validate_document, safe_url, mark_english,
)
from scripts.validate_reader import ReaderInspector, validate_html  # noqa: E402
from scripts.validate_skill import validate_skill  # noqa: E402

EXAMPLE_DIR = ROOT / 'examples' / 'illustrative-uav-paper'
EXAMPLE_DATA = json.loads((EXAMPLE_DIR / 'paper.json').read_text(encoding='utf-8'))


class ReaderTests(unittest.TestCase):
    def test_example_builds_and_inlines_everything(self):
        out = render_document(EXAMPLE_DATA, EXAMPLE_DIR)
        self.assertIn('<!DOCTYPE html>', out)
        self.assertIn('data:image/svg+xml;base64,', out)
        self.assertIn('diagram-svg', out)
        self.assertIn('chart-svg', out)
        self.assertIn('class="inline-figures"', out)
        self.assertIn('class="chinese"', out)
        self.assertIn('class="english"', out)
        self.assertNotIn('<iframe', out)
        inspector = ReaderInspector()
        inspector.feed(out)
        self.assertGreaterEqual(inspector.figures, 3)
        self.assertEqual(inspector.inline_scripts, 1)
        self.assertEqual(inspector.inline_css, 1)
        self.assertEqual(inspector.errors, [])

    def test_source_markup_is_escaped(self):
        data = copy.deepcopy(EXAMPLE_DATA)
        data['sections'][0]['blocks'][0]['chinese'] = '<script>alert("bad")</script>'
        out = render_document(data, EXAMPLE_DIR)
        self.assertIn('&lt;script&gt;alert(', out)
        self.assertNotIn('<script>alert("bad")</script>', out)

    def test_javascript_url_is_rejected(self):
        data = copy.deepcopy(EXAMPLE_DATA)
        data['meta']['source_url'] = 'javascript:alert(1)'
        with self.assertRaises(DataError):
            render_document(data, EXAMPLE_DIR)

    def test_absolute_or_parent_image_path_is_rejected(self):
        data = copy.deepcopy(EXAMPLE_DATA)
        figure = data['sections'][0]['blocks'][0]['figures'][0]
        for bad in ['../../private/sample.svg', '/tmp/test.svg', 'https://example.org/fig.png']:
            figure['path'] = bad
            with self.assertRaises(DataError, msg=bad):
                validate_document(data, EXAMPLE_DIR)

    def test_inconsistent_chart_data_is_rejected(self):
        data = copy.deepcopy(EXAMPLE_DATA)
        figure = data['sections'][2]['blocks'][0]['figures'][0]
        figure['series'][0]['values'] = [100, 50]
        with self.assertRaises(DataError):
            validate_document(data, EXAMPLE_DIR)

    def test_overlapping_highlights_are_rejected(self):
        with self.assertRaises(DataError):
            mark_english('clear scientific evidence', [
                {'text': 'scientific evidence', 'kind': 'evidence'},
                {'text': 'clear scientific', 'kind': 'thesis'}
            ])

    def test_duplicate_sections_are_rejected(self):
        data = copy.deepcopy(EXAMPLE_DATA)
        data['sections'][1]['id'] = data['sections'][0]['id']
        with self.assertRaises(DataError):
            validate_document(data, EXAMPLE_DIR)

    def test_invalid_quiz_index_rejected(self):
        data = copy.deepcopy(EXAMPLE_DATA)
        data['quiz'][0]['answer_index'] = 999
        with self.assertRaises(DataError):
            validate_document(data, EXAMPLE_DIR)

    def test_repeat_render_is_deterministic(self):
        output1 = render_document(EXAMPLE_DATA, EXAMPLE_DIR)
        output2 = render_document(EXAMPLE_DATA, EXAMPLE_DIR)
        self.assertEqual(output1, output2)

    def test_standalone_validator_checks_internal_links(self):
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            target = Path(tmp) / 'demo.html'
            target.write_text(render_document(EXAMPLE_DATA, EXAMPLE_DIR), encoding='utf-8')
            self.assertEqual(validate_html(target), [])
            target.write_text(target.read_text(encoding='utf-8').replace('href="#overview"', 'href="#missing"', 1), encoding='utf-8')
            self.assertTrue(any('Broken internal anchor' in p for p in validate_html(target)))

    def test_machine_readable_schema_is_well_formed(self):
        schema = json.loads((ROOT / 'assets' / 'paper.schema.json').read_text(encoding='utf-8'))
        self.assertEqual(schema['$schema'], 'https://json-schema.org/draft/2020-12/schema')
        self.assertTrue({'meta', 'summary', 'sections'}.issubset(schema['required']))
        self.assertIn('paragraph', schema['$defs'])
        self.assertIn('figure', schema['$defs'])

    def test_skill_frontmatter(self):
        self.assertEqual(validate_skill(ROOT), [])


if __name__ == '__main__':
    unittest.main()
