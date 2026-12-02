"""Reference measurement and length policy for SKILL.md.

Count only the body after the closing YAML delimiter. Token counts are
deterministic reference counts, not a promise about every model's tokenizer.
"""
from functools import lru_cache
import re

import tiktoken
import yaml

TOKEN_ENCODING = "o200k_base"
BODY_MAX_LINES = 500
BODY_MAX_TOKENS = 5000
DESCRIPTION_MAX_CHARS = 1024
BODY_TARGET_LINES = 150
DESCRIPTION_TARGET_CHARS = 150
DESCRIPTION_REVIEW_CHARS = 250

_FRONTMATTER = re.compile(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", re.DOTALL)


@lru_cache(maxsize=1)
def tokenizer():
    return tiktoken.get_encoding(TOKEN_ENCODING)


def inspect_skill(text, expected_name):
    """Return parsed metadata and complete metrics, errors and review items."""
    match = _FRONTMATTER.match(text)
    if not match:
        raise ValueError("missing YAML frontmatter")
    meta = yaml.safe_load(match.group(1))
    if not isinstance(meta, dict):
        raise ValueError("frontmatter must be a mapping")
    body = text[match.end():]
    desc = meta.get("description")
    report = {
        "name": expected_name,
        "description_chars": len(desc) if isinstance(desc, str) else None,
        "body_chars": len(body),
        "body_lines": len(body.splitlines()),
        "body_tokens": len(tokenizer().encode_ordinary(body)),
        "tokenizer": TOKEN_ENCODING,
        "hard_failures": [],
        "review": [],
    }
    errors, review = report["hard_failures"], report["review"]
    name = meta.get("name")
    if name != expected_name:
        errors.append("name does not match directory")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        errors.append("invalid skill name")
    if not isinstance(desc, str) or not desc.strip():
        errors.append("description missing or empty")
    else:
        n = len(desc)
        if n > DESCRIPTION_MAX_CHARS:
            errors.append(f"description {n} > {DESCRIPTION_MAX_CHARS} characters")
        if n > DESCRIPTION_REVIEW_CHARS:
            review.append(f"description {n} > {DESCRIPTION_REVIEW_CHARS} recommended characters")
        elif n > DESCRIPTION_TARGET_CHARS:
            review.append(f"description {n} > {DESCRIPTION_TARGET_CHARS}; verify extended description is necessary")
    if not body.strip():
        errors.append("empty body")
    if report["body_lines"] > BODY_MAX_LINES:
        errors.append(f"body {report['body_lines']} > {BODY_MAX_LINES} lines")
    if report["body_tokens"] > BODY_MAX_TOKENS:
        errors.append(f"body {report['body_tokens']} > {BODY_MAX_TOKENS} tokens")
    if report["body_lines"] > BODY_TARGET_LINES:
        review.append(f"body {report['body_lines']} > {BODY_TARGET_LINES} recommended lines")
    return meta, report
