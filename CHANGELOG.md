# Changelog

## v0.2.0 — Detailed overview, final synthesis and offline LaTeX
- Structured extended opening overview and architecture figures.
- Extended final synthesis with balanced evidence and limitations.
- Per-block verified LaTeX equations rendered locally with embedded MathJax SVG.
- `paper_page` online PDF page previews plus original-figure checks.
- FlyCo example showcasing all features.


All notable changes are documented here. Version numbers follow Semantic Versioning where practical.

## [0.1.1] - 2026-12-02

- Add an explicit author-original-figure acceptance gate: a teaching SVG is not an original figure.
- Add source-attributed `remote_image` type for verified official HTTPS figure links (online-only assets; no copyrighted figures repackaged).
- Add `--min-original-figures` validation flag and figure-link/source-version QA requirements.
- Keep the 2.2-approved typography and chapter-inline visual order unchanged.

## [Unreleased]

- Future platform-specific packaging and additional extraction helpers.

## [0.1.0] - 2026-12-02

- First public-preview scaffold using the open Agent Skills format.
- Structured JSON-to-single-HTML renderer with source-aware bilingual notes.
- Section-inline figures, original/simplified figure labels, SVG diagrams and bar charts.
- Lightweight interactive reader with navigation, reading mode, image zoom and self-check.
- Optional manually specified PDF-region cropping; validation scripts and tests.
- Original, fictional demonstration content; no third-party PDF redistributed.

> The established Visual Paper Reader 2.2 is a **design baseline**. This package is a reusable v0.1.0 implementation, not a claim of pixel-perfect equivalence with every element of the paper-specific 2.2 artifact.
