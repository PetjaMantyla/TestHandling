#!/usr/bin/env python3
"""Testikirja: käsin ajettavien testien läpikäynti selaimessa.

Lukee projektien TESTIT.md- ja tests.md-tiedostot (muoto: FORMAT_FI.md), näyttää
ne puhelimelle sopivana listana ja kirjoittaa rastit ja päivätyt huomiot
takaisin samaan tiedostoon.

    python3 testikirja.py palvele [--juuri ~/code] [--portti 8765]
    python3 testikirja.py tarkista TIEDOSTO...

Pelkkä standardikirjasto, ei riippuvuuksia.
"""

import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import tempfile
import textwrap
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

TIEDOSTONIMET = {"testit.md", "tests.md"}
# Käyttöliittymän kielet: static/lang/<koodi>.json. Uusi kieli = uusi tiedosto.
RE_KIELIKOODI = re.compile(r"^[a-z]{2,3}(-[A-Za-z0-9]{2,8})?$")
OHITETTAVAT = {".git", "node_modules", ".pio", "build", "dist", ".venv", "venv",
               "__pycache__", ".cache", ".next", "target"}
HAKUSYVYYS = 5
RIVIN_LEVEYS = 78

RE_OTSIKKO = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
RE_LISTA = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(\[([ xX])\]\s+)?(.*)$")
RE_LIHAVOITU = re.compile(r"^\*\*(.+?)\*\*\s*(.*)$", re.S)
RE_MERKINTA = re.compile(r"^\[([^\]]+)\]\s*(.*)$", re.S)
# *25.11.2026: teksti* — saa jatkua riveille ja sisältää **lihavointia**.
# Loppu on yksittäinen *, jota ei seuraa toinen * eikä sana.
RE_HUOMIO = re.compile(
    r"(?<![*\\])\*(\d{1,2}\.\d{1,2}\.\d{4}):\s*(.*?)(?<![*\\])\*(?!\*)(?=\s|$)", re.S)
RE_HUOMIO_VAARA_PVM = re.compile(r"(?<!\*)\*(\d{4}-\d{2}-\d{2}):")
# Vaakaviiva (---, ***, ___) erottaa osioita; se ei ole taustaa.
RE_VAAKAVIIVA = re.compile(r"^ {0,3}([-*_])( *\1){2,} *$")
# Osion nimetyt kappaleet: **Miksi:** (miksi testi tehdään), **Menetelmä:** (mitä ja miten
# testataan) ja **Valmis, kun:** (milloin testi hyväksytään). Muut kappaleet ovat taustaa.
OSION_KENTAT = {"miksi": "miksi", "why": "miksi",
                "menetelmä": "menetelma", "method": "menetelma",
                "valmis, kun": "valmis", "done when": "valmis"}
RE_NIMETTY = re.compile(r"^\*\*(Miksi|Why|Menetelmä|Method|Valmis, kun|Done when):?\*\*:?\s*(.*)$",
                        re.I | re.S)
# Ehdotus testiin: huomio, joka alkaa "Ehdotus (muutos|kehitys|poisto):".
EHDOTUKSET = ("muutos", "kehitys", "poisto")
RE_EHDOTUS = re.compile(r"^Ehdotus \((muutos|kehitys|poisto)\):\s*(.*)$", re.S)
# Myöhempi huomio "Käsitelty: …" kuittaa testin aiemmat ehdotukset.
RE_KASITELTY = re.compile(r"^Käsitelty:\s*(.*)$", re.S)


def sisennys(rivi):
    return len(rivi) - len(rivi.lstrip(" "))


# ---------------------------------------------------------------- jäsennys

