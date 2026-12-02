# Quality gate — scientific accuracy and HTML usability

## Evidence

- [ ] Source version and metadata checked for each paper.
- [ ] All figures inspected and mapped to their correct argument paragraphs.
- [ ] Each original figure has correct number/page, caption, source, and rights note.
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
- [ ] No remote network required for diagram/figure assets or scripts; no private PDF baked into public output.
