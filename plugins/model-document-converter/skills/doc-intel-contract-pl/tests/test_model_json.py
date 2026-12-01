"""R01-R07: MODEL is the only recognizer; original grounding remains operational."""
import hashlib
import json
from pathlib import Path
import sys
import subprocess
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from adapters.model_json import build_document_contract
import contract as C
import grounding_bridge as GB
import split_packet as SP


def capture(name="source.pdf"):
    def b(i, text, typ="paragraph", **extra):
        return dict(id=f"p001-b{i:03d}", order=i, type=typ, bbox=[0.1, 0.1*i, 0.9, 0.1*i+0.07], text=text, **extra)
    return {"source": {"filename": name, "kind": "pdf", "page_count": 2},
            "coordinate_system": "normalized-displayed-cropbox-top-left-xyxy",
            "pages": [{"page_number": 1, "page_kind": "text", "width_pt": 595, "height_pt": 842,
                       "blocks": [b(1, "II\u2011CSK 118/24"), b(2, "prawa mate\u00adrialnego"),
                                  b(3, "PESEL 44051401458, Jan Testowy"),
                                  b(4, "", "signature_field", visual_description="Pole podpisu: puste"),
                                  b(5, "POSTANOWIENIE"), b(6, "POSTANOWIENIE")]},
                      {"page_number": 2, "page_kind": "blank", "width_pt": 595, "height_pt": 842, "blocks": []}]}


def source(tmp_path):
    import pymupdf
    p = tmp_path / "source.pdf"
    with pymupdf.open() as pdf:
        pg = pdf.new_page(width=595, height=842)
        for b in capture()["pages"][0]["blocks"]:
            if b["text"]:
                pg.insert_text((60, b["bbox"][1]*842+14), b["text"].replace("\u2011", "-"))
        pdf.new_page(width=595, height=842)
        pdf.save(p)
    return p


def test_original_contract_and_no_mask(tmp_path):
    p = source(tmp_path)
    data = build_document_contract(capture(), p)
    assert C.validate(data) == []
    assert data["contract_version"] == "1.2.0"
    assert data["doc_id"] == hashlib.sha256(p.read_bytes()).hexdigest()
    assert data["source"]["pages"] == 2
    assert "redaction_candidates" not in data
    assert data["blocks"][2]["text"] == "PESEL 44051401458, Jan Testowy"
    assert data["blocks"][3]["block_type"] == "signature"
    assert data["blocks"][3]["visual_description"] == "Pole podpisu: puste"
    assert not data["gating"]["auto_approved"]
    assert len(data["gating"]["review_required"]) == len(data["blocks"])
    assert data["blocks"][-1]["flags"] == ["blank_page", "partial"]


def test_original_bridge_normalization_and_ambiguity(tmp_path):
    data = build_document_contract(capture(), source(tmp_path))
    res = GB.build_task(data, ["II-CSK 118/24", "prawa materialnego", "POSTANOWIENIE", "Pole podpisu: puste", "brak tekstu"])
    first, second, multiple, observed, absent = res["items"]
    assert first["anchor_resolved"]["block_id"] == "b0001"
    assert first["anchor_resolved"]["page"] == 1
    assert second["anchor_resolved"]["span"] is not None
    assert res["summary"]["gate_passed"] == 2
    assert multiple["anchor_resolved"] is None and "wieloznaczny" in multiple["flags"]
    assert observed["anchor_resolved"] is None and absent["anchor_resolved"] is None


@pytest.mark.parametrize("mutation", ["missing_page", "duplicate_id", "bad_bbox", "empty_page", "bad_filename"])
def test_bad_model_capture_fails_closed(tmp_path, mutation):
    d = capture()
    if mutation == "missing_page": d["pages"].pop()
    elif mutation == "duplicate_id": d["pages"][0]["blocks"][1]["id"] = d["pages"][0]["blocks"][0]["id"]
    elif mutation == "bad_bbox": d["pages"][0]["blocks"][0]["bbox"] = [0, 0, 2, 1]
    elif mutation == "empty_page": d["pages"][0]["blocks"] = []
    elif mutation == "bad_filename": d["source"]["filename"] = "different.pdf"
    with pytest.raises(ValueError):
        build_document_contract(d, source(tmp_path))


def test_cli_and_packet_bind_source(tmp_path):
    p = source(tmp_path)
    capture_path = tmp_path / "document.json"
    capture_path.write_text(json.dumps(capture()), encoding="utf-8")
    proc = subprocess.run([sys.executable, str(ROOT/"scripts/normalize.py"), "--engine", "model-json", "--source", str(p), str(capture_path)], capture_output=True, check=True)
    contract_path = tmp_path / "contract.json"
    contract_path.write_bytes(proc.stdout)
    pages, meta = SP.pages_from_pdf(str(p), str(contract_path))
    assert [page["number"] for page in pages] == [1, 2]
    assert pages[1]["image"] is False and meta["total_pages"] == 2
    changed = tmp_path / "other.pdf"
    changed.write_bytes(p.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="zwiazany"):
        SP.pages_from_pdf(str(changed), str(contract_path))


def test_model_timestamp_stable_on_seal(tmp_path):
    p = source(tmp_path)
    first = build_document_contract(capture(), p)
    assert first == build_document_contract(capture(), p, created_at=first["meta"]["created_at"])
