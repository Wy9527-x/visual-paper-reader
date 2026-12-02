# Implementation architecture

The agent (not this Python code) extracts meaning, identifies where a figure belongs and verifies evidence. The builder reads a normalized JSON document and uses a deterministic rendering pipeline:

1. Validate structure and source fields.
2. Escape all user-supplied text and allow only safe hyperlinks.
3. Render per-section bilingual paragraphs with commentary alongside.
4. Render each paragraph's `figures` immediately below that paragraph pair.
5. Produce original SVG charts/diagrams from explicitly supplied data/steps.
6. Embed only allowed local image types (`png`, `jpeg`, `webp`, `gif`, `svg`) as data URIs.
7. Inline the project's CSS and JS into a single HTML file.
8. Run a structure/link check; perform browser preview separately.

The built output has no runtime API or model requirement. The paper-analysis step depends on the user's chosen agent.

The HTML template never evaluates HTML snippets or JS from the input data. All display text is escaped, source URLs require HTTP(S), and image paths must stay under the input JSON's directory.
