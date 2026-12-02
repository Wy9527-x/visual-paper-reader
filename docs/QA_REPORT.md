# Pre-release QA — Visual Paper Reader v0.1.0

Checked on 2026-12-02 for the source package in this release.

## Results

| Check | Result |
|---|---|
| Agent Skills frontmatter/name/folder validation | PASS |
| JSON sample renders into a standalone HTML | PASS |
| Generated HTML structural and anchor validation | PASS |
| Python offline unit tests | PASS — 13 tests |
| Optional PDF region crop (PyMuPDF available here) | PASS |
| JavaScript syntax (`node --check`) | PASS |
| Chromium desktop screenshot, 1440×900 | PASS — no horizontal overflow |
| Chromium mobile screenshot, 390×844 | PASS — no horizontal overflow |
| Chinese-only reading mode | PASS — English paragraphs hidden |
| Image zoom dialog | PASS — opens and closes, including Escape |
| Section-inline figure nested below its paragraph | PASS |
| Export contains no PDF or third-party figure payload | PASS |

## What has NOT been proven

- No claim of automatic, end-to-end parsing of a new academic PDF without an AI agent.
- No systematic independent evaluation across many real papers or AI hosts yet.
- No pixel-perfect regression test against the proprietary 2.2 reference HTML; only the design principles and typography contract are preserved.
- GitHub Pages and cross-host installation have not yet been live-tested in the user's account.

## Image/copyright handling

The demo and its visual asset are original fictional teaching content. The legacy VLN-AR 2.2 academic reading output is intentionally **not** bundled or redistributed in this public GitHub source package. Original-paper PDFs and figures require separate rights checks.

## Browser preview images

- [`assets/preview/desktop.png`](../assets/preview/desktop.png)
- [`assets/preview/inline-figure.png`](../assets/preview/inline-figure.png)
- [`assets/preview/mobile-reading.png`](../assets/preview/mobile-reading.png)

## Publication verification — 2026-12-02

The following checks were rerun for publication using Python 3.12.13. The browser checks above are retained from the original package report and were not rerun in this local verification pass.

| Check | Publication result |
|---|---|
| Original ZIP integrity | PASS — all 46 manifest entries matched before edits |
| Common credential patterns and personal absolute paths | No matches in text files; this is a pattern scan, not a security certification |
| `python -m unittest discover -s tests -v` | PASS — 13 tests, including optional PDF cropping with PyMuPDF 1.24.14 |
| `python -m pytest -q` | PASS — 13 passed; 5 PyMuPDF/SWIG deprecation warnings |
| `python scripts/validate_skill.py .` | PASS |
| Demo build and `validate_reader.py` | PASS — 43,239 bytes; identical to `docs/index.html` |
| Draft 2020-12 JSON Schema validation of the sample | PASS |
| `node --check assets/reader.js` | PASS |
| Relative Markdown file links | PASS |

Publication edits add installation, invocation, update and download instructions. The renderer, Skill workflow, assets, tests and MIT license remain as supplied. `MANIFEST.sha256` is refreshed for the published source files.

The existing GitHub Actions workflow tests the standard-library renderer on Python 3.10, 3.11 and 3.12. It does not install PyMuPDF, so its optional PDF crop test is expected to be skipped. Local publication verification includes that test.