def jasenna(teksti):
    """Palauta tiedoston testit. Rivinumerot alkavat 1:stä."""
    rivit = teksti.split("\n")
    testit = []
    otsikot = []            # [(taso, teksti)]
    vaiheet = []            # [(sisennys, teksti)] — numeroidut ja muut listat
    nimi = None
    koodissa = False
    # Osion tausta: otsikon alla olevat tavalliset kappaleet (ei listoja).
    # Osion tausta ja "valmis, kun": otsikon alla olevat kappaleet (ei listoja).
    taustat = [_uusi_osio()]   # osio vaihtuu jokaisella otsikolla
    kappale = []
    i = 0
    while i < len(rivit):
        rivi = rivit[i]
        if rivi.lstrip().startswith(("```", "~~~")):
            koodissa = not koodissa
            i += 1
            continue
        if koodissa:
            i += 1
            continue
        m = RE_OTSIKKO.match(rivi)
        if m and not rivi.startswith(" "):
            _paata_kappale(taustat, kappale)
            taso = len(m.group(1))
            if taso == 1 and nimi is None:
                nimi = m.group(2)
            else:
                otsikot = [o for o in otsikot if o[0] < taso] + [(taso, m.group(2))]
            vaiheet = []
            taustat.append(_uusi_osio())
            i += 1
            continue
        m = RE_LISTA.match(rivi)
        if not m:
            if (rivi.strip() and not rivi.startswith((" ", "\t", "|", ">", "<", "*("))
                    and not RE_VAAKAVIIVA.match(rivi)):
                kappale.append(rivi.strip())
            else:
                _paata_kappale(taustat, kappale)
            i += 1
            continue
        _paata_kappale(taustat, kappale)
        oma = len(m.group(1).expandtabs(4))
        # jatkorivit: sisennetty syvemmälle, ei uusi listarivi samalla tai
        # matalammalla tasolla, ei tyhjä
        loppu = i
        while loppu + 1 < len(rivit):
            seur = rivit[loppu + 1]
            if not seur.strip():
                break
            s = sisennys(seur.expandtabs(4))
            if s <= oma:
                break
            if RE_LISTA.match(seur):
                break
            loppu += 1
        runko = [m.group(5)] + [r.strip() for r in rivit[i + 1:loppu + 1]]
        vaiheet = [v for v in vaiheet if v[0] < oma]
        if m.group(3) is None:
            vaiheet.append((oma, " ".join(runko)))
            i = loppu + 1
            continue
        testit.append(_testi(i, loppu, m, runko, otsikot, vaiheet, rivit))
        # samat listat: osion myöhemmät kappaleet tulevat mukaan
        testit[-1].update(taustat[-1])
        i = loppu + 1
    _paata_kappale(taustat, kappale)
    return {"nimi": nimi, "testit": testit}


def _paata_kappale(taustat, kappale):
    if kappale:
        teksti = _yhdista(" ".join(kappale))
        m = RE_NIMETTY.match(teksti)
        if m:
            taustat[-1][OSION_KENTAT[m.group(1).lower()]].append(m.group(2).strip())
        else:
            taustat[-1]["tausta"].append(teksti)
        kappale.clear()


def _uusi_osio():
    return {"tausta": [], "miksi": [], "menetelma": [], "valmis": []}


def ilman_valmis(doc):
    """Osiot, joissa on avoimia testejä mutta ei "Valmis, kun" -kappaletta: [(rivi, osio)]."""
    puuttuu = {}
    for t in doc["testit"]:
        if not t["tehty"] and not t["valmis"]:
            puuttuu.setdefault(" › ".join(t["osio"]), t["rivi"])
    return [(rivi, osio) for osio, rivi in puuttuu.items()]


def _testi(alku, loppu, m, runko, otsikot, vaiheet, rivit):
    teksti = "\n".join(runko)
    huomiot = [_huomio(h.group(1), _yhdista(h.group(2))) for h in RE_HUOMIO.finditer(teksti)]
    for i, h in enumerate(huomiot):
        if h.get("kasittely"):
            for aiempi in huomiot[:i]:
                if aiempi.get("ehdotus"):
                    aiempi["kasitelty"] = True
    ilman = _yhdista(RE_HUOMIO.sub("", teksti))
    otsikko, kuvaus = ilman, ""
    b = RE_LIHAVOITU.match(ilman)
    if b:
        otsikko, kuvaus = b.group(1).strip(), b.group(2).strip()
    merkinta = None
    t = RE_MERKINTA.match(otsikko)
    if t and len(t.group(1)) <= 12:
        merkinta, otsikko = t.group(1).strip(), t.group(2).strip()
    jatko = [sisennys(r) for r in rivit[alku + 1:loppu + 1]]
    return {
        "rivi": alku + 1,
        "viimeinen": loppu + 1,
        "tehty": m.group(4) in "xX",
        "otsikko": otsikko,
        "merkinta": merkinta,
        "kuvaus": kuvaus,
        "vaihe": vaiheet[-1][1] if vaiheet else None,
        "osio": [o[1] for o in otsikot],
        "huomiot": huomiot,
        # huomion sisennys: olemassa olevien jatkorivien mukaan, muuten
        # valintaruudun tekstin kohdalle
        "_sisennys": jatko[0] if jatko else len(m.group(1)) + 6,
        "_avain": _avain(otsikot, vaiheet, otsikko, merkinta),
    }


