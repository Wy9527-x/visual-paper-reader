# Visual Paper Reader 2.2 — design lock

The approved 2.2 artifact is the aesthetic reference, not a license to redistribute the underlying paper. Preserve intent and type hierarchy while making the reusable template responsive.

## Typography

| Element | Preferred values |
|---|---|
| English paper reading | `Lora`, fallback Georgia, **15px**, line-height 1.85 |
| Chinese interpretation | system `PingFang SC` / `Hiragino Sans GB` / `Microsoft YaHei`, **15px**, line-height ~1.76 |
| Narrow mobile Chinese | **14.5px** when width is very small |
| Chinese paragraph annotation | ~**12.5px** and line-height ~1.62 |
| Chinese section description | ~**14px** |
| Headings | 28–42px responsive, medium-bold, slightly tightened tracking |

System fonts are used for UI: `-apple-system`, `BlinkMacSystemFont`, `Helvetica Neue`, and Chinese fallbacks. Do not bundle Apple font files. Lora is preferred only where available, with Georgia fallback; this package is self-contained but does not bundle fonts.

## Layout rules

- White and cool-light-gray, no large colorful summary boxes.
- 1080–1240px reading canvas, responsive gutters; reasonable width for bilingual text.
- Sticky understated navigation and quiet blue accent (`#0071e3`) for actions/links.
- English above Chinese in the left reading column; critical notes to the right on desktop, below on phone.
- Chinese translation uses `#f5f5f7` and a narrow neutral left rule.
- Keep row/section spacing compact but readable; no gratuitous full-screen hero voids.
- A **figure follows its relevant bilingual explanation in the same section**. Prefer full-width images for dense technical diagrams.
- Show source, page, and illustration/original labels; never mix evidence images and AI illustrations.
- Avoid stock photos, fake scientific screenshots, unverified icons, heavy shadows, or giant card grids.
- Use 1px dividers instead of thick borders; reserve five colors for semantic marks, not decoration.

## Semantic highlights

- yellow: thesis
- red: terminology
- blue: empirical evidence
- green: concession / counterargument
- purple: methods

## Accessibility and ergonomics

Use semantic headings, readable contrast, alt text for figures, explicit provenance, responsive SVG viewBox, keyboard-focusable links/buttons, and reduced-motion preference.

## Regression

Compare a desktop screenshot around 1365x900 and mobile around 390x844; look for: cramped Chinese lines, excessively long English paragraphs, blank vertical gaps, chopped charts, inaccessible buttons, and text overflow. Maintain design consistency while allowing structural improvements.
