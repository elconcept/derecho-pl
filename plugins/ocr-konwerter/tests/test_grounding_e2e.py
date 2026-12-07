"""Deterministic E2E from actual image-only PDF to published contract to Node verifier.

Uses the existing synthetic scan fixture and its independently known drawing
coordinates/text as recorded MODEL input. No external OCR, live model calls,
private documents, credentials, or Google Drive writes. This is the entire
deterministic pipeline, not a behavioral evaluation of an LLM or the host.
"""
import json
import subprocess
import sys
import unittest
import tempfile
import zipfile
from pathlib import Path

import pymupdf as fitz
import jsonschema
from pdf_fixtures import FONT_PATH, POLISH, make_scan_pdf, rendered_pixels, sha
from test_content_bundle import bind, bundle, check_signatures
from test_pdf_pipeline import plan_for_new_layer, scan_layer_lines

PLUGIN = Path(__file__).resolve().parents[1]
SCRIPTS = PLUGIN / "skills/ocr-konwerter/scripts"
REPO = PLUGIN.parents[1]
sys.path.insert(0, str(SCRIPTS))
import pdf_pipeline
import grounding_bridge
import contract
import routing_gate

GROUNDING = REPO / "plugins/fundament-weryfikacyjny/skills/citation-grounding/scripts/ground-citations.mjs"


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


class ScanGroundingE2E(unittest.TestCase):
    def test_scan_to_sealed_bundle_and_original_citation_verifier(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source = root / "synthetic.pdf"
            make_scan_pdf(source, hidden=False, native_heading=False)
            raw = source.read_bytes()
            digest = sha(raw)
            with fitz.open(source) as pdf:
                self.assertEqual(pdf.page_count, 1)
                self.assertFalse(pdf[0].get_text("text").strip())
                self.assertTrue(pdf[0].get_images())
                width, height = pdf[0].rect.width, pdf[0].rect.height
                before = rendered_pixels(pdf)
            route = routing_gate.check(str(source))
            self.assertEqual(route["coverage"], {"unit": "pages", "total": 1, "usable": 0})
            self.assertEqual(route["route"]["rung"], routing_gate.RUNG_OCR)
            work = root / "work"
            inventory = pdf_pipeline.prepare(source, work)
            self.assertEqual(inventory["page_count"], 1)
            self.assertEqual(inventory["input_sha256"], digest)
            self.assertTrue(Path(inventory["pages"][0]["render"]).is_file())

            # The known text and geometry are the reproducible recorded MODEL
            # response. They are NOT extracted from the candidate PDF.
            lines = scan_layer_lines()
            plan = plan_for_new_layer(source, lines)
            blocks = []
            for n, line in enumerate(lines, 1):
                x0, y0, x1, y1 = line["bbox"]
                box = [x0 / width, y0 / height, x1 / width, y1 / height]
                blocks.append({"id": f"p001-b{n:03}", "order": n,
                               "type": "paragraph", "text": line["text"], "bbox": box})
            document = {"source": {"filename": source.name, "kind": "pdf", "page_count": 1},
                        "coordinate_system": "normalized-displayed-cropbox-top-left-xyxy",
                        "pages": [{"page_number": 1, "width_pt": width, "height_pt": height,
                                   "page_kind": "image_only", "blocks": blocks}]}
            review = {"source_sha256": digest, "signature_report": check_signatures.check(source),
                      "complete": True, "unresolved_questions": [],
                      "page_checks": [{"page": 1, "image_reviewed": True,
                                       "transcription_verified": True, "geometry_verified": True}],
                      "blocks": {b["id"]: {"status": "verified", "md_action": "include"} for b in blocks}}
            bind(document, review, plan)
            paths = {}
            for name, value in (("document", document), ("review", review), ("plan", plan)):
                paths[name] = work / (name + ".json")
                write_json(paths[name], value)
            searchable = work / "searchable.pdf"
            report = pdf_pipeline.build(source, plan, searchable, font_path=FONT_PATH)
            self.assertTrue(report["ok"])
            with fitz.open(searchable) as pdf:
                self.assertEqual(rendered_pixels(pdf), before)
                self.assertIn("304", pdf[0].get_text("text"))
                self.assertIn("112", pdf[0].get_text("text"))
            target = root / "bundle"
            inventory_path = work / "inventory.json"
            bundle.stage(source, source, searchable, paths["document"], paths["review"],
                         paths["plan"], target, inventory_path)
            archive_path = root / "bundle.zip"
            bundle.seal(target, source, source, paths["document"], paths["review"],
                        paths["plan"], archive_path, inventory_path)
            self.assertEqual(source.read_bytes(), raw)
            with zipfile.ZipFile(archive_path) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(set(z.namelist()), {"synthetic_searchable.pdf", "synthetic.md",
                                                     "synthetic.json", "LOG.md", "raw/synthetic.pdf"})
                self.assertEqual(z.read("raw/synthetic.pdf"), raw)
                public = json.loads(z.read("synthetic.json"))
                md = z.read("synthetic.md").decode("utf-8")
                self.assertTrue(md.startswith("==< synthetic.pdf (Page 1/1) >==\n\n"))
                self.assertIn(POLISH, md)
                self.assertEqual(z.read("synthetic_searchable.pdf"), searchable.read_bytes())

            # Validate precisely the exported JSON, not an independently built
            # substitute. Preserve the original bridge and JS consumer.
            jsonschema.Draft7Validator(contract.load_schema()).validate(public)
            self.assertEqual(contract.validate(public), [])
            self.assertEqual(public["contract_version"], "1.2.0")
            self.assertEqual(public["doc_id"], digest)
            self.assertEqual(public["source"]["pages"], 1)
            self.assertEqual([b["text"] for b in public["blocks"]], [x["text"] for x in lines])
            self.assertTrue(all(b["confidence"] is None for b in public["blocks"]))
            task = grounding_bridge.build_task(public, [POLISH])
            self.assertEqual(task["summary"]["gate_passed"], 1)
            anchor = task["items"][0]["anchor_resolved"]
            self.assertEqual(anchor["page"], 1)
            block = next(b for b in public["blocks"] if b["id"] == anchor["block_id"])
            self.assertEqual(anchor["bbox"], block["bbox"])
            start, end = anchor["span"]
            self.assertEqual(block["text"][start:end], POLISH)
            task_path = work / "citation-task.json"
            write_json(task_path, task)
            proc = subprocess.run(["node", str(GROUNDING), str(task_path)],
                                  capture_output=True, text=True, check=True)
            result = json.loads(proc.stdout)
            self.assertFalse(result["blokada"])
            self.assertEqual(result["summary"]["zweryfikowane"], 1)
            self.assertEqual(result["results"][0]["status"], "ZWERYFIKOWANY")

            missing = "Nieistniejacy wynik nie ma zadnego zrodla"
            task = grounding_bridge.build_task(public, [missing])
            self.assertEqual(task["summary"]["gate_passed"], 0)
            self.assertIsNone(task["items"][0]["anchor_resolved"])
            write_json(task_path, task)
            proc = subprocess.run(["node", str(GROUNDING), str(task_path)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 1, proc.stderr)
            result = json.loads(proc.stdout)
            self.assertTrue(result["blokada"])
            self.assertEqual(result["summary"]["total"], 1)


if __name__ == "__main__":
    unittest.main()
