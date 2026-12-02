# Public release checklist

- [ ] Repo name is `visual-paper-reader` and SKILL.md `name` matches its parent directory.
- [ ] Root LICENSE and `license: MIT` consistent.
- [ ] No private papers, unlicensed figures, large generated exports, secret keys or proprietary font binaries.
- [ ] `python scripts/validate_skill.py .` passes.
- [ ] `python -m unittest discover -s tests -v` passes.
- [ ] `python scripts/build_reader.py --input examples/illustrative-uav-paper/paper.json --output dist/demo.html` passes.
- [ ] `python scripts/validate_reader.py dist/demo.html` passes.
- [ ] Browser opens demo at desktop and mobile sizes with correct figures and readable Chinese.
- [ ] README is accurate: builder does not independently read and analyze a paper PDF.
- [ ] CI passes on main.
- [ ] GitHub Pages optional demo serves `docs/index.html`.
- [ ] Release notes identify v0.1.0 as preview, not a universal one-click PDF-to-HTML product.
