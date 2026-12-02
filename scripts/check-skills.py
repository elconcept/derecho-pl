"""Read-only marketplace guard: validate skills, LOGs and source syntax.

The reference architecture is guidance, not an instruction to rewrite SKILL.md.
Do not auto-sync RULES or enforce unapproved methodological changes.
"""
from pathlib import Path
import ast
import json
import subprocess
import sys
import yaml

from skill_limits import inspect_skill

ROOT = Path(__file__).resolve().parents[1]


def main(root=ROOT):
    skills = sorted((root / "plugins").glob("*/skills/*/SKILL.md"))
    if not skills:
        print("FAIL: no skills", file=sys.stderr)
        return 1
    errors = []
    for path in skills:
        relative = path.relative_to(root).as_posix()
        try:
            _, report = inspect_skill(path.read_bytes().decode("utf-8"), path.parent.name)
            log = path.parent / "LOG.md"
            if not log.is_file() or not log.stat().st_size:
                report["hard_failures"].append("missing/empty LOG.md")
            agent = path.parent / "agents/openai.yaml"
            try:
                meta = yaml.safe_load(agent.read_text(encoding="utf-8"))
                interface = meta.get("interface") if isinstance(meta, dict) else None
                if not isinstance(interface, dict) or any(
                    not isinstance(interface.get(key), str) or not interface[key].strip()
                    for key in ("display_name", "short_description", "default_prompt")
                ):
                    raise ValueError("missing interface fields")
            except (OSError, ValueError, yaml.YAMLError) as exc:
                report["hard_failures"].append(f"invalid/missing agents/openai.yaml: {exc}")
            report["path"] = relative
            print("SKILL_METRICS " + json.dumps(report, ensure_ascii=False))
            errors.extend(f"{relative}: {item}" for item in report["hard_failures"])
            if not report["hard_failures"]:
                print(f"PASS {path.parent.name}: {report['description_chars']} description chars, "
                      f"{report['body_chars']} body chars, {report['body_lines']} body lines, "
                      f"{report['body_tokens']} body tokens")
            for item in report["review"]:
                print(f"DO WERYFIKACJI {relative}: {item}")
        except Exception as exc:
            errors.append(f"{relative}: {exc}")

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
        return 1
    print(f"PASS syntax, LOGs and agent metadata for {len(skills)} skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
