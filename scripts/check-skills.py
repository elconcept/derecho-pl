"""Read-only marketplace guard: validate existing skills, LOGs and source syntax.

The reference architecture is guidance, not an instruction to rewrite SKILL.md.
Do not auto-sync RULES or enforce unapproved methodological changes.
"""
from pathlib import Path
import ast
import json
import re
import subprocess
import sys
import yaml

root = Path(__file__).resolve().parents[1]
skills = sorted((root / "plugins").glob("*/skills/*/SKILL.md"))
if not skills:
    raise SystemExit("FAIL: no skills")
errors = []
for path in skills:
    try:
        text = path.read_text(encoding="utf-8")
        match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", text, re.S)
        if not match:
            raise ValueError("missing YAML frontmatter")
        meta = yaml.safe_load(match.group(1))
        if not isinstance(meta, dict) or meta.get("name") != path.parent.name:
            raise ValueError("name does not match directory")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", meta["name"]):
            raise ValueError("invalid skill name")
        desc = meta.get("description")
        if not isinstance(desc, str) or not desc.strip() or len(desc) > 1024:
            raise ValueError("description missing or exceeds 1024 characters")
        if not text[match.end():].strip() or len(text.splitlines()) > 500:
            raise ValueError("empty body or >500 lines")
        if not (path.parent / "LOG.md").is_file() or not (path.parent / "LOG.md").stat().st_size:
            raise ValueError("missing/empty LOG.md")
        print(f"PASS {path.parent.name}: {len(desc)} description characters, {len(text.splitlines())} lines")
    except Exception as exc:
        errors.append(f"{path.relative_to(root)}: {exc}")

# Parse all tracked source files, including historical import adapters.
for path in sorted((root / "plugins").rglob("*")):
    if not path.is_file():
        continue
    try:
        if path.suffix == ".py":
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        elif path.suffix == ".json":
            json.loads(path.read_text(encoding="utf-8"))
        elif path.suffix == ".mjs":
            subprocess.run(["node", "--check", str(path)], check=True)
    except Exception as exc:
        errors.append(f"{path.relative_to(root)}: {exc}")
if not (root / "references/format-pluginu-funkcyjnego.md").is_file():
    errors.append("missing functional plugin reference")
if errors:
    print("\n".join("FAIL " + e for e in errors), file=sys.stderr)
    raise SystemExit(1)
print(f"PASS syntax and LOGs for {len(skills)} skills")
