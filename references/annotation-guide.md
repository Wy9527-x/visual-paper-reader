# Bilingual annotation guide

## What is shown

- **EN** = explicitly labeled `analytical paraphrase` or a **short rights-cleared excerpt**. Do not claim a paraphrase is the English original.
- **中文** = fluent academic Chinese interpretation, not a stiff word-by-word translation.
- **批注** = concise function, position in the argument, and caveat; give extra depth only to key claims or mechanisms.

## Writing pattern

1. `english`: 1–4 sentences in original wording by the analyst. Preserve scientific claims without copying protected passages.
2. `chinese`: clear explanation with accurate technical vocabulary; usually 1–3 sentences.
3. `annotation`: optional `function`, `logic`, `caveat` fields; avoid repeating the same three stock sentences.
4. `highlights`: a handful of exact substrings from the English paraphrase with one of `thesis`, `term`, `evidence`, `concession`, `method`.
5. `figures`: image, diagram, or chart **inside the related paragraph block**, each followed by a source-aware explanatory caption.

## Source discipline

Place page or numbered-figure locator in `source_ref`, e.g. `§III-B, Fig. 4, p. 7`. Put additional provenance in figure `source` and `source_url` when available. Metrics must not be orphaned from provenance.

## Layout discipline

Do not illustrate every paragraph. Prioritize concepts where a diagram materially reduces cognitive load. Background transition paragraphs can stand alone. For an algorithm, a progression diagram often teaches better than a decorative photo.
