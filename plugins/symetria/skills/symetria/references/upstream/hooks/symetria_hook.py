#!/usr/bin/env python3
"""Lokalne adaptery zdarzeń kończących odpowiedź."""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from symetria_mcp.core import sprawdz


POMIJANE = {"dowody", "oswiadczenia", "akta", "pisma", "opracowania", "_robocze"}


def pomin_sciezke(sciezka: str) -> bool:
    try:
        path = Path(sciezka)
        return any(
            folder.casefold() in POMIJANE
            for candidate in (path, path.resolve())
            for folder in candidate.parts
        )
    except (OSError, RuntimeError, TypeError, ValueError):
        return False


def ostatnia_wypowiedz(zapis: str) -> tuple[str, str]:
    """Odczytaj bieżącą turę z lokalnego JSONL, gdy klient pominął pole Stop."""
    if not zapis:
        return "", ""
    try:
        with Path(zapis).open("rb") as stream:
            size = stream.seek(0, 2)
            offset = max(0, size - 512_000)
            stream.seek(offset)
            if offset:
                stream.readline()
            lines = stream.read().decode("utf-8", "replace").splitlines()
    except (OSError, TypeError, ValueError):
        return "", ""
    answer = ""
    for line in reversed(lines):
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if not isinstance(row, dict):
            continue
        msg = row.get("message") or row.get("payload") or {}
        if not isinstance(msg, dict):
            continue
        role = msg.get("role")
        if msg.get("type") == "user_message":
            return answer, msg.get("message", "") if isinstance(msg.get("message"), str) else ""
        if role not in {"user", "assistant"}:
            continue
        content = msg.get("content", "")
        if isinstance(content, list):
            content = "\n".join(
                p["text"] for p in content if isinstance(p, dict)
                and p.get("type") in {"text", "input_text", "output_text"} and isinstance(p.get("text"), str)
            )
        if not isinstance(content, str) or not content.strip():
            continue
        if role == "user":
            return answer, content
        if not answer and msg.get("phase") not in {"commentary", "analysis"}:
            answer = content
    return answer, ""


def decyzja(event: dict) -> dict:
    if event.get("hook_event_name") != "Stop" or event.get("stop_hook_active"):
        return {}
    if any(pomin_sciezke(path) for path in (event.get("cwd"), event.get("file_path")) if isinstance(path, str)):
        return {}
    tool = event.get("tool_input")
    if isinstance(tool, dict) and any(
        pomin_sciezke(tool[key]) for key in ("path", "file_path") if isinstance(tool.get(key), str)
    ):
        return {}
    ostatnia = event.get("last_assistant_message")
    pytanie = event.get("prompt")
    if not isinstance(pytanie, str) or not isinstance(ostatnia, str) or not ostatnia.strip():
        odpowiedz_z_zapisu, pytanie_z_zapisu = ostatnia_wypowiedz(event.get("transcript_path"))
        if not isinstance(pytanie, str):
            pytanie = pytanie_z_zapisu
        if not isinstance(ostatnia, str) or not ostatnia.strip():
            ostatnia = odpowiedz_z_zapisu
    trafienia = sprawdz(ostatnia, pytanie)
    if not trafienia:
        return {}
    lista = "\n".join(
        f"- [{trafienie.kod}] {trafienie.mechanizm} Fragment: {trafienie.zdanie[:280]}"
        for trafienie in trafienia[:6]
    )
    return {
        "decision": "block",
        "reason": (
            "Heurystyka symetrii zgłosiła fragmenty do sprawdzenia. Porównaj je z pytaniem "
            "i materiałem, popraw uzasadnione uchybienia w odpowiedzi i zachowaj tekst źródłowy.\n"
            + lista
        ),
    }


def sygnaly(event: dict) -> dict:
    """Wynik obserwatora bez fragmentów odpowiedzi i bez rozstrzygania prawa."""
    odpowiedz = event.get("last_assistant_message")
    pytanie = event.get("prompt")
    sciezka = event.get("cwd")
    if (not isinstance(odpowiedz, str) or not odpowiedz.strip()
            or isinstance(sciezka, str) and pomin_sciezke(sciezka)):
        return {"status": "NOT_CHECKED", "count": 0, "codes": []}
    trafienia = sprawdz(odpowiedz, pytanie if isinstance(pytanie, str) else "")
    return {
        "status": "FLAGGED" if trafienia else "NO_HEURISTIC_FLAGS",
        "count": len(trafienia),
        "codes": sorted({t.kod for t in trafienia}),
    }


def zapisz_obserwacje(wynik: dict) -> None:
    """Jeden nadpisywany raport bez treści, poza plikami śledzonymi w Git."""
    root = Path(__file__).resolve().parents[3]
    archive = root / ".archive"
    target = archive / "symetria"
    if archive.is_symlink() or target.is_symlink():
        return
    target.mkdir(mode=0o700, parents=True, exist_ok=True)
    file = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target, delete=False) as out:
            file = Path(out.name)
            json.dump(wynik, out, ensure_ascii=False)
            out.write("\n")
        os.replace(file, target / "windsurf-last.json")
    finally:
        if file:
            file.unlink(missing_ok=True)


def obsluz(event: dict) -> dict:
    kind = event.get("hook_event_name")
    if kind == "AfterAgent" and isinstance(event.get("prompt_response"), str):
        result = decyzja({
            "hook_event_name": "Stop",
            "cwd": event.get("cwd"),
            "prompt": event.get("prompt", ""),
            "last_assistant_message": event["prompt_response"],
            "stop_hook_active": event.get("stop_hook_active", False),
        })
        if result.get("decision") == "block":
            return {"decision": "deny", "reason": result["reason"],
                    "systemMessage": "Symetria: heurystyka poprosiła o korektę."}
        return {}
    if kind == "SymetriaAudit":
        return sygnaly(event)
    if event.get("agent_action_name") == "post_cascade_response":
        info = event.get("tool_info")
        text = info.get("response") if isinstance(info, dict) else None
        wynik = sygnaly({"last_assistant_message": text, "cwd": event.get("cwd")})
        zapisz_obserwacje(wynik)
        return {}
    return decyzja(event)


def main() -> None:
    try:
        event = json.load(sys.stdin)
        wynik = obsluz(event) if isinstance(event, dict) else {}
    except (ValueError, TypeError, OSError):
        wynik = {}
    print(json.dumps(wynik, ensure_ascii=False))


if __name__ == "__main__":
    main()
