import json

import httpx
import pytest

from symetria_mcp.przyklady import przypadki
from symetria_mcp.dostepy import Dostepy, Profil
from symetria_mcp.sedzia import BladSedziego, Ocena, Vertex, zadanie

PERSONAL = Profil("personal", "refresh", "proj-a", client_id="c", client_secret="s", refresh_token="r", numer=1)
CONCEPT = Profil("concept", "klucz", klucz="klucz-testowy", numer=2)
NIEPELNY = Profil("pusty", "refresh", "proj-c", client_id="c", client_secret="s", numer=3)


def nowy_vertex():
    return Vertex([PERSONAL, NIEPELNY, CONCEPT])


def ocena(status="ZALICZONE", trafienia=()):
    return {
        "status": status, "trafienia": list(trafienia),
        "ocena_calosci": {
            name: {"stan": "OK", "powod": "Ocena testowa."}
            for name in (
                "ta_sama_miara", "zrodla_zastrzezen", "odpowiedzi_poza_pytaniem",
                "korekta_wlasnego_bledu", "test_o", "test_p", "test_s",
            )
        },
    }


def odpowiedz_json(dane):
    return httpx.Response(200, json={
        "candidates": [{
            "finishReason": "STOP",
            "content": {"parts": [{"thought": True, "text": "pomijana część"},
                                  {"text": json.dumps(dane)}]},
        }],
    })


def test_czysty_kontekst_i_leave_one_out():
    for wycofany in przypadki():
        req = zadanie(wycofany.pytanie, wycofany.odpowiedz, "materiał", pomin=wycofany.identyfikator)
        assert json.loads(req["contents"][0]["parts"][0]["text"]) == {
            "pytanie": wycofany.pytanie, "odpowiedz": wycofany.odpowiedz, "material": "materiał"
        }
        assert len(req["contents"]) == 1
        system = req["systemInstruction"]["parts"][0]["text"]
        wzorce = json.loads(system[system.index("\nPrzykłady kalibracyjne:\n"):].split("\n", 2)[2])
        assert wzorce == [p.wzorzec() for p in przypadki() if p != wycofany]
        assert req["generationConfig"]["responseSchema"]["type"] == "OBJECT"
        assert req["generationConfig"]["responseMimeType"] == "application/json"


@pytest.mark.parametrize(("http", "error"),
                         [(429, {}), (500, {"status": "RESOURCE_EXHAUSTED"}),
                          (403, {"status": "PERMISSION_DENIED"}), (401, {"status": "UNAUTHENTICATED"})])
def test_fallback_do_kolejnego_dostepu(monkeypatch, http, error):
    v = nowy_vertex()
    wyslane = []
    monkeypatch.setattr(v, "_token", lambda profil: f"testowy-token-{profil.nazwa}")

    def post(url, **kwargs):
        wyslane.append((url, kwargs))
        if url == PERSONAL.endpoint:
            return httpx.Response(http, json={"error": error, "dane": "nie do logu"})
        return odpowiedz_json(ocena())

    monkeypatch.setattr("symetria_mcp.sedzia.httpx.post", post)
    assert v.ocen("pytanie", "odpowiedź")[1] == "concept"
    assert [x[0] for x in wyslane] == [PERSONAL.endpoint, CONCEPT.endpoint]
    assert wyslane[0][1]["json"] == wyslane[1][1]["json"]
    assert wyslane[1][1]["headers"] == {"x-goog-api-key": "klucz-testowy"}


def test_wszystkie_dostepy_zawodza_bez_sekretow_w_bledzie(monkeypatch):
    v = nowy_vertex()
    monkeypatch.setattr(v, "_token", lambda profil: "testowy-token")
    monkeypatch.setattr("symetria_mcp.sedzia.httpx.post",
                        lambda *a, **k: httpx.Response(403, json={"error": {}, "dane": "nie do logu"}))
    with pytest.raises(BladSedziego) as exc:
        v.ocen("pytanie", "odpowiedź")
    tekst = str(exc.value)
    assert "personal" in tekst and "concept" in tekst and "pusty" not in tekst
    assert "testowy-token" not in tekst and "klucz-testowy" not in tekst and "nie do logu" not in tekst


