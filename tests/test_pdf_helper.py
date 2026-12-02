from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.extract_figures import crop_pdf  # noqa: E402

try:
    import fitz  # type: ignore
except ImportError:
    fitz = None


@unittest.skipIf(fitz is None, 'PyMuPDF not installed: optional feature')
class PdfCropTests(unittest.TestCase):
    def test_manual_region_extraction(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            pdf_path = folder / 'test.pdf'
            doc = fitz.open()
            page = doc.new_page(width=300, height=200)
            page.draw_rect(fitz.Rect(40, 40, 220, 130), color=(0.2, 0.3, 0.4))
            page.insert_text((55, 85), 'Original sample only')
            doc.save(pdf_path)
            doc.close()
            manifest = folder / 'manifest.json'
            manifest.write_text(json.dumps({'figures':[{
                'id':'sample','page':1,'rect_normalized':[0.1,0.15,0.85,0.75], 'output':'crop.png'
            }]}), encoding='utf-8')
            outputs = crop_pdf(pdf_path,manifest,folder/'crop')
            self.assertEqual(len(outputs),1)
            self.assertTrue(outputs[0].is_file())
            self.assertGreater(outputs[0].stat().st_size,100)


if __name__ == '__main__':
    unittest.main()
