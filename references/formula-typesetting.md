# LaTeX source fidelity and formula presentation (v0.2.0)

- Enumerate all numbered equations from the exact requested paper version; include equation labels 1…N with suffixes (28a–d).
- Inspect source before transcription; never invent a formula. Use `blocks[].equations` at the point of the relevant explanation, preserving sequence.
- Include the original LaTeX expression, source section / label, and a fluent Chinese explanation of its function, symbols, and assumptions.
- Render offline via vendored MathJax SVG bundle embedded in output. A checked raw-LaTeX disclosure appears beneath each equation for audit.
- Do not insert an equation via plain text, Unicode superscript, screenshot, or AI-generated bitmap. Inline math in prose should use `\( ... \)` if needed and remain valid LaTeX.
- Mathematical expression is data, not a URL or HTML. Reject HTML injection and potentially dangerous TeX macros.
- For equation transcriptions that appear inconsistent in the original paper, retain exact content and annotate rather than silently correcting.
- Run visual preview on desktop and mobile and check MathJax SVGs exist.
