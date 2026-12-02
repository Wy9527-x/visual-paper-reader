#!/usr/bin/env python3
"""Crop user-identified figure rectangles from a local PDF (optional PyMuPDF).

This script does not identify figures or grant rights to redistribute them.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def crop_pdf(pdf: Path, manifest_path: Path, out_dir: Path, dpi: int = 180) -> list[Path]:
    try:
        import fitz
    except ImportError as exc:
        raise RuntimeError('Install optional dependency: pip install -r requirements-optional.txt') from exc
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    regions = manifest.get('figures') if isinstance(manifest, dict) else None
    if not isinstance(regions, list) or not regions:
        raise ValueError('Manifest must contain nonempty figures[]')
    if dpi < 72 or dpi > 350:
        raise ValueError('DPI must be between 72 and 350')
    out_dir.mkdir(parents=True, exist_ok=True)
    created: list[Path] = []
    with fitz.open(pdf) as doc:
        for n, region in enumerate(regions):
            page_no = region.get('page')
            coords = region.get('rect_normalized')
            filename = region.get('output', f'figure-{n+1}.png')
            if type(page_no) is not int or not 1 <= page_no <= len(doc):
                raise ValueError(f'Figure {n+1}: page must be 1..{len(doc)}')
            if not isinstance(coords, list) or len(coords) != 4 or any(type(c) not in (int, float) for c in coords):
                raise ValueError(f'Figure {n+1}: rect_normalized must be four numbers')
            x0, y0, x1, y1 = coords
            if not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
                raise ValueError(f'Figure {n+1}: invalid normalized rectangle')
            if not isinstance(filename, str) or not re.fullmatch(r'[a-zA-Z0-9_-]+\.png', filename):
                raise ValueError(f'Figure {n+1}: output must be a simple PNG filename')
            page = doc[page_no-1]
            rect = page.rect
            clip = fitz.Rect(rect.x0+rect.width*x0,rect.y0+rect.height*y0,rect.x0+rect.width*x1,rect.y0+rect.height*y1)
            image = page.get_pixmap(matrix=fitz.Matrix(dpi/72,dpi/72),clip=clip,alpha=False)
            out_file = out_dir / filename
            image.save(out_file)
            created.append(out_file)
    return created


def main() -> int:
    parser = argparse.ArgumentParser(description='Crop manually specified figure rectangles from a PDF')
    parser.add_argument('--pdf', required=True, type=Path)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--out-dir', required=True, type=Path)
    parser.add_argument('--dpi', type=int, default=180)
    args = parser.parse_args()
    try:
        files = crop_pdf(args.pdf,args.manifest,args.out_dir,args.dpi)
        for f in files:
            print('CROPPED:', f)
        print('Review image quality and reuse rights before publishing.')
        return 0
    except (RuntimeError, ValueError, OSError, json.JSONDecodeError) as exc:
        print('ERROR:', exc, file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
