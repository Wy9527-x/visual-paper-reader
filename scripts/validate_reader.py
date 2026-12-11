#!/usr/bin/env python3
"""Conservative offline structural validator for standalone reader HTML."""
from __future__ import annotations

import argparse
import sys
from html.parser import HTMLParser
from pathlib import Path


class ReaderInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: list[str] = []
        self.anchor_links: list[str] = []
        self.errors: list[str] = []
        self.figures = 0
        self.inline_images = 0
        self.remote_images = 0
        self.original_figures = 0
        self.sections = 0
        self.inline_css = 0
        self.inline_scripts = 0
        self.equations = 0
        self.overview_depth = 0
        self._stack: list[tuple[str, list[str], str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = dict(attrs)
        classes = (attrs_dict.get('class') or '').split()
        key = attrs_dict.get('id')
        if key:
            self.ids.append(key)
        if tag == 'section':
            self.sections += 1
        if attrs_dict.get('data-latex-equation') == 'true':
            self.equations += 1
        if tag == 'style':
            self.inline_css += 1
        if tag == 'script':
            if attrs_dict.get('src'):
                self.errors.append('External script is not allowed in standalone HTML')
            else:
                self.inline_scripts += 1
        if tag == 'link' and attrs_dict.get('rel') == 'stylesheet':
            self.errors.append('External stylesheet is not allowed')
        if tag == 'a':
            url = attrs_dict.get('href', '') or ''
            if url.startswith('#'):
                self.anchor_links.append(url[1:])
        if tag == 'img':
            src = attrs_dict.get('src', '') or ''
            if src.startswith('data:image/'):
                self.inline_images += 1
            elif src.startswith('https://') and attrs_dict.get('data-remote-figure') == 'true':
                self.remote_images += 1
            else:
                self.errors.append('Image is neither an inlined data URI nor an explicitly labeled HTTPS original')
        if tag == 'iframe':
            # An original paper's HTTPS PDF page is explicitly a network-dependent
            # source preview, not an inlined image or executable application.
            src = attrs_dict.get('src', '') or ''
            if attrs_dict.get('data-source-paper-page') != 'true' or not src.startswith('https://'):
                self.errors.append('Only labeled HTTPS original-paper previews are allowed in iframe')
        if 'figure' in classes and tag == 'figure':
            self.figures += 1
            if attrs_dict.get('data-source-kind') == 'original':
                self.original_figures += 1
            if not (any('reading-unit' in node_classes for _, node_classes, _ in self._stack) or any(node_tag == 'section' and node_id == 'overview' for node_tag, _, node_id in self._stack)):
                self.errors.append('Figure is not nested beneath its explanatory paragraph or the initial paper overview')
        if tag not in ('meta', 'link', 'input', 'img', 'br', 'hr', 'source', 'area', 'base', 'embed', 'wbr'):
            self._stack.append((tag, classes, key))

    def handle_endtag(self, tag: str) -> None:
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                del self._stack[i:]
                return


def validate_html(path: Path, min_original_figures: int = 0, require_detailed_overview: bool = False, require_final_summary: bool = False, min_equations: int = 0) -> list[str]:
    contents = path.read_text(encoding='utf-8')
    inspector = ReaderInspector()
    inspector.feed(contents)
    errors = inspector.errors
    seen = set()
    for name in inspector.ids:
        if name in seen:
            errors.append(f'Duplicate ID: {name}')
        seen.add(name)
    for link in inspector.anchor_links:
        if link and link not in seen:
            errors.append(f'Broken internal anchor: #{link}')
    if inspector.sections < 2:
        errors.append('Missing required overview and reading sections')
    if inspector.inline_css != 1:
        errors.append('Expected exactly one embedded CSS block')
    if inspector.inline_scripts != 1:
        errors.append('Expected exactly one embedded JavaScript block')
    if '<html' not in contents.lower():
        errors.append('No HTML document detected')
    if 'Visual Paper Reader' not in contents:
        errors.append('No Visual Paper Reader identity found')
    if not inspector.figures:
        errors.append('No section-inline diagrams/figures were found: visual learning is missing')
    if inspector.original_figures < min_original_figures:
        errors.append(f'Expected at least {min_original_figures} author-original figure(s), found {inspector.original_figures}')
    if require_detailed_overview and ('class="overview-long"' not in contents or 'class="overview-story-grid"' not in contents):
        errors.append('Missing required detailed front overview')
    if require_final_summary and ('id="conclusion"' not in contents or contents.count('class="conclusion-essay"') != 1):
        errors.append('Missing required detailed final synthesis')
    if inspector.equations < min_equations:
        errors.append(f'Expected at least {min_equations} LaTeX formulas, found {inspector.equations}')
    if '<p class="chinese">' not in contents:
        errors.append('No Chinese interpretation paragraphs were found')
    if '<p class="english">' not in contents:
        errors.append('No English paraphrase/excerpt paragraphs were found')
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description='Validate a generated Visual Paper Reader HTML file')
    parser.add_argument('file', type=Path)
    parser.add_argument('--min-original-figures', type=int, default=0, help='Fail if the HTML contains fewer author-original figures than this')
    parser.add_argument('--require-detailed-overview', action='store_true')
    parser.add_argument('--require-final-summary', action='store_true')
    parser.add_argument('--min-equations', type=int, default=0)
    args = parser.parse_args()
    try:
        errors = validate_html(args.file, min_original_figures=max(0,args.min_original_figures), require_detailed_overview=args.require_detailed_overview, require_final_summary=args.require_final_summary, min_equations=max(0,args.min_equations))
    except OSError as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1
    if errors:
        for err in errors:
            print(f'FAIL: {err}', file=sys.stderr)
        return 1
    print(f'PASS: HTML structure and figure provenance: {args.file}')
    print('NOTE: explicitly sourced remote_original figures (if present) require internet connectivity')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
