# Third-party notices

- **Agent Skills** is an open instruction packaging standard. Specification: https://agentskills.io/specification
- **Python**: the core HTML renderer uses only the standard library.
- **PyMuPDF**: optional figure cropping helper. Its license and redistribution terms are governed by the PyMuPDF project; this repository does not bundle it. Review its current licensing before redistribution or commercial integration.
- **Lora**: the CSS names Lora with a Georgia fallback. No font binaries are redistributed. If the viewer has Lora installed, it is used; otherwise the system selects Georgia. Users may optionally add a properly licensed web-font source.
- **Apple**: "Apple-inspired" denotes a restrained editorial visual aesthetic. This repository is not affiliated with, sponsored, or endorsed by Apple and does not bundle Apple's proprietary fonts or trademarks.

Third-party academic papers, figures, PDFs, and images are NOT covered by this repository's MIT license. Obtain independent permission or use source-linked material under applicable terms.


## MathJax SVG renderer

This repository bundles `assets/vendor/mathjax-tex-svg-full.js` from MathJax 3 (`mathjax-full`). MathJax is distributed under the Apache License 2.0; the upstream license is included in `assets/vendor/MATHJAX_LICENSE.txt`. The renderer embeds the MathJax script into generated standalone HTML to typeset LaTeX offline.