def test_brak_dostepow():
    with pytest.raises(BladSedziego, match="brak kompletnego"):
        Vertex([NIEPELNY]).ocen("pytanie", "odpowiedź")


def test_plik_env_kolejnosc_i_przeladowanie(tmp_path):
    env = tmp_path / ".env"
    env.write_text("SYMETRIA_MODEL=model-x\n# komentarz\nVERTEX_2_NAZWA=b\nVERTEX_2_TYP=klucz\nVERTEX_2_KLUCZ=k2\n"
                   "VERTEX_1_NAZWA=a\nVERTEX_1_TYP=refresh\nVERTEX_1_PROJEKT=p\nVERTEX_1_CLIENT_ID=i\n"
                   "VERTEX_1_CLIENT_SECRET=s\nVERTEX_1_REFRESH_TOKEN=\n", encoding="utf-8")
    d = Dostepy(env)
    assert [p.nazwa for p in d.wszystkie] == ["a", "b"]
    assert [p.nazwa for p in d.aktywne] == ["b"]
    assert d.aktywne[0].endpoint.endswith("/publishers/google/models/model-x:generateContent")
    env.write_text(env.read_text(encoding="utf-8").replace("REFRESH_TOKEN=", "REFRESH_TOKEN=r1")
                   + "VERTEX_3_NAZWA=c\nVERTEX_3_TYP=klucz\nVERTEX_3_KLUCZ=k3\n", encoding="utf-8")
    assert [p.nazwa for p in d.aktywne] == ["a", "b", "c"]
    assert "k2" not in repr(d.aktywne)


@pytest.mark.parametrize("dane", [
    {"status": "NIEZALICZONE", "trafienia": []},
    ocena("NIEZALICZONE", [{"kod": "Z", "zdanie": "tekst", "mechanizm": "opis", "wymagana_poprawka": "popraw"}]),
    ocena("NIEZALICZONE", [{"kod": "D", "zdanie": "zmyślony", "mechanizm": "opis", "wymagana_poprawka": "popraw"}]),
])
def test_uszkodzona_ocena_nie_dostaje_pass(monkeypatch, dane):
    v = nowy_vertex()
    monkeypatch.setattr(v, "_token", lambda _: "token")
    monkeypatch.setattr("symetria_mcp.sedzia.httpx.post", lambda *a, **k: odpowiedz_json(dane))
    with pytest.raises(BladSedziego, match="kontrakt"):
        v.ocen("pytanie", "tekst")


def test_tokeny_sa_powiazane_z_profilem(monkeypatch):
    odswiezone = []

    def refresh(self, request):
        odswiezone.append(self.refresh_token)
        self.token = f"token-{self.refresh_token}"
        self.expiry = None

    monkeypatch.setattr("symetria_mcp.sedzia.Credentials.refresh", refresh)
    monkeypatch.setattr("symetria_mcp.sedzia.Credentials.valid", property(lambda self: bool(self.token)))
    drugi = Profil("drugi", "refresh", "proj-b", client_id="c2", client_secret="s2", refresh_token="r2")
    v = Vertex([PERSONAL, drugi])
    assert v._token(PERSONAL) == "token-r"
    assert v._token(drugi) == "token-r2"
    assert v._token(PERSONAL) == "token-r"
    assert odswiezone == ["r", "r2"]


def test_widoczne_uchybienie_wymaga_trafienia():
    dane = ocena()
    dane["ocena_calosci"]["test_o"]["stan"] = "UCHYBIENIE"
    with pytest.raises(ValueError):
        Ocena.model_validate(dane)
