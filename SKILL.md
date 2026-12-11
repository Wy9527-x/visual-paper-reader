---
name: visual-paper-reader
description: Analyze academic papers, PDFs, or research manuscripts and turn them into visually explained bilingual (English/Chinese) interactive HTML readers. Use for paper close reading, argument mapping, technical architecture diagrams, section-inline figure explanations, experiment charts, method comparisons, and annotated paper-to-paper evolution analysis.
license: MIT
compatibility: Requires an AI agent with file-reading tools; Python 3.10+ for the local HTML builder. PyMuPDF is optional for PDF figure crops.
metadata:
  version: "0.2.0"
---

# Visual Paper Reader

Transform a paper into a **faithful, visual, bilingual, source-grounded learning experience**. The agent performs academic analysis; the deterministic renderer builds a single HTML file. Do not claim that the renderer automatically understands a raw PDF: it consumes the paper-analysis JSON that **you prepare after reading the sources**.

## When to use

Use for research-paper explanation, visual close reading, figure-by-figure explanation, bilingual reading, experimental evidence audits, and technical comparisons between papers. For a single brief factual question, answer normally instead of generating a site. Honor a user's language and requested level of detail.

## The workflow

1. **Establish sources and permissions.** Locate the requested PDF(s), record title/URL/version/pages. Verify that you can access both papers before comparison. Do not assert a PDF, figure, benchmark, or result was inspected when it was not. Follow [academic analysis](references/academic-analysis.md) and [copyright / figures](references/figures-and-copyright.md).
2. **Build a substantial front-of-reader introduction.** BEFORE the normal paragraph-by-paragraph reading, write `summary.overview_details` with (i) a detailed research problem, (ii) core idea, (iii) end-to-end method flow, (iv) reading route, (v) contributions, (vi) quantitative evidence, and (vii) caveats. Place verified paper Fig. 1 or a clearly labeled source-grounded overview redraw in `summary.overview_figures` directly under this overview. The opening must enable a first-time reader to grasp the whole paper and its structural logic without reading the entire HTML.
3. **Read the whole argument.** Recover abstract → motivation → gap → thesis → method → evidence → limitations. Inspect actual pages containing figures, tables, and equations; do not infer a figure from its caption alone. Separate the author's claims from your evaluation. Use [annotation guidance](references/annotation-guide.md).
4. **Plan a source-first visual outline.** For each method/results section, enumerate the paper's *actual figure IDs*, inspect figure content, and map it to the paragraph it explains. **Author-original evidence is mandatory when accessible**: do not substitute an original illustration merely because you created a beautiful SVG. Follow the original figure with a concise Chinese reading guide and, when useful, a clearly labeled teaching redraw. If original figures cannot be acquired/linked, state the limitation in the HTML and delivery note rather than claiming complete figure coverage.
5. **Trace each empirical claim.** Preserve benchmark name, metric, unit, sample size, baseline, direction of improvement, and paper page/table. Do not invent table cells or read approximate chart positions as precise numbers. Mark unknowns as unknown; do not equate correlation/ablation with independent causal proof.
6. **For bilingual reading**, use a short source-identified English excerpt only when allowed, otherwise produce **clearly labeled English analytical paraphrases** with fluent Chinese academic interpretations. Never present a paraphrase as verbatim text. Reserve deep commentary for essential paragraphs; concise commentary for transitional paragraphs. See [annotation guidance](references/annotation-guide.md).
7. **For comparisons**, build a module-level correspondence table distinguishing retained / added / modified / removed / unknown. "Not discussed in new paper" is **not** proof of removal. Avoid cross-paper speedup and data-volume claims without matched measurement protocols.
8. **Write structured JSON**, following [data schema](references/schema.md), with the real paper's sections and `blocks`. Attach figures in each paragraph's `figures` array so the renderer puts them immediately after that bilingual explanation. Include figure captions, source, rights notes, and evaluation caveats.
9. **Formula-first typography.** Transcribe ALL numbered equations and materially relevant unnumbered mathematical statements from the paper as verified LaTeX in `blocks[].equations`, preserving original numbering and source section. Explain purpose, variables and limitations beneath each equation. Never replace mathematical syntax with ordinary Unicode strings or invent exact expressions from memory. For reported inconsistencies, quote the paper's formula faithfully, and flag the issue separately. The builder renders equations offline using bundled Apache-2.0 MathJax SVG; LaTeX source remains expandable for copying.
10. **Write an evidence-aware final synthesis.** Populate `conclusion.paragraphs` with at least three substantive Chinese paragraphs (research motivation, technical method and causal chain, empirical outcomes, failure conditions and deployment limits); add `strongest_evidence`, `weakest_evidence`, and `research_insights`. Place it AFTER all reading/evaluation modules and before the footer. Do not end with a generic two-sentence takeaway.
11. **Build HTML** from the repository root:

   ```bash
   python3 scripts/build_reader.py --input path/to/paper.json --output dist/paper-reader.html
   python3 scripts/validate_reader.py dist/paper-reader.html
   ```

   The builder inlines CSS/JS and local image assets. No commercial API is required to **render** JSON. The agent's initial paper analysis requires suitable model/file tools.
