"""python3 -m unittest discover -s tests"""
import datetime
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import testikirja as k  # noqa: E402

LAITE = """# Testit

## A. Yhteys

- [x] **[TI] Heartbeat.** Ohjain lähettää pingin.
      *25.11.2026: aikakatkaisuja 0, **kuittaus** 18 ms.*
- [ ] **[SIM] Aikakatkaisu.** Pakota aikakatkaisu
      ja tarkista vika.
- [ ] Ilman lihavointia.

```markdown
- [ ] Tämä on esimerkki koodilohkossa
```
"""

SOVELLUS = """# Manuaaliset

## Odottaa

### Asetukset (20.11.2026)

1. Avaa puhelimella **Asetukset**.
   - [ ] Valikko näkyy kokonaan.
   - [x] Haku *toimii*.
2. Valitse profiili.
   - [ ] Ylälaitaan tulee ilmoitus.
"""


class Jasennys(unittest.TestCase):
    def test_laitteen_muoto(self):
        t = k.jasenna(LAITE)["testit"]
        self.assertEqual(len(t), 3)  # koodilohkon rivi ei ole testi
        self.assertTrue(t[0]["tehty"])
        self.assertEqual(t[0]["merkinta"], "TI")
        self.assertEqual(t[0]["otsikko"], "Heartbeat.")
        self.assertEqual(t[0]["huomiot"], [{"pvm": "25.11.2026", "teksti": "aikakatkaisuja 0, **kuittaus** 18 ms."}])
        self.assertEqual(t[1]["kuvaus"], "Pakota aikakatkaisu ja tarkista vika.")
        self.assertEqual(t[2]["otsikko"], "Ilman lihavointia.")
        self.assertEqual(t[0]["osio"], ["A. Yhteys"])

    def test_sovelluksen_muoto(self):
        t = k.jasenna(SOVELLUS)["testit"]
        self.assertEqual(len(t), 3)
        self.assertEqual(t[0]["vaihe"], "Avaa puhelimella **Asetukset**.")
        self.assertEqual(t[2]["vaihe"], "Valitse profiili.")
        self.assertEqual(t[0]["osio"], ["Odottaa", "Asetukset (20.11.2026)"])


    def test_osion_tausta(self):
        teksti = """# T

## A

Yläosion kappale ei kuulu alaosiolle.

### Kuvat (13.11.2026)

Aluksi tummalla teemalla teksti oli mustaa
valkoisen laatikon päällä.

Korjattu `abc123`:ssa.

---

1. Avaa profiili.
   - [ ] Mitat valkoisina.

### Ilman taustaa

- [ ] Testi.
"""
        t = k.jasenna(teksti)["testit"]
        self.assertEqual(t[0]["tausta"], [
            "Aluksi tummalla teemalla teksti oli mustaa valkoisen laatikon päällä.",
            "Korjattu `abc123`:ssa.",
        ])
        self.assertEqual(t[1]["tausta"], [])
        self.assertEqual(k.jasenna(SOVELLUS)["testit"][0]["tausta"], [])


    def test_valmis_kun(self):
        teksti = """# T

## A

### Kirjasto

Tausta ensin.

**Valmis, kun:** ikkuna listaa tiedostot, eikä tuotantoon
tuoda mitään uutta.

1. Avaa ikkuna.
   - [ ] Lista näkyy.

### Toinen

**Done when:** the menu fits.

- [ ] Menu.

### Ilman

- [ ] Puuttuu.
- [x] Tehty ei haittaa.
"""
        doc = k.jasenna(teksti)
        t = doc["testit"]
        self.assertEqual(t[0]["valmis"], ["ikkuna listaa tiedostot, eikä tuotantoon tuoda mitään uutta."])
        self.assertEqual(t[0]["tausta"], ["Tausta ensin."])
        self.assertEqual(t[1]["valmis"], ["the menu fits."])
        self.assertEqual(t[2]["valmis"], [])
        self.assertEqual(k.ilman_valmis(doc), [(t[2]["rivi"], "A › Ilman")])


    def test_automaattisen_testin_katselmointi(self):
        teksti = """# T

## Automaattiset testit

### tests/test_x.py

**Miksi:** rahat eivät saa kadota.

**Menetelmä:** kolme testiä TestClientilla.

**Valmis, kun:** kaikki menevät läpi.

- [ ] **[AUTO] Katselmoitu.** Kuvaus vastaa testejä.
      *1.12.2026: Ehdotus (poisto): turha.*
      *2.12.2026: Käsitelty: poistettu (abc123).*
      *3.12.2026: Ehdotus (kehitys): lisää raja-arvo.*
"""
        t = k.jasenna(teksti)["testit"][0]
        self.assertEqual((t["miksi"], t["menetelma"], t["valmis"], t["tausta"]),
                         (["rahat eivät saa kadota."], ["kolme testiä TestClientilla."],
                          ["kaikki menevät läpi."], []))
        self.assertEqual(t["merkinta"], "AUTO")
        self.assertEqual([(h.get("ehdotus"), h.get("kasitelty")) for h in t["huomiot"]],
                         [("poisto", True), (None, None), ("kehitys", False)])

    def test_ehdotus_kirjoitetaan_huomioksi(self):
        t = k.jasenna(LAITE)["testit"][1]
        uusi = k.lisaa_huomio(LAITE, t, "jaa kahdeksi", datetime.date(2026, 12, 1), ehdotus="muutos")
        self.assertIn("*1.12.2026: Ehdotus (muutos): jaa kahdeksi*", uusi)
        self.assertEqual(k.jasenna(uusi)["testit"][1]["huomiot"][-1]["ehdotus"], "muutos")
        with self.assertRaises(ValueError):
            k.lisaa_huomio(LAITE, t, "x", ehdotus="tuntematon")


