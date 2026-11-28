<!-- Testikirja: ohje tekoälyagentille (AGENTS.md: Codex ja muut agentit). Asenna se ympäristöösi, ei tähän
     repoon: ks. README_FI.md, "Ohje tekoälyagenteille". In English:
     AGENTS.md. -->

## Käsin ajettavat testit (Testikirja)

Jokaisen projektin käsin (raudalla, palvelimella, puhelimella) ajettavat
testit ovat yhdessä tiedostossa `TESTIT.md` tai `tests.md` projektin
kansiossa, jotta Testikirja (https://github.com/PetjaMantyla/TestHandling,
kloonattuna `~/code/Testikirja`) löytää ne. Muoto on Testikirjan
`FORMAT_FI.md`:ssä (englanniksi `FORMAT.md`); lue se ennen kuin lisäät
testejä.

- Yksi testi = yksi `- [ ]`-valintaruutu; otsikko `**[MERKINTÄ] Nimi.**`
- Vaiheet numeroituna, odotettu tulos sisennettynä valintaruutuna vaiheen alla
- Huomio testin alle sisennettynä kursiivina: `*25.11.2026: teksti*`
- Osion alkuun tausta tavallisina kappaleina (`FORMAT_FI.md` kohta 9): mitä
  testi tarkistaa ja miksi, mikä vika korjattiin ja missä commitissa, mitä on
  jo kokeiltu ja miltä oikea tulos näyttää. Testikirja näyttää sen ⓘ Tausta
  -napista, ja kuittaajan pitää pystyä päättämään tulos ilman muistikuvia.
- Jokaisella osiolla, jossa on avoimia testejä, on `**Valmis, kun:**`
  -kappale (`FORMAT_FI.md` kohta 10): mitä pitää nähdä, jotta testi menee
  läpi, ja milloin se on hylätty; millä datalla (testikopio vai tuotanto) ja
  mitä tuotannossa saa muuttua; mitä siivotaan. Jos tulos näkyy jo tuotannon
  datasta, kirjaa se päivättynä huomiona todisteineen.
- `[x]` vasta kun testi on ajettu ja tulos vastasi odotusta
- Jos projektissa ei ole testitiedostoa ja syntyy jotain mitä ei voi todeta
  kääntämällä, luo tiedosto tähän muotoon

**Mitä tiedostoon kuuluu.** Vain testit, joihin tarvitaan käyttäjä: oikea
rauta, puhelin ja kamera, ohjelmien ikkunat työasemalla, toinen
käyttöjärjestelmä, ulkoasu tai oikean palvelimen ylläpitotoimet. Minkä voi
todeta automaattitestillä, tarkistusskriptillä tai itse selaimessa tai
palvelimelta lukien, tehdään niin. Itse tarkistettu kirjataan päivättynä
huomiona, ei avoimena valintaruutuna.

**Automaattiset testit katselmoitaviksi** (`FORMAT_FI.md` kohta 11): jokaisella
projektin automaattisella testitiedostolla on testitiedostossa oma osionsa
kappaleineen **Miksi:**, **Menetelmä:** ja **Valmis, kun:** sekä
`[AUTO] Katselmoitu` -testi. Uudelle testitiedostolle kirjoitetaan osio
samassa muutoksessa. Kun testit muuttuvat niin, ettei kuvaus enää pidä,
päivitä kuvaus ja avaa katselmointi uudelleen.

**Ehdotukset** (`FORMAT_FI.md` kohta 12): kun käyttäjä pyytää käsittelemään
testitiedoston ehdotukset (`*…: Ehdotus (muutos|kehitys|poisto): …*`), tee
ne tai perustele, miksi et, ja kirjoita jokaisen alle
`*pp.kk.vvvv: Käsitelty: mitä tehtiin (commit).*`. `tarkista` listaa
käsittelemättömät.

**Kun testejä lisätään,** kerro käyttäjälle vastauksessa, mitkä testit
lisättiin ja miksi niitä ei voi tarkistaa koneellisesti.

**Kriittiset testit uudelleen muutoksen jälkeen.** Jos koodimuutos vaikuttaa
käyttäjän jo kuittaamaan kriittiseen testiin (esim. turvallisuus, liikkeet ja
moottorit, tietojen tallennus tai menetys, rahat ja saldot, käyttöoikeudet),
avaa testi uudelleen: vaihda `[x]` → `[ ]` ja lisää sen alle huomio
`*pp.kk.vvvv: avattu uudelleen, koska <muutos> (<commit>).*`. Kerro avatut
testit käyttäjälle samassa vastauksessa. Jos et ole varma, vaikuttaako
muutos, avaa testi mieluummin kuin jätä auki kysymys.

Tarkista muoto: `python3 ~/code/Testikirja/testikirja.py tarkista <tiedosto>`.
Käyttäjä kuittaa testit puhelimella Testikirjalla, joka kirjoittaa rastit ja
huomiot suoraan tiedostoon, joten älä keksi muita huomiomuotoja.
