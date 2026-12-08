"""Jednorazowe logowanie OAuth desktop dla wpisu VERTEX_<n> typu refresh.

Bierze CLIENT_ID i CLIENT_SECRET z pliku .env serwera, otwiera przeglądarkę
i wpisuje uzyskany REFRESH_TOKEN do tego samego wpisu w .env.
Przykład (w MCP/symetria): uv run symetria-zaloguj concept
"""
import argparse
import re
from google_auth_oauthlib.flow import InstalledAppFlow

from .dostepy import Dostepy
from .sedzia import ZAKRES


def main() -> None:
    dostepy = Dostepy()
    wpisy = {p.nazwa: p for p in dostepy.wszystkie if p.typ == "refresh"}
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("profil", choices=sorted(wpisy))
    args = parser.parse_args()
    profil = wpisy[args.profil]
    if not (profil.client_id and profil.client_secret):
        parser.error(f"Wpis {profil.nazwa} nie ma CLIENT_ID albo CLIENT_SECRET.")
    konfig = {"installed": {
        "client_id": profil.client_id, "client_secret": profil.client_secret,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": ["http://localhost"],
    }}
    try:
        flow = InstalledAppFlow.from_client_config(konfig, scopes=list(ZAKRES))
        credentials = flow.run_local_server(
            host="127.0.0.1", port=0, access_type="offline", prompt="consent",
            authorization_prompt_message=None,
            success_message="Autoryzacja zakończona. Możesz zamknąć tę kartę.",
        )
    except Exception:
        parser.exit(1, f"Logowanie nie powiodło się dla wpisu {profil.nazwa}.\n")
    if not credentials.refresh_token:
        parser.exit(1, "Google nie zwrócił tokenu odświeżania.\n")
    klucz = f"VERTEX_{profil.numer}_REFRESH_TOKEN"
    tekst = dostepy.path.read_text(encoding="utf-8")
    linia = f"{klucz}={credentials.refresh_token}"
    wzor = re.compile(rf"^{klucz}=.*$", re.M)
    tekst = wzor.sub(lambda _: linia, tekst) if wzor.search(tekst) else tekst.rstrip("\n") + "\n" + linia + "\n"
    dostepy.path.write_text(tekst, encoding="utf-8")
    print(f"Zapisano REFRESH_TOKEN wpisu {profil.nazwa} w {dostepy.path}.")


if __name__ == "__main__":
    main()
