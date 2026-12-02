# Figures, PDF extraction, rights, and local assets

## Figure order of preference

1. Original author figure if there is a clear legal basis for the intended reuse, including the public GitHub repository or derived output.
2. An independently redrawn, correctly labeled teaching diagram based on factual module relationships (source and interpretation noted).
3. A concept illustration labeled **illustrative**, never presented as measured evidence.

A linked public PDF does not itself grant unrestricted rehosting of the PDF or figures. Verify the paper's license and any third-party figure credits; some Open Access licenses require attribution, link to license and indication of changes. If rights are unclear, link to the source page and make an original structural explanation rather than republish a protected image.

## Put graphics where they help

In `paper.json`, attach a paragraph's visuals under its `figures` field. The builder renders its bilingual text and commentary, then immediately renders those visuals. Every visual has `title`, `caption`, `source`, `alt` (for a bitmap/image), and `rights_note`. Do not put all figures in a standalone gallery.

## Optional, manually specified PDF crops

Install PyMuPDF separately only if needed: `pip install -r requirements-optional.txt`.

Create a JSON manifest such as:

```json
{
  "figures": [
    {
      "id": "architecture",
      "page": 4,
      "rect_normalized": [0.08, 0.19, 0.92, 0.63],
      "output": "architecture.png"
    }
  ]
}
```

Run:

```bash
python3 scripts/extract_figures.py --pdf local-paper.pdf --manifest figures.json --out-dir private/extracted
```

- `page` uses **1-based** numbering.
- Coordinates are `[x0,y0,x1,y1]` normalized to `[0,1]`, where origin is top-left, and `x1>x0`, `y1>y0`.
- The crop helper does not locate figures or establish reuse permission: inspect the PDF page and supply boxes manually.
- Keep extracted images in your local/private project until you have confirmed reuse rights.
- The `image` type embeds local files as data URIs, including SVG images, and rejects paths escaping the input folder or remote URLs. Use the explicit `remote_image` type for a verified HTTPS author-original figure link; the browser requires internet access to display it. Source and rights checks remain the agent's responsibility.