def _huomio(pvm, teksti):
    e = RE_EHDOTUS.match(teksti)
    if e:
        return {"pvm": pvm, "teksti": e.group(2), "ehdotus": e.group(1), "kasitelty": False}
    if RE_KASITELTY.match(teksti):
        return {"pvm": pvm, "teksti": teksti, "kasittely": True}
    return {"pvm": pvm, "teksti": teksti}


def _yhdista(s):
    return re.sub(r"\s+", " ", s).replace("\\*", "*").strip()


def _avain(otsikot, vaiheet, otsikko, merkinta):
    osat = [o[1] for o in otsikot] + ([vaiheet[-1][1]] if vaiheet else [])
    return " / ".join(osat + [f"[{merkinta}] " if merkinta else "", otsikko])


def julkinen(testi):
    return {k: v for k, v in testi.items() if not k.startswith("_")}


# ---------------------------------------------------------------- muokkaus

def etsi(testit, rivi, otsikko):
    """Testi rivillä, tai sama otsikko muualla jos tiedostoa on muokattu."""
    for t in testit:
        if t["rivi"] == rivi and t["otsikko"] == otsikko:
            return t
    samat = [t for t in testit if t["otsikko"] == otsikko]
    if len(samat) == 1:
        return samat[0]
    return None


def aseta_rasti(teksti, testi, tehty):
    rivit = teksti.split("\n")
    i = testi["rivi"] - 1
    uusi = re.sub(r"\[[ xX]\]", "[x]" if tehty else "[ ]", rivit[i], count=1)
    rivit[i] = uusi
    return "\n".join(rivit)


def lisaa_huomio(teksti, testi, huomio, paiva=None, ehdotus=None):
    """Huomio testin alle; ehdotus ("muutos", "kehitys" tai "poisto") tekee siitä ehdotuksen."""
    paiva = paiva or datetime.date.today()
    huomio = _yhdista(huomio).replace("*", "\\*")
    if not huomio:
        raise ValueError("tyhjä huomio")
    if ehdotus is not None:
        if ehdotus not in EHDOTUKSET:
            raise ValueError(f"tuntematon ehdotus: {ehdotus}")
        huomio = f"Ehdotus ({ehdotus}): {huomio}"
    pvm = f"{paiva.day}.{paiva.month}.{paiva.year}"
    sis = " " * testi["_sisennys"]
    kaarre = textwrap.wrap(f"*{pvm}: {huomio}*", width=RIVIN_LEVEYS - len(sis),
                           break_long_words=False, break_on_hyphens=False)
    rivit = teksti.split("\n")
    loppu = testi["viimeinen"]
    rivit[loppu:loppu] = [sis + k for k in kaarre]
    return "\n".join(rivit)


# ---------------------------------------------------------------- tarkistus

def tarkista(polku):
    teksti = Path(polku).read_text(encoding="utf-8")
    doc = jasenna(teksti)
    varoitukset = []
    nahdyt = {}
    for t in doc["testit"]:
        if t["_avain"] in nahdyt:
            varoitukset.append(
                f"rivi {t['rivi']}: sama testi kuin rivillä {nahdyt[t['_avain']]} "
                f"(\"{t['otsikko'][:50]}\") — anna eri nimi, muuten rasti voi osua väärään")
        nahdyt.setdefault(t["_avain"], t["rivi"])
        if not t["otsikko"]:
            varoitukset.append(f"rivi {t['rivi']}: testillä ei ole otsikkoa")
        if not t["osio"]:
            varoitukset.append(f"rivi {t['rivi']}: testi ei ole minkään ##-otsikon alla")
    for n, rivi in enumerate(teksti.split("\n"), 1):
        if "\t" in rivi[:len(rivi) - len(rivi.lstrip())]:
            varoitukset.append(f"rivi {n}: sisennyksessä on sarkain — käytä välilyöntejä")
        if RE_HUOMIO_VAARA_PVM.search(rivi):
            varoitukset.append(f"rivi {n}: huomion päivämäärä muodossa p.k.vvvv, ei vvvv-kk-pp")
    return doc, varoitukset


# ---------------------------------------------------------------- palvelin

