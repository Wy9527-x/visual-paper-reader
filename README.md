<div align="center">

# Visual Paper Reader

**Read papers visually. Understand research deeply.**

A reusable, source-grounded **Agent Skill** that transforms academic papers into bilingual, visual, interactive **single-file HTML** readers.

[中文说明](README.zh-CN.md) · [Live demo](https://wy9527-x.github.io/visual-paper-reader/) · [Download v0.1.1](https://github.com/Wy9527-x/visual-paper-reader/releases/tag/v0.1.1) · [Open Agent Skills standard](https://agentskills.io/specification)

</div>

> **v0.1.1 · Public preview.** The author-approved **Visual Paper Reader 2.2** is the design benchmark: compact Apple-inspired editorial layout, English Lora, coordinated Chinese typography, and figures immediately after the text they explain. This repo contains a reusable renderer and an original illustrative demo. It does **not** contain the copyright-protected VLN-AR paper or its unlicensed figures.

## Why this exists

Traditional paper translation gives you more text. Visual Paper Reader aims to provide more **understanding**: what the author claims, why each method exists, how modules connect, which evidence supports a claim, and where the evidence stops.

## Visual preview

The preview below demonstrates **text followed immediately by its explanatory figure**. All content shown is an original fictional teaching example.

![Bilingual close reading with an inline explanatory figure](assets/preview/inline-figure.png)

The [desktop screenshot](assets/preview/desktop.png) and [mobile screenshot](assets/preview/mobile-reading.png) show the same responsive reading system. Try the [interactive demo on GitHub Pages](https://wy9527-x.github.io/visual-paper-reader/), built from the repository's [`docs/index.html`](docs/index.html).

## Highlights

- **Argument-first analysis:** problem → thesis → method → evidence → limitations.
- **Inline figures:** original figures (when reuse is permitted) and clearly labeled teaching diagrams sit **directly under the corresponding explanation**.
- **Bilingual close reading:** English **paraphrase or permitted short excerpt** + Chinese academic interpretation + paragraph function / critique.
- **Reproducible charts:** SVG bar charts use explicitly supplied numbers, units, and sources; no invented metrics.
- **Method evolution:** distinguish retained, modified, added, removed, and unknown changes between papers.
- **Single-file HTML:** local images, CSS, and JavaScript are embedded in one file for easy sharing. Explicitly sourced remote figures require internet access.
- **Agent Skills compatibility:** one `SKILL.md` with detailed on-demand references and a deterministic offline renderer.

## Quick start: run the demo without an AI account

You need **Python 3.10 or newer**. The basic builder uses only the Python standard library.

```bash
# Run from the repository root:
python3 scripts/build_reader.py \
  --input examples/illustrative-uav-paper/paper.json \
  --output dist/demo.html

python3 scripts/validate_reader.py dist/demo.html
```

Open `dist/demo.html` in your browser. This is a **fictional teaching demonstration**, not an actual research paper or an empirical evaluation. A prebuilt variant lives at [`docs/index.html`](docs/index.html) for GitHub Pages.

## Install in Codex

To make the skill available across your projects on macOS or Linux, clone the complete repository into Codex's user skill directory:

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/Wy9527-x/visual-paper-reader.git \
  ~/.agents/skills/visual-paper-reader
```

Then attach a paper PDF in Codex and send:

```text
$visual-paper-reader Read this paper and create a source-grounded bilingual visual HTML reader, with each figure directly below its explanation.
```

Codex detects newly installed skills automatically; if the skill does not appear, restart Codex. Alternatively, ask the built-in `$skill-installer` to install the root folder of `Wy9527-x/visual-paper-reader` with the skill name `visual-paper-reader`. See the [official Codex skill documentation](https://learn.chatgpt.com/docs/build-skills) and [platform notes](references/platform-compatibility.md).

To update a clean installation:

```bash
git -C ~/.agents/skills/visual-paper-reader pull --ff-only
```

If you want to try the renderer without installing the skill, use the demo commands above. It requires Python 3.10+; no API key is needed for rendering.

## Use with an AI coding agent

1. Install or point your compatible host at the `visual-paper-reader/` skill directory (it must contain `SKILL.md`). See [platform support](references/platform-compatibility.md).
2. Provide a PDF or an accessible source URL and a prompt such as:

   > Read this paper, identify its argument, inspect its figures, produce a bilingual visual reader, and use the Visual Paper Reader skill. Put each explanatory figure directly below the paragraph it belongs to. Cite pages, sources and numerical evidence. Generate a single HTML file.

3. The agent reads the sources and creates a `paper.json` according to [schema](references/schema.md) (machine-readable: [`assets/paper.schema.json`](assets/paper.schema.json)).
4. The agent runs `scripts/build_reader.py` and inspects the rendered result.

**Important limitation:** `build_reader.py` does **not** automatically analyze an arbitrary PDF, translate copyrighted text, or detect figures. That reasoning step is performed by the agent with appropriate PDF/vision tools, guided by `SKILL.md`. Figure cropping is an optional, **manual-region** helper.

## Architecture

```text
Paper / PDFs (agent tools)
         |
         v
Source-grounded academic analysis (SKILL.md + references/)
         |
         v
Structured paper.json (sections, paragraphs, inline figures, evidence)
         |
         v
scripts/build_reader.py + assets/reader.css + assets/reader.js
         |
         v
Self-contained interactive HTML
```

## Repository contents

```text
visual-paper-reader/
├── SKILL.md                       # Open Agent Skills entrypoint
├── assets/                        # HTML shell, CSS, JS and original logo
├── scripts/                       # Deterministic renderer, PDF crop helper, validators
├── references/                    # Reading, figure, copyright and design instructions
├── examples/illustrative-uav-paper/ # Original synthetic learning sample
├── tests/                         # Offline regression tests
├── docs/                          # Guides + ready-to-view standalone demo
├── .github/workflows/ci.yml       # Checks on push/PR
├── README.zh-CN.md                # Chinese guide
├── LICENSE                        # MIT (project-owned code and docs only)
└── THIRD_PARTY_NOTICES.md
```

## Figures and copyright

Paper figures are **not** automatically free to reproduce. Follow [`references/figures-and-copyright.md`](references/figures-and-copyright.md). Public examples should favor original diagrams and synthetic *clearly-labeled illustrative* content. The builder embeds local `image` assets and constrains their paths to the input folder. Explicitly declared `remote_image` figures load over HTTPS in the browser and require internet access. Original PDF page/figure citations are included as clickable provenance, not as silently distributed third-party content.

## Visual design

The 2.2 typography values are intentionally preserved as a design contract, not as a claim of pixel-perfect cloning: Chinese translation ~15px (14.5px at narrow widths), English close-reading ~15px in Lora/Georgia, annotation ~12.5px, notes ~14px. Use a white and soft-gray background, quiet blue links, an editorial hierarchy, restrained borders, and moderate rhythm. See [visual-design-2.2.md](references/visual-design-2.2.md).

"Apple-inspired" is an editorial shorthand, not an affiliation with Apple. No proprietary Apple font files or copyrighted brand imagery are bundled.

## Contributing, security and license

- [Contribute](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Third-party notices](THIRD_PARTY_NOTICES.md)
- [First GitHub release tutorial (中文)](docs/github-first-publish.zh-CN.md)
- **MIT** for original project code and documentation; third-party academic content retains its own license.

## Status

v0.1.1 is a tested **scaffold and working renderer**, not a promise of one-click PDF-to-perfect-HTML automation on every host. We welcome reports with reproducible inputs and appropriate reuse permissions.

### Important: original paper figures (v0.1.1)

The Skill now has a mandatory **original-figure audit** distinct from counting explanatory SVG diagrams. Use `type: "remote_image"` with `url`, `source_url`, `alt`, `caption`, `source`, and `rights_note` to show a verified author figure **within its argument paragraph** when redistribution is not authorized. Remote figures are **online-only**; original local crops may instead be embedded with `type: "image"` if rights allow. Run `python3 scripts/validate_reader.py dist/paper.html --min-original-figures 1` (choose a larger minimum to cover all relevant accessible figures). Never claim offline-complete figures if source images are remote.

In v0.1.1, `--min-original-figures` counts original-figure markers emitted for `remote_image` figures. Embedded local `image` figures remain supported but are not counted by this gate. The agent must verify authorship and source links; the renderer does not inspect remote image content.
