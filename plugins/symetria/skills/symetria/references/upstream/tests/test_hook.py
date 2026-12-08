import json
from pathlib import Path
import subprocess
import sys

import pytest


SCRIPT = Path(__file__).resolve().parents[1] / "hooks/symetria_hook.py"
BAD = "Notatka stanowi fakt, bo pochodzi od Policji."


def uruchom(event):
    process = subprocess.run(
        [sys.executable, "-I", str(SCRIPT)], input=json.dumps(event), text=True, capture_output=True,
        check=True, timeout=5,
    )
    assert process.stderr == ""
    return json.loads(process.stdout)


@pytest.mark.parametrize("platforma", [
    {"session_id": "claude"}, {"session_id": "codex", "turn_id": "1"},
])
def test_stop(platforma):
    event = {**platforma, "hook_event_name": "Stop", "last_assistant_message": BAD}
    assert uruchom(event)["decision"] == "block"
    assert uruchom({**event, "stop_hook_active": True}) == {}


@pytest.mark.parametrize("folder", ["dowody", "OSWIADCZENIA", "akta", "pisma", "opracowania", "_robocze"])
def test_pomin_zapis(folder):
    event = {"hook_event_name": "Stop", "last_assistant_message": BAD,
             "cwd": "/repo/teczki-sprawy/sprawa"}
    assert uruchom({**event, "tool_input": {"file_path": f"/repo/{folder}/tresc.md"}}) == {}
    assert uruchom({**event, "cwd": f"/repo/{folder}/podkatalog"}) == {}


def test_sprawdz_pytanie_z_transkryptu(tmp_path):
    path = tmp_path / "transcript.jsonl"
    question = "Jakie są konsekwencje niepodpisania protokołu, gdy brak dotyczy obu egzemplarzy?"
    for event in (
        {"message": {"role": "user", "content": question}},
        {"payload": {"type": "user_message", "message": question}},
    ):
        path.write_text(json.dumps(event) + "\n", encoding="utf-8")
        assert uruchom({
            "hook_event_name": "Stop", "transcript_path": str(path),
            "last_assistant_message": "Brak podpisu nie przesądza, że zatrzymanie było bezprawne.",
        })["decision"] == "block"


def test_nie_sprawdzaj_tekstu_z_poprzedniej_tury(tmp_path):
    path = tmp_path / "transcript.jsonl"
    rows = [{"message": {"role": "assistant", "content": BAD}},
            {"message": {"role": "user", "content": "Nowe zadanie."}}]
    path.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
    assert uruchom({"hook_event_name": "Stop", "transcript_path": str(path)}) == {}


def test_gemini_after_agent():
    event = {"hook_event_name": "AfterAgent", "prompt": "Oceń notatkę.",
             "prompt_response": BAD}
    assert uruchom(event)["decision"] == "deny"
    assert uruchom({**event, "stop_hook_active": True}) == {}
    assert uruchom({**event, "prompt_response": ""}) == {}


def test_obserwator_nie_oddaje_tresci():
    wynik = uruchom({"hook_event_name": "SymetriaAudit", "last_assistant_message": BAD})
    assert wynik["status"] == "FLAGGED"
    assert wynik["count"] > 0
    assert wynik["codes"]
    assert BAD not in json.dumps(wynik, ensure_ascii=False)
    assert uruchom({"hook_event_name": "SymetriaAudit", "last_assistant_message": BAD,
                    "cwd": "/repo/dowody/example"})["status"] == "NOT_CHECKED"