class Kirja:
    def __init__(self, juuri):
        self.juuri = Path(juuri).resolve()
        self.lukko = threading.Lock()

    def tiedostot(self):
        loydetyt = []
        for hak, alihak, nimet in os.walk(self.juuri):
            syvyys = len(Path(hak).relative_to(self.juuri).parts)
            alihak[:] = sorted(d for d in alihak
                               if d not in OHITETTAVAT and not d.startswith(".")
                               and syvyys < HAKUSYVYYS)
            for n in sorted(nimet):
                if n.lower() in TIEDOSTONIMET:
                    loydetyt.append(Path(hak, n))
        tulos = []
        for p in loydetyt:
            suht = p.relative_to(self.juuri).as_posix()
            try:
                doc = jasenna(p.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError):
                continue
            testit = doc["testit"]
            tulos.append({
                "polku": suht,
                "projekti": suht.split("/")[0] if "/" in suht else "",
                "nimi": doc["nimi"] or p.name,
                "yhteensa": len(testit),
                "tehty": sum(t["tehty"] for t in testit),
                "muokattu": int(p.stat().st_mtime),
            })
        tulos.sort(key=lambda t: -t["muokattu"])
        return tulos

    def _polku(self, suht):
        p = (self.juuri / suht).resolve()
        if self.juuri not in p.parents or p.name.lower() not in TIEDOSTONIMET:
            raise PermissionError(suht)
        return p

    def lue(self, suht):
        p = self._polku(suht)
        teksti = p.read_text(encoding="utf-8")
        doc = jasenna(teksti)
        return {
            "polku": suht,
            "nimi": doc["nimi"] or p.name,
            "versio": hashlib.sha1(teksti.encode()).hexdigest()[:12],
            "testit": [julkinen(t) for t in doc["testit"]],
        }

    def muokkaa(self, suht, rivi, otsikko, muutos):
        with self.lukko:
            p = self._polku(suht)
            teksti = p.read_text(encoding="utf-8")
            testi = etsi(jasenna(teksti)["testit"], rivi, otsikko)
            if testi is None:
                raise LookupError(otsikko)
            uusi = muutos(teksti, testi)
            _kirjoita(p, uusi)
        return self.lue(suht)


