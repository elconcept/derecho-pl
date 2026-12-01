"""MODEL page transcription -> original Document Intelligence contract 1.2.0.

This is a deterministic input adapter alongside the original vlm-html adapter,
not an OCR engine. Working geometry is kept without introducing duplicated text
into blocks. MODEL never gets an invented probability. Source descriptions are
not verbatim quotations. Final release is additionally bound by PDF QA in
assemble_bundle.stage/seal.
"""
from __future__ import annotations

from datetime import datetime
import math
from pathlib import Path
from copy import deepcopy

from contract import Block, BLOCK_TYPES, build_contract, validate
import signature


_COORD = "normalized-displayed-cropbox-top-left-xyxy"
_TYPES = {"signature_field": "signature", "handwriting": "paragraph", "logo": "figure"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bbox(value):
    require(isinstance(value, list) and len(value) == 4 and
            all(type(x) in (float, int) and math.isfinite(x) for x in value), "invalid bbox")
    x0, y0, x1, y1 = value
    require(0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1, "bbox outside displayed CropBox")
    return list(value)


def build_document_contract(document, source, *, threshold=0.85, created_at=None,
                            classify_signatures=True):
    source = Path(source)
    info = document["source"]
    require(source.name == info["filename"], "source filename mismatch")
    require(info["kind"] in ("pdf", "image"), "unknown source kind")
    require(document["coordinate_system"] == _COORD, "unknown coordinate system")
    pages = document["pages"]
    total = info["page_count"]
    require(type(total) is int and total > 0 and len(pages) == total, "page count mismatch")
    require([p["page_number"] for p in pages] == list(range(1, total + 1)), "physical page coverage mismatch")
    require(type(threshold) in (float, int) and 0 <= threshold <= 1, "invalid threshold")
    if created_at is not None:
        require(isinstance(created_at, str) and datetime.fromisoformat(created_at).tzinfo is not None,
                "invalid creation timestamp")
    blocks, extensions, page_info, ids = [], [], [], set()
    for page in pages:
        number = page["page_number"]
        page_kind = page["page_kind"]
        require(page_kind in ("text", "mixed", "image_only", "blank"), "invalid page kind")
        for name in ("width_pt", "height_pt"):
            require(type(page[name]) in (int, float) and math.isfinite(page[name]) and page[name] > 0,
                    "invalid page geometry")
        page_info.append({k: page[k] for k in ("page_number", "width_pt", "height_pt", "page_kind")})
        source_blocks = page["blocks"]
        if page_kind == "blank":
            require(not source_blocks, "blank page has blocks")
            blocks.append(Block(f"b{len(blocks)+1:04d}", number, None, "unknown", "", None, ["blank_page", "partial"]))
            extensions.append({})
            continue
        require(bool(source_blocks), "nonblank page has no blocks")
        orders = [b["order"] for b in source_blocks]
        require(all(type(o) is int and o > 0 for o in orders) and len(set(orders)) == len(orders), "invalid block order")
        for b in sorted(source_blocks, key=lambda x: x["order"]):
            source_id = b["id"]
            require(isinstance(source_id, str) and source_id not in ids, "duplicate or invalid source block ID")
            ids.add(source_id)
            btype = b["type"]
            require(btype in BLOCK_TYPES or btype in _TYPES, "unknown block type")
            require(isinstance(b["text"], str), "source text must be string")
            require(bool(b["text"].strip() or b.get("visual_description", "").strip()), "empty block")
            block = Block(f"b{len(blocks)+1:04d}", number, bbox(b["bbox"]),
                          _TYPES.get(btype, btype), b["text"], None, ["partial"])
            blocks.append(block)
            extra = {"source_block_id": source_id, "source_block_type": btype, "order": b["order"]}
            # Preserve richer source evidence but keep it OUT of literal text.
            for k in ("lines", "table", "visual_description", "evidence_roles"):
                if k in b:
                    extra[k] = deepcopy(b[k])
            extensions.append(extra)
    if classify_signatures:
        signature.apply(blocks)
    result = build_contract(blocks, engine="model-json", raw=source.read_bytes(), path=source.name,
                            pages=total, threshold=threshold, created_at=created_at)
    result["source"]["kind"] = info["kind"]
    result["coordinate_system"] = _COORD
    result["page_info"] = page_info
    for block, extra in zip(result["blocks"], extensions):
        block.update(extra)
    errors = validate(result)
    require(not errors, "invalid original contract: " + "; ".join(errors))
    return result
