# FlyCo — real-paper analysis example (Visual Paper Reader v0.2.0)

Paper: [FlyCo: Foundation Model-Empowered Drones for Autonomous 3D Structure Scanning in Open-World Environments](https://arxiv.org/abs/2601.07558), arXiv:2601.07558 v1 (12 January 2026).
Source project: https://github.com/FC-Family/FlyCo

**Third-party copyrights**: The FlyCo source repository is under PolyForm Noncommercial License 1.0.0; this example does not copy its program code or redistribute the original paper/PDF or original images. Any author-original figures are linked remotely, with separate provenance and rights notes. The original files remain owned by their respective rightsholders. For public reuse of source figures, verify applicable terms independently.

This JSON contains original bilingual analytical paraphrases, 14 sections, 43 annotation units, all 31 numbered formula groups (with Eq.28 subdivided), a detailed overview with source-linked original Fig.1, and a substantial closing synthesis. Numerical chart sources are the paper's tables, not newly measured experiments. The goal is teaching/analysis, not claiming an independent reproduction of authors' results.

## Build

From repository root:

```bash
python3 scripts/build_reader.py --input examples/flyco/paper.json --output dist/flyco.html
python3 scripts/validate_reader.py dist/flyco.html --min-original-figures 4 --require-detailed-overview --require-final-summary --min-equations 34
```

The generated standalone HTML (including MathJax) works offline **except remote author-original figure URLs**, which require internet. Visual diagrams and numerical charts are rendered entirely within the HTML.

## Reading notes

- English paragraphs are **analytical paraphrases**, not verbatim paper text.
- The paper's Eq. (18) has an apparent optimization-variable/iteration-index mismatch; this reader transcribes the published notation and points out the issue instead of silently rewriting it.
- The simulator comparisons and real site demonstrations provide different evidence layers.
- Field deployment's heavy surface predictor ran **on a ground laptop RTX4060 via 4G**, unlike onboard perception/planning on Jetson Orin NX.