def _kirjoita(polku, teksti):
    """Atominen korvaus, säilyttää oikeudet."""
    tila = polku.stat().st_mode
    fd, tmp = tempfile.mkstemp(dir=polku.parent, prefix=".testikirja-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as f:
            f.write(teksti)
        os.chmod(tmp, tila & 0o7777)
        os.replace(tmp, polku)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def kielet(hakemisto):
    """Käyttöliittymän kielet: [{"koodi", "nimi"}] kielitiedostoista."""
    tulos = []
    for polku in sorted(Path(hakemisto).glob("*.json")):
        if not RE_KIELIKOODI.match(polku.stem):
            continue
        try:
            nimi = json.loads(polku.read_text(encoding="utf-8")).get("_name", polku.stem)
        except (OSError, ValueError):
            continue
        tulos.append({"koodi": polku.stem, "nimi": nimi})
    return tulos


def virheteksti(hakemisto, koodi, **tiedot):
    """Virheen teksti palvelimen oletuskielellä (fi); käyttöliittymä kääntää koodin."""
    try:
        teksti = json.loads((Path(hakemisto) / "fi.json").read_text(encoding="utf-8")).get(koodi, koodi)
    except (OSError, ValueError):
        teksti = koodi
    return teksti.format(**tiedot) if tiedot else teksti


def sovelluksen_versio(staattinen):
    """Käyttöliittymän tiedostojen tiiviste: kun se vaihtuu, auki oleva sivu latautuu uudelleen."""
    tiiviste = hashlib.sha256()
    for polku in [Path(staattinen) / "index.html", *sorted((Path(staattinen) / "lang").glob("*.json"))]:
        tiiviste.update(polku.name.encode() + b"\0" + polku.read_bytes())
    return tiiviste.hexdigest()[:12]


def tee_kasittelija(kirja, staattinen):
    kielihakemisto = Path(staattinen) / "lang"
    versio = sovelluksen_versio(staattinen)

    class Kasittelija(BaseHTTPRequestHandler):
        server_version = "Testikirja"

        def log_message(self, fmt, *args):
            if os.environ.get("TESTIKIRJA_LOKI"):
                super().log_message(fmt, *args)

        def _json(self, data, tila=HTTPStatus.OK):
            body = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(tila)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Testikirja-Versio", versio)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _virhe(self, tila, koodi, **tiedot):
            self._json({"virhe": virheteksti(kielihakemisto, koodi, **tiedot), "koodi": koodi,
                        "tiedot": tiedot}, tila)

        def do_GET(self):
            url = urlparse(self.path)
            q = parse_qs(url.query)
            try:
                if url.path in ("/", "/index.html"):
                    body = (staattinen / "index.html").read_bytes()
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif url.path == "/api/kielet":
                    self._json(kielet(kielihakemisto))
                elif url.path.startswith("/lang/") and url.path.endswith(".json") \
                        and RE_KIELIKOODI.match(url.path[6:-5]):
                    body = (kielihakemisto / url.path[6:]).read_bytes()
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Cache-Control", "no-cache")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif url.path == "/api/tiedostot":
                    self._json(kirja.tiedostot())
                elif url.path == "/api/tiedosto":
                    self._json(kirja.lue(q["polku"][0]))
                else:
                    self._virhe(HTTPStatus.NOT_FOUND, "error.not_found")
            except (KeyError, PermissionError, FileNotFoundError):
                self._virhe(HTTPStatus.NOT_FOUND, "error.file_not_found")

        def do_POST(self):
            url = urlparse(self.path)
            try:
                pituus = int(self.headers.get("Content-Length", 0))
                data = json.loads(self.rfile.read(pituus) or b"{}")
                polku, rivi, otsikko = data["polku"], int(data["rivi"]), data["otsikko"]
                if url.path == "/api/rasti":
                    tehty = bool(data["tehty"])
                    tulos = kirja.muokkaa(polku, rivi, otsikko,
                                          lambda t, x: aseta_rasti(t, x, tehty))
                elif url.path == "/api/huomio":
                    teksti = str(data["teksti"])[:2000]
                    ehdotus = data.get("ehdotus")
                    tulos = kirja.muokkaa(polku, rivi, otsikko,
                                          lambda t, x: lisaa_huomio(t, x, teksti, ehdotus=ehdotus))
                else:
                    return self._virhe(HTTPStatus.NOT_FOUND, "error.not_found")
                self._json(tulos)
            except LookupError:
                self._virhe(HTTPStatus.CONFLICT, "error.test_moved")
            except (KeyError, ValueError, json.JSONDecodeError) as e:
                self._virhe(HTTPStatus.BAD_REQUEST, "error.bad_request", detail=str(e))
            except (PermissionError, FileNotFoundError):
                self._virhe(HTTPStatus.NOT_FOUND, "error.file_not_found")
            except OSError as e:
                self._virhe(HTTPStatus.INTERNAL_SERVER_ERROR, "error.write_failed", detail=str(e))

    return Kasittelija


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ali = ap.add_subparsers(dest="komento", required=True)
    p = ali.add_parser("palvele", help="käynnistä web-käyttöliittymä")
    p.add_argument("--juuri", default=os.environ.get("TESTIKIRJA_JUURI", "."))
    p.add_argument("--osoite", default=os.environ.get("TESTIKIRJA_OSOITE", "0.0.0.0"))
    p.add_argument("--portti", type=int, default=int(os.environ.get("TESTIKIRJA_PORTTI", 8765)))
    t = ali.add_parser("tarkista", help="tarkista testitiedoston muoto")
    t.add_argument("tiedostot", nargs="+")
    a = ap.parse_args(argv)

    if a.komento == "tarkista":
        virheita = False
        for f in a.tiedostot:
            doc, varoitukset = tarkista(f)
            tehty = sum(x["tehty"] for x in doc["testit"])
            print(f"{f}: {len(doc['testit'])} testiä, {tehty} tehty")
            for v in varoitukset:
                print(f"  {v}")
            ehdotukset = [(t["rivi"], h) for t in doc["testit"] for h in t["huomiot"]
                          if h.get("ehdotus") and not h.get("kasitelty")]
            if ehdotukset:
                print(f"  huom: {len(ehdotukset)} ehdotusta käsiteltävänä, ensimmäinen rivillä "
                      f"{ehdotukset[0][0]} ({ehdotukset[0][1]['ehdotus']}): {ehdotukset[0][1]['teksti'][:50]}")
            puuttuu = ilman_valmis(doc)
            if puuttuu:
                # Ohje, ei virhe: vanhoissa tiedostoissa kohtaa ei vielä ole.
                print(f"  huom: {len(puuttuu)} osiolta puuttuu \"Valmis, kun\" (FORMAT_FI.md kohta 10), "
                      f"ensimmäinen rivillä {puuttuu[0][0]}: {puuttuu[0][1][:60]}")
            virheita |= bool(varoitukset)
        return 1 if virheita else 0

    kirja = Kirja(a.juuri)
    staattinen = Path(__file__).resolve().parent / "static"
    palvelin = ThreadingHTTPServer((a.osoite, a.portti), tee_kasittelija(kirja, staattinen))
    print(f"Testikirja: http://{a.osoite}:{a.portti}/  (juuri {kirja.juuri})", flush=True)
    try:
        palvelin.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
