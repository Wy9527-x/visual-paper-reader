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
