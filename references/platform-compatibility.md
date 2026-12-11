# Platform compatibility — avoid overclaiming

The `SKILL.md` folder follows the vendor-neutral [Agent Skills format](https://agentskills.io/specification), which defines what lives **inside** a skill directory. Each host decides whether, where and how it loads skills and what file/PDF/shell tools are available.

## Examples of host-specific locations (check current host docs)

- **OpenAI Codex**: repository/user `.agents/skills/visual-paper-reader/SKILL.md` is a documented skill search path. See https://learn.chatgpt.com/docs/build-skills and your current Codex docs.
- **Claude Code**: e.g. `.claude/skills/visual-paper-reader/SKILL.md` in a project, or a user skill folder. See https://code.claude.com/docs/en/skills.
- **Other Agent Skills-compatible coding agents**: follow their current installation location and local tool instructions.
- **ChatGPT web**: publishing a GitHub repo does **not** automatically make a Skill installable or discoverable inside every ChatGPT chat. Product-specific plugin packaging/distribution may be needed.

To install manually, copy the **whole repository folder** (not just SKILL.md) to the location your host scans. Preserve relative paths to `scripts`, `assets`, and `references`. Some hosts require restart/reload.

The cross-platform guarantee here is limited to **portable instructions and portable Python rendering**, not identical agent reasoning quality or automatic PDF extraction on every platform.
