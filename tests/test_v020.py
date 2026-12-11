"""v0.2.0 acceptance tests for detailed overview, full conclusion and offline LaTeX."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from build_reader import render_document, validate_document, DataError
from validate_reader import validate_html


class V020Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / 'examples' / 'flyco' / 'paper.json'
        cls.data = json.loads(cls.path.read_text(encoding='utf-8'))

    def test_source_has_complete_numbered_equations(self):
        identifiers = {eq['label'] for s in self.data['sections'] for b in s['blocks'] for eq in b.get('equations', [])}
        self.assertEqual({str(x) for x in range(1,32)} - {'28'}, identifiers - {'28a','28b','28c','28d'})
        self.assertTrue(all(t in identifiers for t in ('28a','28b','28c','28d')))

    def test_detailed_opening_and_conclusion_render(self):
        html = render_document(self.data, self.path.parent)
        self.assertIn('class="overview-long"',html)
        self.assertIn('id="conclusion"',html)
        self.assertIn('class="equation-card"',html)
        self.assertIn('window.MathJax',html)
        self.assertIn('svg',html)
        self.assertIn('data-remote-figure="true"',html)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'paper.html';p.write_text(html,encoding='utf-8')
            self.assertEqual([],validate_html(p,min_original_figures=4,require_detailed_overview=True,require_final_summary=True,min_equations=34))

    def test_rejects_active_latex_command(self):
        from copy import deepcopy
        d=deepcopy(self.data)
        target=next(b for s in d['sections'] for b in s['blocks'] if b.get('equations'))
        target['equations'][0]['latex']=r'\href{javascript:evil}{bad}'
        with self.assertRaises(DataError):
            validate_document(d,self.path.parent)

    def test_figure_copyright_requires_provenance(self):
        from copy import deepcopy
        d=deepcopy(self.data)
        d['summary']['overview_figures'][0]['rights_note']=''
        with self.assertRaises(DataError):
            validate_document(d,self.path.parent)

    def test_long_conclusion_has_enough_detail(self):
        self.assertGreaterEqual(len(self.data['conclusion']['paragraphs']),5)
        self.assertGreater(sum(len(x) for x in self.data['conclusion']['paragraphs']),1000)
        self.assertGreater(sum(len(x) for x in self.data['summary']['overview_details'].values() if isinstance(x,str)),650)


if __name__=='__main__':unittest.main()
