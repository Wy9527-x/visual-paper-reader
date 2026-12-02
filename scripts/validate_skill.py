#!/usr/bin/env python3
"""Check the open Agent Skills frontmatter subset without non-stdlib YAML dependencies."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ALLOWED_TOP_FIELDS = {'name', 'description', 'license', 'compatibility', 'metadata', 'allowed-tools'}


def validate_skill(root: Path) -> list[str]:
    errors: list[str] = []
    path = root / 'SKILL.md'
    if not path.is_file():
        return ['Missing SKILL.md']
    content = path.read_text(encoding='utf-8')
    lines = content.splitlines()
    if not lines or lines[0].strip() != '---':
        return ['SKILL.md must start with YAML frontmatter ---']
    try:
        close = lines.index('---', 1)
    except ValueError:
        return ['SKILL.md frontmatter is not closed with ---']
    head = lines[1:close]
    fields: dict[str, str] = {}
    in_metadata = False
    for line in head:
        if not line.strip() or line.strip().startswith('#'):
            continue
        if line.startswith('  ') and in_metadata:
            continue
        if line[0].isspace():
            errors.append(f'Unexpected indentation in frontmatter: {line!r}')
            continue
        if ':' not in line:
            errors.append(f'Unparseable frontmatter line: {line!r}')
            continue
        key, value = line.split(':', 1)
        key = key.strip()
        value = value.strip().strip('"\'')
        if key not in ALLOWED_TOP_FIELDS:
            errors.append(f'Unsupported top-level frontmatter key {key!r}')
        if key in fields:
            errors.append(f'Duplicate frontmatter field {key!r}')
        fields[key] = value
        in_metadata = key == 'metadata'
    name = fields.get('name', '')
    description = fields.get('description', '')
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or len(name) > 64:
        errors.append('name must be <=64 characters with lowercase letters/digits/hyphens')
    if name != root.name:
        errors.append(f'SKILL name {name!r} does not match folder {root.name!r}')
    if not description or len(description) > 1024:
        errors.append('description must be 1..1024 characters')
    if fields.get('compatibility') and len(fields['compatibility']) > 500:
        errors.append('compatibility must be <=500 characters')
    if len(lines) > 500:
        errors.append('SKILL.md is >500 lines; use referenced resources instead')
    for folder in ('scripts', 'assets', 'references'):
        if not (root / folder).is_dir():
            errors.append(f'Missing {folder}/ directory')
    for script in ('build_reader.py', 'validate_reader.py'):
        if not (root / 'scripts' / script).is_file():
            errors.append(f'Missing scripts/{script}')
    if fields.get('license') == 'MIT' and not (root / 'LICENSE').is_file():
        errors.append('MIT license declared but LICENSE file is missing')
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description='Validate the project Agent Skill entrypoint')
    parser.add_argument('root', nargs='?', default='.', type=Path)
    args = parser.parse_args()
    problems = validate_skill(args.root.resolve())
    if problems:
        for p in problems:
            print('FAIL:', p, file=sys.stderr)
        return 1
    print('PASS: Agent Skills frontmatter and repository layout')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
