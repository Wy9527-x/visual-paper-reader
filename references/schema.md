# Structured input format (`paper.json`)

The file is UTF-8 JSON. The renderer makes a **single HTML file** from this structure. Do not include HTML markup inside text fields. The analysis agent must produce paper-specific content after inspecting the sources.

The corresponding machine-readable editor schema is [`assets/paper.schema.json`](../assets/paper.schema.json). The Python renderer still performs additional consistency and filesystem checks that JSON Schema cannot express.

## Minimal example

```json
{
  "meta": {
    "title": "How Agents Read Spatial Instructions (Illustrative)",
    "subtitle": "A teaching demonstration — not a published paper",
    "authors": "Visual Paper Reader contributors",
    "source_url": "",
    "year": "2026",
    "document_type": "Original synthetic teaching sample"
  },
  "summary": {
    "thesis": "A useful thesis, grounded in the actual paper or clearly labeled original example.",
    "context": "Why this matters.",
    "limitations": "What the provided evidence does not establish.",
    "metrics": [{"value":"3","label":"Illustrated stages","note":"Design example; not an experiment"}]
  },
  "sections": [
    {
      "id": "method",
      "title": "Methods | 方法",
      "subtitle": "Explain the key mechanism.",
      "blocks": [
        {
          "type": "paragraph",
          "id": "method-p1",
          "english": "The agent separates semantic planning from local execution.",
          "english_type": "analytical_paraphrase",
          "chinese": "系统将语义决策和局部执行分层处理。",
          "source_ref": "Original illustrative demo",
          "highlights": [{"text":"separates semantic planning", "kind":"thesis"}],
          "annotation": {
            "function": "Propose the architecture",
            "logic": "Defines the main design choice",
            "caveat": "This is not an experimental guarantee"
          },
          "figures": [
            {
              "type": "diagram",
              "title": "Conceptual pipeline",
              "steps": [
                {"title":"Interpret", "detail":"Understand the instruction"},
                {"title":"Plan", "detail":"Select a waypoint"},
                {"title":"Execute", "detail":"Follow a safe local path"}
              ],
              "caption": "The structure is an independently written teaching diagram.",
              "source": "Original demonstration; not an empirical result",
              "rights_note": "Project-owned schematic"
            }
          ]
        }
      ]
    }
  ],
  "argument_map": [{"stage":"Problem", "text":"A source-grounded challenge"}],
  "glossary": [{"term":"Waypoint", "definition":"A target position"}],
  "comparison": {
    "title":"Conceptual comparison",
    "left_label":"Baseline",
    "right_label":"Extension",
    "rows":[{"aspect":"Decision", "left":"Single step", "right":"Multi-step", "change":"Conceptual illustration"}]
  },
  "quiz": [{"question":"What is a waypoint?", "options":["A position", "A font"], "answer_index":0, "explanation":"A waypoint is a target spatial position."}]
}
```

## Top-level fields

- `meta` **required**: `title` **required**, optional `subtitle`, `authors`, `source_url`, `year`, `document_type`.
- `summary` **required**: `thesis` **required**, optional `context`, `limitations`, `metrics` array (`value`, `label`, `note`). Keep metrics sourced if real-paper data.
- `sections` **required**, nonempty: `id` (letters, digits and hyphens), `title`, `subtitle` (optional), `blocks` (nonempty).
- `argument_map` optional: list of `stage`, `text` items.
- `glossary` optional: list of `term`, `definition`.
- `comparison` optional: `title`, `left_label`, `right_label`, `rows` (`aspect`, `left`, `right`, `change`).
- `quiz` optional: question with `options`, integer `answer_index` (0-based), explanation.

## Paragraph blocks

A block of `type: "paragraph"` supports:

- `id` **required** unique across document.
- `english`, `chinese` **required**.
- `english_type`: `analytical_paraphrase` (default) or `licensed_excerpt`. Don't put long copyrighted original passages into this field without rights clearance.
- `source_ref` **required**: page / figure / section locator or explicitly identified synthetic source.
- `highlights`: array with `text` (an exact substring in `english`) and `kind` among `thesis`, `term`, `evidence`, `concession`, `method`.
- `annotation`: optional `function`, `logic`, `caveat`.
- `figures`: optional list of figure objects. **Figures are displayed immediately after this paragraph, not elsewhere.**

## Figure types

Every figure requires `type`, `title`, `caption`, `source`, and `rights_note`.

1. `image`:
   - `path`: an existing local `png`, `jpg`, `jpeg`, `webp`, `gif`, or `svg` file **inside the JSON file's directory**.
   - `alt`: required descriptive alternative text.
   - `source_url`: optional HTTP(S) link to the source or publisher page.
   - It is converted to an inline data URI; no external image hosting needed.
2. `diagram`:
   - `steps`: list of `{ "title", "detail" }`, at least two items.
   - Draws an **illustrative sequential structure**, not arbitrary unseen logic. Label assumptions and source. For branching/feedback, prepare an accurately inspected custom SVG image and use `image`.
3. `bar_chart`:
   - `categories`: names for each category.
   - `series`: array of `{ "name", "values": [...] }`, with numeric data matching category count.
   - `unit`: e.g., `%`, `ms`, `m`, optional.
   - `max_value`: optional positive numeric ceiling. If absent, computed from supplied numbers.
   - Do not supply made-up results for real papers. Source and protocol belong in `source` and `caption`.

4. `remote_image`:
   - `url`: required HTTPS image URL; `alt` and a nonempty HTTP(S) `source_url` are also required.
   - Include the common `title`, `caption`, `source`, and `rights_note` fields. The agent must inspect the original figure and verify its source version before declaring it an author original.
   - The browser loads this image over the network. The Python builder does not download or inspect it; the HTML visibly states that internet access is required.
   - `--min-original-figures` counts the original-figure markers generated for this type. Local `image` figures do not currently contribute to that count and require a manual provenance audit.

## Figures must be source-aware

Use `source: "Table 2, p. 9 (authors' reported data)"` for real evidence. Use `rights_note: "Original diagram drawn by analyst; simplified from Fig. 3"` for an original schematic. An untraceable numeric figure is rejected when source is empty.

## Security and escaping

- All metadata and prose are escaped by the renderer. HTML and JavaScript in input fields are **not executed**.
- Image paths must be local, must remain inside the input folder and must exist. Arbitrary HTTPS image hotlinks are deliberately not supported in image objects.
- `source_url` and `meta.source_url` must be empty or HTTP(S).
- Do not insert raw SVG or JS inside the JSON file; use a local image file or the deterministic diagram/chart types.
