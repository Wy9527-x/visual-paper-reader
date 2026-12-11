# Quality gate — scientific accuracy and HTML usability

## Evidence

- [ ] Source version and metadata checked for each paper.
- [ ] All figures inspected and mapped to their correct argument paragraphs.
- [ ] **Original figure count audited independently of SVG/diagram count.** Source-backed paper readers must display original figures for accessible relevant method/results content; SVG-only does not pass.
- [ ] Each original figure has correct **source version** (arXiv / published), verified image URL or crop, number/page, caption, source, and rights note.
- [ ] Any omitted original figure has a documented reason; lack of source access must not be silently described as complete visual coverage.
- [ ] Original figure vs. redrawn schematic vs. illustrative image labeled.
- [ ] All empirical numbers preserve dataset, denominator, units and comparison baseline.
- [ ] Unknown/inaccessible source material explicitly noted; nothing invented.
- [ ] English paraphrases not misidentified as verbatim excerpts.
- [ ] Copyright of publicly distributed sample and assets checked.

## Visual clarity

- [ ] Paragraph → relevant figure → interpretive caption; no detached image dump.
- [ ] Large scientific diagrams are legible and zoomable.
- [ ] Chinese ~15px, English 15px Lora/Georgia, annotation ~12.5px.
- [ ] Dense sections do not become endless cards or oversized empty space.
- [ ] Five semantic colors used only for meaningful highlights.
- [ ] Figures and charts carry source/provenance and cannot be mistaken for measurements if illustrative.

## Functional testing

- [ ] `python3 scripts/validate_skill.py .` succeeds.
- [ ] `python3 -m unittest discover -s tests -v` succeeds.
- [ ] `python3 scripts/build_reader.py --input examples/illustrative-uav-paper/paper.json --output dist/demo.html` succeeds.
- [ ] `python3 scripts/validate_reader.py dist/demo.html` succeeds.
- [ ] Open at desktop ~1365x900 and mobile ~390x844; check overflow/legibility.
- [ ] Sticky navigation, section anchors, image dialog, language mode and quiz work by keyboard and mouse.
- [ ] Local diagrams/scripts operate offline; externally hosted original `remote_image` requires internet and has a visible source link. No copyright-protected PDF re-uploaded to public examples.
- [ ] Run `python3 scripts/validate_reader.py paper.html --min-original-figures 1` for sourced papers where original figures are accessible; set higher count based on the source-figure map.

## v0.2.0 quality gates (required for substantive published-paper readers)

- [ ] Detailed front overview explains research problem, central approach, full pipeline, contributions, evidence and caveats **before the first line-by-line commentary**.
- [ ] Author's overall original figure accompanies the overview where an accessible legally linked copy is verified; original vs educational redraw labeled clearly.
- [ ] ALL numbered equations found in the paper are present as verified LaTeX, include authors' equation labels and concise Chinese explanations.
- [ ] Equations visibly render as MathJax SVG **offline**; the raw LaTeX remains selectable and copyable. Browser reports no `mjx-merror` nodes and no failed extension loads.
- [ ] At the very end a sustained conclusion summarizes motivation, technical sequence, experiments, failure cases, deployment constraints, and research directions; it is not just one takeaway sentence.
- [ ] Validate with `python3 scripts/validate_reader.py paper.html --min-original-figures 1 --require-detailed-overview --require-final-summary --min-equations N` (set `N` to true count from the source; note equation subdivisions).
- [ ] Check original figure URLs in a networked browser. Structurally verified online links are not proof the images were fetched successfully; report this distinction clearly.
