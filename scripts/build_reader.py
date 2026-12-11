#!/usr/bin/env python3
"""Offline, deterministic paper-analysis JSON -> standalone HTML renderer.

This does not analyze PDF content. Use an AI agent and SKILL.md to prepare verified JSON.
No third-party Python dependency is needed.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
import mimetypes
import re
import sys
from pathlib import Path
from string import Template
from typing import Any
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_HIGHLIGHTS = {"thesis", "term", "evidence", "concession", "method"}
ALLOWED_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"}
ALLOWED_KINDS = {"paragraph"}
MAX_LOCAL_ASSET_BYTES = 12 * 1024 * 1024
SLUG_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9-]*$")


class DataError(ValueError):
    """Raised when structured paper data is invalid or unsafe."""


def require_text(value: Any, context: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DataError(f"{context} must be a nonempty string")
    return value.strip()


def optional_text(value: Any) -> str:
    if value is None:
        return ""
    if not isinstance(value, str):
        raise DataError("Optional text field must be a string")
    return value.strip()


def h(value: Any) -> str:
    return html.escape(str(value), quote=True)


def safe_url(url: str) -> str:
    url = optional_text(url)
    if not url:
        return ""
    parsed = urlsplit(url)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        raise DataError(f"Only HTTP(S) URLs are permitted: {url!r}")
    # Explicitly forbid credentials in links, which can confuse source provenance.
    if parsed.username or parsed.password:
        raise DataError("Credentials in source URLs are not allowed")
    return h(url)


def validate_figure(fig: dict[str, Any], ctx: str, asset_root: Path) -> None:
    if not isinstance(fig, dict):
        raise DataError(f"{ctx} must be an object")
    typ = fig.get("type")
    if typ not in {"image", "remote_image", "diagram", "bar_chart", "paper_page"}:
        raise DataError(f"{ctx}: unknown figure type {typ!r}")
    for fld in ("title", "caption", "source", "rights_note"):
        require_text(fig.get(fld), f"{ctx}.{fld}")
    safe_url(fig.get("source_url", ""))
    if typ == "image":
        require_text(fig.get("alt"), f"{ctx}.alt")
        path = require_text(fig.get("path"), f"{ctx}.path")
        image_path(path, asset_root)
    elif typ == "remote_image":
        require_text(fig.get("alt"), f"{ctx}.alt")
        remote = require_text(fig.get("url"), f"{ctx}.url")
        if not remote.startswith("https://"):
            raise DataError(f"{ctx}.url must be HTTPS")
        safe_url(remote)
        require_text(fig.get("source_url"), f"{ctx}.source_url")
    elif typ == "paper_page":
        url = require_text(fig.get("url"), f"{ctx}.url")
        if not url.startswith("https://"):
            raise DataError(f"{ctx}.url must be HTTPS")
        safe_url(url)
        page = fig.get("page")
        if type(page) is not int or not (1 <= page <= 999):
            raise DataError(f"{ctx}.page must be a positive integer")
    elif typ == "diagram":
        steps = fig.get("steps")
        if not isinstance(steps, list) or not (2 <= len(steps) <= 12):
            raise DataError(f"{ctx}.steps must contain 2 to 12 items")
        for i, step in enumerate(steps):
            if not isinstance(step, dict):
                raise DataError(f"{ctx}.steps[{i}] must be an object")
            require_text(step.get("title"), f"{ctx}.steps[{i}].title")
            optional_text(step.get("detail", ""))
    elif typ == "bar_chart":
        categories = fig.get("categories")
        series = fig.get("series")
        if not isinstance(categories, list) or not (1 <= len(categories) <= 20):
            raise DataError(f"{ctx}.categories must contain 1 to 20 items")
        for i, c in enumerate(categories):
            require_text(c, f"{ctx}.categories[{i}]")
        if not isinstance(series, list) or not (1 <= len(series) <= 4):
            raise DataError(f"{ctx}.series must contain 1 to 4 items")
        for j, row in enumerate(series):
            if not isinstance(row, dict):
                raise DataError(f"{ctx}.series[{j}] must be an object")
            require_text(row.get("name"), f"{ctx}.series[{j}].name")
            values = row.get("values")
            if not isinstance(values, list) or len(values) != len(categories):
                raise DataError(f"{ctx}.series[{j}] must have a value per category")
            for k, value in enumerate(values):
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                    raise DataError(f"{ctx}.series[{j}].values[{k}] must be a finite nonnegative number")
        if "max_value" in fig:
            top = fig["max_value"]
            if isinstance(top, bool) or not isinstance(top, (int, float)) or not math.isfinite(top) or top <= 0:
                raise DataError(f"{ctx}.max_value must be positive")
            if any(v > top for s in series for v in s["values"]):
                raise DataError(f"{ctx}.max_value is smaller than a data point")
        optional_text(fig.get("unit", ""))


def image_path(path_string: str, asset_root: Path) -> Path:
    raw = Path(path_string)
    if raw.is_absolute():
        raise DataError("Image path must be relative to the JSON file's folder")
    asset_root = asset_root.resolve()
    target = (asset_root / raw).resolve()
    try:
        target.relative_to(asset_root)
    except ValueError as exc:
        raise DataError(f"Image path escapes the input folder: {path_string!r}") from exc
    if target.suffix.lower() not in ALLOWED_IMAGE_SUFFIXES:
        raise DataError(f"Unsupported image format: {target.suffix}")
    if not target.is_file():
        raise DataError(f"Missing image asset: {target}")
    if target.stat().st_size > MAX_LOCAL_ASSET_BYTES:
        raise DataError(f"Image exceeds 12 MiB limit: {target}")
    if target.suffix.lower() == ".svg":
        data = target.read_text(encoding="utf-8")
        low = data.lower()
        # An SVG is displayed using an <img> data URL, but still reject active content.
        if any(token in low for token in ["<script", "<foreignobject", "javascript:", "<!entity", "<!doctype", "onload=", "onerror=", "<iframe"]):
            raise DataError(f"SVG asset contains unsafe markup: {target}")
    return target



def validate_equation(eq: dict[str, Any], ctx: str) -> None:
    if not isinstance(eq, dict):
        raise DataError(f"{ctx} must be an object")
    latex = require_text(eq.get("latex"), f"{ctx}.latex")
    for banned in ("\\href", "\\html", "\\style", "\\class", "\\require", "\\includegraphics", "\\write", "\\input"):
        if banned in latex:
            raise DataError(f"{ctx} contains disallowed LaTeX content: {banned}")
    if len(latex)>5000:
        raise DataError(f"{ctx}.latex exceeds length limit")
    require_text(eq.get("label"), f"{ctx}.label")
    require_text(eq.get("explanation"), f"{ctx}.explanation")
    require_text(eq.get("source_ref"), f"{ctx}.source_ref")


def validate_document(data: Any, asset_root: Path) -> None:
    if not isinstance(data, dict):
        raise DataError("Top-level JSON must be an object")
    meta = data.get("meta")
    summary = data.get("summary")
    sections = data.get("sections")
    if not isinstance(meta, dict) or not isinstance(summary, dict):
        raise DataError("Both meta and summary objects are required")
    require_text(meta.get("title"), "meta.title")
    require_text(summary.get("thesis"), "summary.thesis")
    safe_url(meta.get("source_url", ""))
    for field in ("subtitle", "authors", "year", "document_type"):
        optional_text(meta.get(field, ""))
    for field in ("context", "limitations"):
        optional_text(summary.get(field, ""))
    if "overview_details" in summary:
        overview=summary["overview_details"]
        if not isinstance(overview,dict):
            raise DataError("summary.overview_details must be an object")
        for field in ("research_problem", "core_idea", "system_pipeline", "how_to_read"):
            require_text(overview.get(field), f"summary.overview_details.{field}")
        for key in ("contributions", "evidence", "boundaries"):
            items=overview.get(key,[])
            if not isinstance(items,list) or not items:
                raise DataError(f"summary.overview_details.{key} must be a nonempty list")
            for j,item in enumerate(items):
                require_text(item,f"summary.overview_details.{key}[{j}]")
    for i, fig in enumerate(summary.get("overview_figures", [])):
        validate_figure(fig, f"summary.overview_figures[{i}]", asset_root)
    metrics = summary.get("metrics", [])
    if not isinstance(metrics, list) or len(metrics) > 8:
        raise DataError("summary.metrics must be a list of 0..8 items")
    for i, metric in enumerate(metrics):
        if not isinstance(metric, dict):
            raise DataError(f"summary.metrics[{i}] must be an object")
        require_text(str(metric.get("value", "")), f"summary.metrics[{i}].value")
        require_text(metric.get("label"), f"summary.metrics[{i}].label")
        optional_text(metric.get("note", ""))
    if not isinstance(sections, list) or not sections:
        raise DataError("sections must be a nonempty list")
    used_ids = set()
    for i, section in enumerate(sections):
        if not isinstance(section, dict):
            raise DataError(f"sections[{i}] must be an object")
        section_id = require_text(section.get("id"), f"sections[{i}].id")
        if not SLUG_RE.fullmatch(section_id):
            raise DataError(f"Invalid section id {section_id!r}: use letters, numbers and hyphens")
        if section_id in used_ids or section_id in {"overview", "comparison", "glossary", "argument", "quiz"}:
            raise DataError(f"Duplicate or reserved section id {section_id!r}")
        used_ids.add(section_id)
        require_text(section.get("title"), f"sections[{i}].title")
        optional_text(section.get("subtitle", ""))
        blocks = section.get("blocks")
        if not isinstance(blocks, list) or not blocks:
            raise DataError(f"sections[{i}].blocks must be a nonempty list")
        for j, block in enumerate(blocks):
            ctx = f"sections[{i}].blocks[{j}]"
            if not isinstance(block, dict) or block.get("type") not in ALLOWED_KINDS:
                raise DataError(f"{ctx}: supported block type is 'paragraph'")
            block_id = require_text(block.get("id"), f"{ctx}.id")
            if not SLUG_RE.fullmatch(block_id) or block_id in used_ids:
                raise DataError(f"Invalid or duplicate block id {block_id!r}")
            used_ids.add(block_id)
            english = require_text(block.get("english"), f"{ctx}.english")
            require_text(block.get("chinese"), f"{ctx}.chinese")
            require_text(block.get("source_ref"), f"{ctx}.source_ref")
            if block.get("english_type", "analytical_paraphrase") not in {"analytical_paraphrase", "licensed_excerpt"}:
                raise DataError(f"{ctx}.english_type must be analytical_paraphrase or licensed_excerpt")
            highlights = block.get("highlights", [])
            if not isinstance(highlights, list):
                raise DataError(f"{ctx}.highlights must be a list")
            for k, mark in enumerate(highlights):
                if not isinstance(mark, dict) or mark.get("kind") not in ALLOWED_HIGHLIGHTS:
                    raise DataError(f"{ctx}.highlights[{k}] has invalid kind")
                substring = require_text(mark.get("text"), f"{ctx}.highlights[{k}].text")
                if substring not in english:
                    raise DataError(f"{ctx}: highlight substring {substring!r} not found in English text")
            ann = block.get("annotation", {})
            if not isinstance(ann, dict):
                raise DataError(f"{ctx}.annotation must be an object")
            for fld in ("function", "logic", "caveat"):
                optional_text(ann.get(fld, ""))
            for k,eq in enumerate(block.get("equations", [])):
                validate_equation(eq, f"{ctx}.equations[{k}]")
            figures = block.get("figures", [])
            if not isinstance(figures, list):
                raise DataError(f"{ctx}.figures must be an array")
            for k, fig in enumerate(figures):
                validate_figure(fig, f"{ctx}.figures[{k}]", asset_root)
    if "conclusion" in data:
        conclusion=data["conclusion"]
        if not isinstance(conclusion,dict):
            raise DataError("conclusion must be an object")
        paragraphs=conclusion.get("paragraphs",[])
        if not isinstance(paragraphs,list) or len(paragraphs)<3:
            raise DataError("conclusion.paragraphs requires at least three detailed paragraphs")
        for i,paragraph in enumerate(paragraphs):
            require_text(paragraph,f"conclusion.paragraphs[{i}]")
        for name in ("strongest_evidence","weakest_evidence","research_insights"):
            require_text(conclusion.get(name),f"conclusion.{name}")
    for i, entry in enumerate(data.get("argument_map", [])):
        if not isinstance(entry, dict):
            raise DataError(f"argument_map[{i}] must be an object")
        require_text(entry.get("stage"), f"argument_map[{i}].stage")
        require_text(entry.get("text"), f"argument_map[{i}].text")
    for i, entry in enumerate(data.get("glossary", [])):
        if not isinstance(entry, dict):
            raise DataError(f"glossary[{i}] must be an object")
        require_text(entry.get("term"), f"glossary[{i}].term")
        require_text(entry.get("definition"), f"glossary[{i}].definition")
    comp = data.get("comparison", {})
    if not isinstance(comp, dict):
        raise DataError("comparison must be an object")
    for i, row in enumerate(comp.get("rows", [])):
        if not isinstance(row, dict):
            raise DataError(f"comparison.rows[{i}] must be an object")
        for key in ("aspect", "left", "right", "change"):
            require_text(row.get(key), f"comparison.rows[{i}].{key}")
    for i, item in enumerate(data.get("quiz", [])):
        if not isinstance(item, dict):
            raise DataError(f"quiz[{i}] must be an object")
        require_text(item.get("question"), f"quiz[{i}].question")
        opts = item.get("options")
        if not isinstance(opts, list) or len(opts) < 2 or len(opts) > 6:
            raise DataError(f"quiz[{i}].options must contain 2–6 answers")
        for j, choice in enumerate(opts):
            require_text(choice, f"quiz[{i}].options[{j}]")
        answer = item.get("answer_index")
        if type(answer) is not int or not (0 <= answer < len(opts)):
            raise DataError(f"quiz[{i}].answer_index must be a valid zero-based integer")
        require_text(item.get("explanation"), f"quiz[{i}].explanation")


def mark_english(text: str, marks: list[dict[str, str]]) -> str:
    spans: list[tuple[int, int, str]] = []
    for mark in marks:
        token = mark["text"]
        start = text.find(token)
        end = start + len(token)
        if start < 0:
            raise DataError(f"Missing highlighted text: {token!r}")
        spans.append((start, end, mark["kind"]))
    spans.sort()
    if any(a[1] > b[0] for a, b in zip(spans, spans[1:])):
        raise DataError("Highlighted substrings overlap; make highlights nonoverlapping")
    output = []
    last = 0
    for start, end, kind in spans:
        output.append(h(text[last:start]))
        output.append(f'<mark class="mark-{kind}">{h(text[start:end])}</mark>')
        last = end
    output.append(h(text[last:]))
    return "".join(output)


def local_data_uri(fig: dict[str, Any], asset_root: Path) -> str:
    path = image_path(fig["path"], asset_root)
    mime = {".svg": "image/svg+xml", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}.get(path.suffix.lower())
    mime = mime or mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def wrap_svg_label(text: str, width: int = 16, max_lines: int = 2) -> list[str]:
    text = str(text).strip()
    out = []
    while text and len(out) < max_lines:
        if len(text) <= width:
            out.append(text)
            break
        out.append(text[:width])
        text = text[width:]
    if text and len(out) == max_lines and len(text) > width:
        out[-1] = out[-1][:-1] + "…"
    return out


def diagram_svg(steps: list[dict[str, str]]) -> str:
    """Author-declared ordered steps only. Never infer hidden branches."""
    count = len(steps)
    width = max(820, 220 * count)
    gap = 34
    left = 24
    node_width = (width - 2 * left - gap * (count - 1)) / count
    height = 174
    palette = ["#e3eaf2", "#ebeff3", "#e5efe8", "#ece7f2", "#e8eff0"]
    out = [f'<svg class="diagram-svg" viewBox="0 0 {width} {height}" role="img" aria-label="顺序流程示意图">']
    for i, step in enumerate(steps):
        x = left + i * (node_width + gap)
        color = palette[i % len(palette)]
        out.append(f'<rect x="{x:.1f}" y="22" width="{node_width:.1f}" height="122" rx="15" fill="{color}"/>')
        out.append(f'<text x="{x+14:.1f}" y="45" font-size="10" font-weight="700" fill="#7b7b82">STEP {i+1:02d}</text>')
        for line_i, line in enumerate(wrap_svg_label(step["title"], 13)):
            out.append(f'<text x="{x+14:.1f}" y="{71+line_i*18}" class="step-title">{h(line)}</text>')
        detail_lines = wrap_svg_label(step.get("detail", ""), 22)
        for line_i, line in enumerate(detail_lines):
            out.append(f'<text x="{x+14:.1f}" y="{114+line_i*14}" class="step-detail">{h(line)}</text>')
        if i < count - 1:
            ax = x + node_width + 5
            out.append(f'<path d="M{ax:.1f} 83 h{gap-10} l-6 -5 m6 5 l-6 5" fill="none" stroke="#7c8590" stroke-width="1.5"/>')
    out.append('</svg>')
    return "".join(out)


def neat_number(value: float) -> str:
    if int(value) == value:
        return str(int(value))
    return f"{value:.2f}".rstrip("0").rstrip(".")


def chart_svg(fig: dict[str, Any]) -> str:
    cats = fig["categories"]
    series = fig["series"]
    unit = fig.get("unit", "")
    top = float(fig.get("max_value", max(max(row["values"]) for row in series) * 1.12 or 1))
    width, left, plot_width = 920, 185, 630
    bar_height, gap_bar, group_gap = 17, 6, 16
    group_h = len(series) * (bar_height + gap_bar) + group_gap
    height = 44 + group_h * len(cats) + 46
    colors = ["#1e6597", "#54977a", "#a289c9", "#c79a59"]
    out = [f'<svg class="chart-svg" viewBox="0 0 {width} {height}" role="img" aria-label="{h(fig["title"])}">']
    for tick in range(5):
        x = left + plot_width * tick / 4
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="23" y2="{height-41}" stroke="#dddddf" stroke-dasharray="3 5"/>')
        out.append(f'<text x="{x:.1f}" y="{height-16}" text-anchor="middle" font-size="10" fill="#77777e">{h(neat_number(top*tick/4))}{h(unit)}</text>')
    for c_idx, cat in enumerate(cats):
        base_y = 32 + c_idx * group_h
        out.append(f'<text x="{left-13}" y="{base_y+15}" text-anchor="end" font-size="11.5" fill="#494950">{h(str(cat)[:24])}</text>')
        for s_idx, series_item in enumerate(series):
            value = float(series_item["values"][c_idx])
            y = base_y + s_idx * (bar_height + gap_bar)
            bw = plot_width * value / top
            col = colors[s_idx]
            out.append(f'<rect x="{left}" y="{y}" width="{max(0,bw):.1f}" height="{bar_height}" rx="3" fill="{col}"/>')
            label = f'{neat_number(value)}{unit}'
            out.append(f'<text x="{min(width-18,left+bw+8):.1f}" y="{y+12}" font-size="11" font-weight="650" fill="#34343a">{h(label)}</text>')
    x = left
    for s_idx, entry in enumerate(series):
        y = height-1
        out.append(f'<rect x="{x}" y="{y-11}" width="8" height="8" rx="2" fill="{colors[s_idx]}"/>')
        out.append(f'<text x="{x+13}" y="{y-4}" font-size="10.5" fill="#6e6e73">{h(entry["name"])}</text>')
        x += max(95, 16 + 8 * len(entry["name"]))
    out.append('</svg>')
    return "".join(out)


def render_figure(fig: dict[str, Any], asset_root: Path) -> str:
    typ = fig["type"]
    if typ == "image":
        visual = f'<img src="{local_data_uri(fig, asset_root)}" alt="{h(fig["alt"])}" loading="lazy">'
        kind = "图片 / 原图或自绘（参见图注）"
    elif typ == "remote_image":
        image_url = safe_url(fig["url"])
        visual = (f'<img src="{image_url}" alt="{h(fig["alt"])}" loading="lazy" '
                  'decoding="async" referrerpolicy="no-referrer" data-remote-figure="true">'
                  '<p class="remote-figure-hint">作者原图来自论文网站，显示需联网；如果图片未出现，请点击“查看来源”。</p>')
        kind = "作者论文原图 · 在线加载（非自绘）"
    elif typ == "paper_page":
        doc_url = safe_url(fig["url"])
        page = fig["page"]
        visual = (f'<div class="paper-source-preview"><iframe data-source-paper-page="true" loading="lazy" '
                  f'title="{h(fig["title"])}" src="{doc_url}#page={page}&zoom=page-fit"></iframe>'
                  f'<p>这是原论文 PDF 第 {page} 页的在线预览。无法加载时请点击下方「查看来源」。</p></div>')
        kind="原论文 PDF 页 · 在线核对"
    elif typ == "diagram":
        visual = diagram_svg(fig["steps"])
        kind = "根据来源重绘的顺序解释图"
    else:
        visual = chart_svg(fig)
        kind = "根据所列数值绘制的统计图"
    source_link = safe_url(fig.get("source_url", ""))
    source_html = f'<a href="{source_link}" target="_blank" rel="noopener noreferrer">查看来源</a>' if source_link else ""
    figure_open = '<figure class="figure original-figure" data-source-kind="original">' if typ == "remote_image" else '<figure class="figure">'
    return (
        figure_open +
        '<div class="figure-header">'
        f'<strong>{h(fig["title"])}</strong><span class="figure-kind">{h(kind)}</span>'
        '</div>'
        '<div class="figure-canvas">'
        f'{visual}<button class="zoom-trigger" type="button" aria-label="放大查看 {h(fig["title"])}">放大查看 ↗</button>'
        '</div>'
        f'<figcaption class="figure-caption"><b>看图提示：</b>{h(fig["caption"])}</figcaption>'
        f'<p class="figure-provenance">来源：{h(fig["source"])} · 权利说明：{h(fig["rights_note"])} {source_html}</p>'
        '</figure>'
    )



def render_equations(equations: list[dict[str,Any]]) -> str:
    if not equations:
        return ""
    out=[]
    for eq in equations:
        latex=h(eq["latex"])
        out.append('<div class="equation-card" data-latex-equation="true">'
                   f'<div class="equation-top"><strong>论文公式 {h(eq["label"])}</strong><span>{h(eq["source_ref"])}</span></div>'
                   f'<div class="equation-display">\\[{latex}\\]</div>'
                   f'<p class="equation-explainer">{h(eq["explanation"])}</p>'
                   f'<details><summary>查看 LaTeX 源码</summary><pre class="latex-source">{latex}</pre></details>'
                   '</div>')
    return '<div class="equation-list" aria-label="原文 LaTeX 公式">'+''.join(out)+'</div>'


def render_paragraph(block: dict[str, Any], asset_root: Path) -> str:
    english_type = block.get("english_type", "analytical_paraphrase")
    label = "EN · ANALYTICAL PARAPHRASE" if english_type == "analytical_paraphrase" else "EN · LICENSED EXCERPT"
    english = mark_english(block["english"], block.get("highlights", []))
    annotation = block.get("annotation", {})
    pieces = []
    for key, title in (("function", "段落功能"), ("logic", "论证位置"), ("caveat", "值得注意 / 证据边界")):
        if annotation.get(key):
            cls = "annotation-group caveat" if key == "caveat" else "annotation-group"
            pieces.append(f'<div class="{cls}"><b>{title}</b><p>{h(annotation[key])}</p></div>')
    annotation_html = '<aside class="annotation"><div class="annotation-title">ACADEMIC NOTE</div>' + "".join(pieces or ['<p class="annotation-group">保留原有段落的论证角色，未追加无根据的批评。</p>']) + '</aside>'
    equation_html = render_equations(block.get("equations", []))
    figure_html = ""
    if block.get("figures"):
        figure_html = '<div class="inline-figures" aria-label="与上述文字对应的图解">' + ''.join(render_figure(fig, asset_root) for fig in block["figures"]) + '</div>'
    return (
        f'<article class="reading-unit" id="{h(block["id"])}">'
        '<div class="reading-pair"><div class="bilingual">'
        f'<div class="en-pane"><div class="pane-label"><span>{label}</span><span class="source-ref">{h(block["source_ref"])}</span></div><p class="english">{english}</p></div>'
        f'<div class="zh-pane"><div class="pane-label">中文学术意译 · CHINESE INTERPRETATION</div><p class="chinese">{h(block["chinese"])}</p></div>'
        f'</div>{annotation_html}</div>{equation_html}{figure_html}</article>'
    )


def section_header(idx: int, section: dict[str, Any]) -> str:
    return f'<div class="section-head"><div class="kicker">{idx:02d} · PAPER READING</div><h2>{h(section["title"])}</h2><p>{h(section.get("subtitle", ""))}</p></div>'


def render_summary(data: dict[str, Any], asset_root: Path) -> str:
    summary = data["summary"]
    side = "".join(
        f'<div class="metric"><strong>{h(item["value"])}</strong><span>{h(item["label"])}</span><small>{h(item.get("note", ""))}</small></div>'
        for item in summary.get("metrics", [])
    )
    metrics = f'<div class="metric-row">{side}</div>' if side else ""
    overview=summary.get("overview_details", {})
    deep=""
    if overview:
        sections=[("研究问题：为什么做",overview["research_problem"]),("核心方法：怎样解决",overview["core_idea"]),
                  ("运行过程：从输入到飞行",overview["system_pipeline"]),("阅读路线：建议先看什么",overview["how_to_read"])]
        chapters=''.join(f'<article class="overview-story"><h3>{h(k)}</h3><p>{h(v)}</p></article>' for k,v in sections)
        lists=''
        for label,key in (("核心贡献","contributions"),("主要证据","evidence"),("阅读边界","boundaries")):
            lis=''.join(f'<li>{h(x)}</li>' for x in overview[key])
            lists+=f'<div class="overview-list"><h3>{label}</h3><ul>{lis}</ul></div>'
        deep=f'<div class="overview-long"><div class="overview-story-grid">{chapters}</div><div class="overview-list-grid">{lists}</div></div>'
    overview_figures=''.join(render_figure(fig, asset_root) for fig in summary.get("overview_figures",[]))
    return (
        '<section id="overview" class="panel-section">'
        '<div class="summary-hero">'
        '<div class="summary-copy"><div class="kicker">THE PAPER IN ONE MINUTE</div>'
        f'<h2>{h(summary["thesis"])}</h2><p>{h(summary.get("context", ""))}</p></div>'
        '<div class="summary-side"><h3>阅读时应注意</h3>'
        f'<p>{h(summary.get("limitations", "") or "阅读方法与结果时，请同时检查图表来源、实验条件及失效边界。")}</p>'
        '<p>先看架构与图解，再读英中逐段批注。</p></div></div>'
        f'{metrics}{deep}{overview_figures}</section>'
    )


def render_optional_sections(data: dict[str, Any]) -> dict[str, str]:
    result = {"comparison": "", "glossary": "", "argument": "", "quiz": ""}
    comp = data.get("comparison", {})
    if comp.get("rows"):
        rows = "".join(
            f'<tr><td>{h(row["aspect"])}</td><td>{h(row["left"])}</td><td>{h(row["right"])}</td><td>{h(row["change"])}</td></tr>'
            for row in comp["rows"]
        )
        result["comparison"] = (
            '<section class="panel-section" id="comparison"><div class="section-head"><div class="kicker">COMPARISON</div>'
            f'<h2>{h(comp.get("title", "论文版本与方法对照"))}</h2><p>区分新增、保留、修改、移除与尚不能确认的差异。</p></div>'
            '<div class="table-wrap"><table class="compare-table"><thead><tr><th>维度</th>'
            f'<th>{h(comp.get("left_label", "旧版本"))}</th><th>{h(comp.get("right_label", "新版本"))}</th><th>变化分析</th>'
            f'</tr></thead><tbody>{rows}</tbody></table></div></section>'
        )
    terms = data.get("glossary", [])
    if terms:
        cards = "".join(f'<div class="glossary-item"><strong>{h(item["term"])}</strong><p>{h(item["definition"])}</p></div>' for item in terms)
        result["glossary"] = f'<section class="panel-section" id="glossary"><div class="section-head"><div class="kicker">TERMS & CONCEPTS</div><h2>术语与概念</h2><p>用技术定义和通俗解释降低阅读难度。</p></div><div class="glossary-grid">{cards}</div></section>'
    args = data.get("argument_map", [])
    if args:
        cards = "".join(f'<div class="argument-item"><strong>{h(item["stage"])}</strong><p>{h(item["text"])}</p></div>' for item in args)
        result["argument"] = f'<section class="panel-section" id="argument"><div class="section-head"><div class="kicker">ARGUMENT MAP</div><h2>全文论证结构</h2><p>研究问题如何连接方法、证据与结论？</p></div><div class="argument-grid">{cards}</div></section>'
    quizzes = data.get("quiz", [])
    if quizzes:
        cards = []
        for i, item in enumerate(quizzes):
            options = "".join(
                f'<label><input type="radio" name="q{i}" value="{j}">{h(option)}</label>'
                for j, option in enumerate(item["options"])
            )
            cards.append(
                f'<div class="quiz-card" data-answer="{item["answer_index"]}" data-explanation="{h(item["explanation"])}">'
                f'<h3>{i+1}. {h(item["question"])}</h3>{options}'
                '<button type="button" class="quiz-check">检查答案</button><p class="quiz-result" aria-live="polite"></p></div>'
            )
        result["quiz"] = '<section class="panel-section" id="quiz"><div class="section-head"><div class="kicker">LEARNING CHECK</div><h2>自测与回顾</h2><p>检查对核心概念和技术逻辑的掌握。</p></div>' + "".join(cards) + '</section>'
    return result



def render_conclusion(data:dict[str,Any])->str:
    c=data.get("conclusion")
    if not c:
        return ""
    paras=''.join(f'<p>{h(p)}</p>' for p in c["paragraphs"])
    return ('<section class="panel-section extended-conclusion" id="conclusion">'
        '<div class="section-head"><div class="kicker">DETAILED FINAL SYNTHESIS</div><h2>论文完整总结与研究判断</h2>'
        '<p>回收问题、方法、实验、失败边界与可迁移的研究思想。</p></div>'
        f'<div class="conclusion-essay">{paras}</div>'
        '<div class="conclusion-judgment">'
        f'<article><h3>最有说服力的证据</h3><p>{h(c["strongest_evidence"])}</p></article>'
        f'<article><h3>最重要的不足</h3><p>{h(c["weakest_evidence"])}</p></article>'
        f'<article><h3>可延伸的研究方向</h3><p>{h(c["research_insights"])}</p></article>'
        '</div></section>')


def render_document(data: dict[str, Any], input_dir: Path) -> str:
    validate_document(data, input_dir)
    meta = data["meta"]
    section_html = []
    nav = ['<a href="#overview">全景</a>']
    section_html.append(
        '<div class="reading-controls" aria-label="阅读模式">'
        '<button class="mode-choice active" type="button" data-mode="all" aria-pressed="true">双语与批注</button>'
        '<button class="mode-choice" type="button" data-mode="chinese" aria-pressed="false">仅中文</button>'
        '<button class="mode-choice" type="button" data-mode="focus" aria-pressed="false">专注阅读</button>'
        '</div>'
    )
    for i, section in enumerate(data["sections"], 1):
        nav.append(f'<a href="#{h(section["id"])}">{h(section["title"].split("｜")[-1][:12])}</a>')
        blocks = "".join(render_paragraph(block, input_dir) for block in section["blocks"])
        section_html.append(f'<section class="panel-section" id="{h(section["id"])}">{section_header(i,section)}{blocks}</section>')
    opt = render_optional_sections(data)
    conclusion_html=render_conclusion(data)
    for key, link_name in (("comparison", "版本比较"), ("glossary", "术语"), ("argument", "论证总览"), ("quiz", "自测")):
        if opt[key]:
            nav.append(f'<a href="#{key}">{link_name}</a>')
    if conclusion_html:
        nav.append('<a href="#conclusion">详细总结</a>')
    meta_bits = [meta.get("authors", ""), meta.get("year", ""), meta.get("document_type", "")]
    meta_url = safe_url(meta.get("source_url", ""))
    line = ''.join(f'<span>{h(bit)}</span>' for bit in meta_bits if bit)
    if meta_url:
        line += f'<a href="{meta_url}" target="_blank" rel="noopener noreferrer">论文来源 ↗</a>'
    source_notice = (
        '请结合图注核对来源：论文原始图片需要独立使用许可；自绘图不等同于实验测量。'
        '英文内容为有标识的分析性重述或经许可的短引文。'
    )
    shell = (ROOT / 'assets' / 'reader-shell.html').read_text(encoding='utf-8')
    css = (ROOT / 'assets' / 'reader.css').read_text(encoding='utf-8')
    js = (ROOT / 'assets' / 'reader.js').read_text(encoding='utf-8')
    # Prevent an embedded runtime script tag from accidentally closing the template block.
    js = js.replace('</script', '<\\/script')
    # All values substituted at once, so user text cannot become a second template expansion.
    return Template(shell).substitute(
        PAGE_TITLE=h(meta['title']) + ' | Visual Paper Reader',
        TITLE=h(meta['title']),
        SUBTITLE=h(meta.get('subtitle', '')),
        META_LINE=line,
        SOURCE_NOTICE=h(source_notice),
        NAV_LINKS=''.join(nav),
        SUMMARY_SECTION=render_summary(data,input_dir),
        MAIN_SECTIONS=''.join(section_html),
        COMPARISON_SECTION=opt['comparison'],
        GLOSSARY_SECTION=opt['glossary'],
        ARGUMENT_SECTION=opt['argument'],
        QUIZ_SECTION=opt['quiz'],
        CONCLUSION_SECTION=conclusion_html,
        MATH_JS=(ROOT / 'assets' / 'vendor' / 'mathjax-tex-svg.js').read_text(encoding='utf-8').replace('</script', '<\\/script'),
        INLINE_CSS=css,
        INLINE_JS=js,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description='Build a standalone visual paper reader from reviewed JSON data')
    parser.add_argument('--input', required=True, type=Path, help='UTF-8 paper.json')
    parser.add_argument('--output', required=True, type=Path, help='Generated single-file HTML')
    args = parser.parse_args()
    try:
        infile = args.input.resolve(strict=True)
        data = json.loads(infile.read_text(encoding='utf-8'))
        document = render_document(data, infile.parent)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(document, encoding='utf-8')
        print(f'OK: {args.output} ({args.output.stat().st_size:,} bytes)')
        return 0
    except (DataError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