class Muokkaus(unittest.TestCase):
    def test_rasti_muuttaa_vain_ruudun(self):
        t = k.jasenna(LAITE)["testit"][1]
        uusi = k.aseta_rasti(LAITE, t, True)
        self.assertEqual([r for r in zip(LAITE.split("\n"), uusi.split("\n")) if r[0] != r[1]],
                         [("- [ ] **[SIM] Aikakatkaisu.** Pakota aikakatkaisu",
                           "- [x] **[SIM] Aikakatkaisu.** Pakota aikakatkaisu")])

    def test_huomio_jatkuu_samalla_sisennyksella(self):
        t = k.jasenna(LAITE)["testit"][1]
        uusi = k.lisaa_huomio(LAITE, t, "Toimi * hyvin", datetime.date(2026, 11, 25))
        t2 = k.jasenna(uusi)["testit"][1]
        self.assertEqual(t2["huomiot"], [{"pvm": "25.11.2026", "teksti": "Toimi * hyvin"}])
        self.assertIn("      *25.11.2026: Toimi \\* hyvin*", uusi)

    def test_huomio_sisakkaiseen_testiin(self):
        t = k.jasenna(SOVELLUS)["testit"][0]
        uusi = k.lisaa_huomio(SOVELLUS, t, "ok", datetime.date(2026, 1, 5))
        self.assertIn("   - [ ] Valikko näkyy kokonaan.\n         *5.1.2026: ok*\n   - [x]", uusi)
        self.assertEqual(len(k.jasenna(uusi)["testit"]), 3)

    def test_etsi_siirtyneella_rivilla(self):
        testit = k.jasenna(LAITE)["testit"]
        self.assertIs(k.etsi(testit, 99, "Heartbeat."), testit[0])
        self.assertIsNone(k.etsi(testit, 99, "Ei ole"))


if __name__ == "__main__":
    unittest.main()


class Kielet(unittest.TestCase):
    KANSIO = Path(__file__).resolve().parent.parent / "static" / "lang"

    def test_jokaisessa_kielessa_samat_avaimet_ja_paikat(self):
        import json
        import re
        suomi = json.loads((self.KANSIO / "fi.json").read_text(encoding="utf-8"))
        for polku in self.KANSIO.glob("*.json"):
            kieli = json.loads(polku.read_text(encoding="utf-8"))
            with self.subTest(kieli=polku.name):
                self.assertTrue(kieli.get("_name"))
                self.assertEqual(sorted(kieli), sorted(suomi), "puuttuvat tai ylimääräiset avaimet")
                for avain, teksti in suomi.items():
                    self.assertEqual(sorted(re.findall(r"\{(\w+)\}", kieli[avain])),
                                     sorted(re.findall(r"\{(\w+)\}", teksti)), avain)

    def test_kielilista_ja_virheteksti(self):
        lista = k.kielet(self.KANSIO)
        self.assertIn({"koodi": "fi", "nimi": "Suomi"}, lista)
        self.assertIn({"koodi": "en", "nimi": "English"}, lista)
        self.assertEqual(k.virheteksti(self.KANSIO, "error.bad_request", detail="x"), "virheellinen pyyntö: x")
        self.assertEqual(k.virheteksti(self.KANSIO, "tuntematon"), "tuntematon")

    def test_kayttoliittyman_avaimet_loytyvat(self):
        import json
        import re
        html = (self.KANSIO.parent / "index.html").read_text(encoding="utf-8")
        kaytetyt = set(re.findall(r"""\btt?\(\s*["']([a-z_.]+)["']""", html))
        kaytetyt |= set(re.findall(r'data-i18n(?:-aria|-placeholder)?="([a-z_.]+)"', html))
        kaytetyt |= set(re.findall(r'"((?:test|toast|tests|filter|tab|proposal|section|error)\.[a-z_]+)"', html))
        suomi = json.loads((self.KANSIO / "fi.json").read_text(encoding="utf-8"))
        self.assertTrue(kaytetyt)
        self.assertEqual(sorted(kaytetyt - set(suomi)), [])


class Versio(unittest.TestCase):
    def test_versio_vaihtuu_kun_kayttoliittyma_muuttuu(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            kansio = Path(d)
            (kansio / "lang").mkdir()
            (kansio / "index.html").write_text("a", encoding="utf-8")
            (kansio / "lang" / "fi.json").write_text("{}", encoding="utf-8")
            ensin = k.sovelluksen_versio(kansio)
            self.assertEqual(ensin, k.sovelluksen_versio(kansio))
            (kansio / "lang" / "en.json").write_text("{}", encoding="utf-8")
            self.assertNotEqual(ensin, k.sovelluksen_versio(kansio))