12. **Inspect the result visually and audit original figures separately.** On desktop and mobile check overflows, captions, image zoom, bilingual alignment and links. Then count **actual author-original figure elements, not total SVGs**: `python3 scripts/validate_reader.py output.html --min-original-figures 1` for a source-backed paper (increase count to match accessible relevant originals). Compare every original against the verified figure URL/version. A generated teaching diagram never satisfies this gate. If remote images are used, state that they require internet and test source URLs individually. Follow [quality checklist](references/quality-checklist.md).
13. **Deliver** the standalone HTML with a clear note on what was inspected, what is paraphrase, and any missing source material. Do not silently omit inaccessible figures.

## Nonnegotiable constraints

- Preserve the approved **Visual Paper Reader 2.2** visual language: compact Apple-inspired editorial rhythm, clear hierarchy, restrained white/grey palette, **Lora 15px English** where available, coordinated **15px Chinese translation**, 12.5px notes, and 14px chapter descriptions. See [design lock](references/visual-design-2.2.md).
- **Opening detailed overview, closing detailed synthesis, and LaTeX for all source formulas are required.**
- **Visuals follow their relevant explanation inside the chapter.** Original figure, reconstructed schematic, and illustrative asset must be explicitly labeled. Don't use unrelated stock imagery as evidence.
- Do not embed copyrighted full PDFs or full-paper English text in a public example without the appropriate license/permission. Reference paper links and original diagrams instead.
- Do not silently change numerical values, units, figure numbering, coordinate frames, or the paper's uncertainty.
- Keep the rendered HTML safe: no untrusted active HTML from the paper; use the provided escaped-text renderer.
- The rendering scripts **do not generate analysis** and **do not automatically identify figures**. PDF cropping is a manually specified optional helper.

## Optional helpers

- `scripts/build_reader.py` supports `remote_image` figures with a verified HTTPS original figure URL, source URL, caption, and rights note. It produces a single HTML but its original images require internet; default local images still embed as data URIs.
- `scripts/extract_figures.py` crops manually identified PDF figure regions (requires `PyMuPDF`; see [figure guide](references/figures-and-copyright.md)).
- `scripts/validate_skill.py` checks structural frontmatter requirements and repository layout.
- `scripts/validate_reader.py` checks required layout markers, internal link anchors, and avoidance of external asset dependencies.
- Run `python3 -m unittest discover -s tests -v` before shipping changes.

## Quick demonstration

```bash
python3 scripts/build_reader.py \
  --input examples/illustrative-uav-paper/paper.json \
  --output dist/demo.html
python3 scripts/validate_reader.py dist/demo.html
```

The demonstration is **original illustrative teaching content, not a real published paper**. Consult [platform notes](references/platform-compatibility.md) before claiming that a given host installs arbitrary local skills automatically.
