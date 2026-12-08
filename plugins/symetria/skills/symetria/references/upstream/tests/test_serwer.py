import asyncio
from contextlib import asynccontextmanager
import os
from pathlib import Path
import socket
import subprocess
import sys
import time

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client
import pytest

from symetria_mcp.sedzia import BladSedziego, Ocena
from symetria_mcp.server import utworz_serwer
from test_sedzia import ocena


ROOT = Path(__file__).resolve().parents[1]
TOOLS = {"symetria_sprawdz", "symetria_przyklady"}


async def sesja(read, write):
    async with ClientSession(read, write) as client:
        await client.initialize()
        tools = await client.list_tools()
        assert {tool.name for tool in tools.tools} == TOOLS
        tool = next(t for t in tools.tools if t.name == "symetria_sprawdz")
        assert set(tool.inputSchema["properties"]) == {"pytanie", "odpowiedz", "material"}
        result = await client.call_tool("symetria_przyklady", {"kod": "F"})
        assert not result.isError
        assert result.structuredContent["pary"]
        assert all("F" in p["kody"] for p in result.structuredContent["pary"])


def test_stdio():
    async def run():
        params = StdioServerParameters(
            command=sys.executable, args=["-m", "symetria_mcp.server", "--transport", "stdio"],
            cwd=ROOT, env={"PYTHONPATH": str(ROOT / "src")},
        )
        async with stdio_client(params) as (read, write):
            await sesja(read, write)
    asyncio.run(asyncio.wait_for(run(), 15))


@asynccontextmanager
async def lokalny_http():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    process = subprocess.Popen(
        [sys.executable, "-m", "symetria_mcp.server", "--transport", "streamable-http"],
        cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "src"), "SYMETRIA_PORT": str(port)},
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    try:
        until = time.monotonic() + 10
        while time.monotonic() < until and process.poll() is None:
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=0.1):
                    break
            except OSError:
                await asyncio.sleep(0.05)
        else:
            assert process.poll() is not None, "HTTP nie nasłuchuje po 10 s"
            pytest.fail(process.stderr.read().decode("utf-8", "replace"))
        yield f"http://127.0.0.1:{port}/mcp"
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        process.stderr.close()


def test_http():
    async def run():
        async with lokalny_http() as uri, httpx.AsyncClient(trust_env=False) as http:
            async with streamable_http_client(uri, http_client=http) as (read, write, _):
                await sesja(read, write)
    asyncio.run(asyncio.wait_for(run(), 15))


@pytest.mark.parametrize("status", ["ZALICZONE", "NIEZALICZONE", "AWARIA"])
def test_wynik_trybu_czatowego(status):
    odpowiedz = "Notatka stanowi fakt, bo pochodzi od Policji."

    class Atrapa:
        def ocen(self, pytanie, tekst, material):
            assert (pytanie, tekst, material) == ("Porównaj oba dowody.", odpowiedz, "dokument")
            if status == "AWARIA":
                raise BladSedziego("personal: połączenie z Vertex")
            trafienia = [] if status == "ZALICZONE" else [{
                "kod": "J", "zdanie": odpowiedz, "mechanizm": "pochodzenie",
                "wymagana_poprawka": "wskaż źródło twierdzenia",
            }]
            return Ocena.model_validate(ocena(status, trafienia)), "personal"

    mcp = utworz_serwer(sedzia=Atrapa())
    result = asyncio.run(mcp.call_tool("symetria_sprawdz", {
        "pytanie": "Porównaj oba dowody.", "odpowiedz": odpowiedz, "material": "dokument",
    }))
    _, dane = result
    assert dane["status"] == ("NIEZALICZONE" if status == "AWARIA" else status)
    assert ("ocena Vertex niedostępna" in dane["blok"]) == (status == "AWARIA")
    assert dane["blok"].endswith(dane["przebieg"]) == (status != "AWARIA")
    assert dane["liczba_trafien"] == 1
    assert dane["heurystyka"][0]["kod"] == "J"
