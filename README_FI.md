# Testikirja

*In English: [README.md](README.md)*

Käsin ajettavien testien läpikäynti puhelimella. Testikirja etsii
projektihakemistosta kaikki `TESTIT.md`- ja `tests.md`-tiedostot, näyttää
testit listana ja kirjoittaa rastit ja päivätyt huomiot **suoraan samaan
tiedostoon**. Tulokset kulkevat siis versionhallinnassa koodin mukana, eikä
erillistä tietokantaa ole.

Tiedostomuoto: [FORMAT_FI.md](FORMAT_FI.md). Vaatii vain Pythonin (3.10+, pelkkä
standardikirjasto) tai Dockerin. Käyttöliittymä on suomeksi ja englanniksi
(ks. *Kielet*); huomioiden muoto ja komentorivi ovat suomeksi.

## Käynnistys

```bash
docker compose up -d --build
```

Avaa puhelimella `http://<koneen-ip>:8765/`. Oletuksena etsitään
`~/code`:sta; toisen hakemiston saa `.env`-tiedostolla:

```
PROJEKTIT=/polku/projekteihin
PORTTI=8765
UID=1000
GID=1000
```

Ilman Dockeria: `python3 testikirja.py palvele --juuri ~/code`.

## Käyttö

- **Ruutu** merkitsee testin tehdyksi tai avoimeksi. Ilmoituksen *Kumoa*
  perii muutoksen viiden sekunnin ajan.
- **Valmis, kun** näkyy osion alussa: mitä pitää nähdä, jotta osion testit
  menevät läpi, millä datalla ja mitä saa muuttua.
- **Käsitestit / Automaattiset**: automaattisten testien katselmoinnit
  (`[AUTO]`) ovat omalla välilehdellään. Osion alussa näkyvät *Miksi*,
  *Menetelmä* ja *Valmis, kun*.
- **✎ Ehdotus** kirjoittaa testin alle ehdotuksen muutoksesta, kehityksestä
  tai poistosta (`*1.12.2026: Ehdotus (poisto): …*`).
- **ⓘ Tausta** näyttää osion alun kappaleet: mitä testi tarkistaa ja miksi.
- **＋ Huomio** lisää testin alle rivin `*25.11.2026: teksti*`. Valinnalla
  *Merkitse samalla tehdyksi* testin voi kuitata samalla kertaa. Keskeneräinen
  huomio säilyy, jos arkki suljetaan vahingossa.
- **Avoimet / Kaikki / Tehdyt**, haku ja laitemerkinnät (`[TI]`, `[SIM]`…)
  rajaavat listaa. Valinta muistetaan tiedostokohtaisesti.
- Sivu hakee tiedoston uudelleen kun se tulee näkyviin ja 30 s välein, joten
  editorissa tehdyt muutokset näkyvät.

Muutokset jäävät projektin työhakemistoon commitoimatta — commitoi ne
normaalisti testisession jälkeen.

## Tarkistus

```bash
python3 testikirja.py tarkista ~/code/projekti/docs/TESTIT.md
```

Kertoo testien määrän ja varoittaa rakenteesta, joka voisi ohjata rastin
väärään testiin (kaksi samannimistä testiä samassa kohdassa), sarkaimista ja
väärästä päivämäärämuodosta. Lisäksi se mainitsee osiot, joilta puuttuu
*Valmis, kun*, ja käsittelemättömät ehdotukset.

## Kielet

Käyttöliittymän kieli seuraa selaimen kieltä, ja jos sitä ei ole, kieli on
englanti. Kielen voi vaihtaa tiedostolistan alalaidasta; valinta muistetaan
selaimessa.

Uusi kieli lisätään kopioimalla `static/lang/en.json` tiedostoksi
`static/lang/<koodi>.json` (esim. `sv.json`), kääntämällä arvot ja
kirjoittamalla `_name`-kenttään kielen oma nimi (`Svenska`). Avaimet ja
`{paikat}` pidetään ennallaan; yksikkötestit tarkistavat, että jokaisessa
kielitiedostossa on samat avaimet kuin `fi.json`:ssa. Rakenna kontti
uudelleen (`docker compose up -d --build`), niin kieli tulee listaan.
Puuttuva teksti näytetään suomeksi.

Tiedostomuoto (`[x]`, huomiot `*p.k.vvvv: …*`, `**Valmis, kun:**` /
`**Done when:**`) ja `tarkista`-komennon tulostus eivät riipu käyttöliittymän
kielestä.

## Ohje tekoälyagenteille

Kansiossa `agents/` on valmis ohje tekoälyagentille: miten testit kirjoitetaan
tähän muotoon, mitä testitiedostoon kuuluu ja milloin testit pitää avata
uudelleen. **Ohje toimii vain, kun se asennetaan ympäristöön** — agentti
lukee sen omasta ohjetiedostostaan, ei tästä reposta.

| Agentti | Tiedosto | Asennetaan |
|---|---|---|
| Claude Code | `agents/CLAUDE_FI.md` (englanniksi `CLAUDE.md`) | `~/.claude/CLAUDE.md` (kaikki projektit) tai projektin `CLAUDE.md` |
| Codex ja muut `AGENTS.md`:tä lukevat agentit | `agents/AGENTS_FI.md` (englanniksi `AGENTS.md`) | esim. `~/.codex/AGENTS.md` (kaikki projektit) tai projektin `AGENTS.md` |

Esimerkiksi Claude Codelle kaikkiin projekteihin:

```bash
cat ~/code/Testikirja/agents/CLAUDE_FI.md >> ~/.claude/CLAUDE.md
```

Ohje olettaa, että Testikirja on kloonattu kansioon `~/code/Testikirja`;
muuta polut, jos se on muualla. Kun haet uuden version, korvaa vanha kohta
tiedostossasi äläkä lisää toista perään.

## Rajoitukset

- **Yksi käyttäjä, yksi työkopio.** Testikirja kirjoittaa sen koneen
  työkansioon, jossa se pyörii, eikä commitoi itse. Tulokset päätyvät
  etärepoon vasta, kun joku commitoi ja pushaa ne omissa nimissään. Se ei
  kirjaa, kuka rastin tai huomion teki, joten jos samaa projektia testaa
  useampi henkilö, jokainen tarvitsee oman kopion ja commitoi ja pushaa itse.
- **Rasti tarkoittaa "tehty kerran".** `[x]` ei kerro, mille versiolle testi
  meni läpi. Tee testikierroksen valmistuttua commitille tagi ja avaa
  kriittiset testit uudelleen seuraavaa julkaisua varten.
- Ei kirjautumista: tarkoitettu lähiverkkoon. Älä avaa porttia internetiin —
  kuka tahansa verkossa voi muokata testitiedostoja.
- Huomioita ei voi muokata eikä poistaa käyttöliittymästä; tee se editorissa.
- Testi tunnistetaan rivinumerosta ja otsikosta. Jos tiedostoa muokataan
  samaan aikaan ja otsikko muuttuu, muokkaus hylätään ja sivu pyytää
  lataamaan uudelleen.

## Jatkokehitys: yhteistestaus

Useampi henkilö samassa projektissa, jokaisella oma GitHub-tunnus, ja
tulokset edelleen Markdown-tiedostossa gitissä (ei erillistä tietokantaa):

1. **Yksi yhteinen Testikirja** palvelimella, jolle kaikki pääsevät VPN:n
   kautta (esim. Tailscale tai WireGuard).
2. **Kuka teki:** nimi tai kirjautuminen, joka kirjataan rasteihin ja
   huomioihin, esim. `*28.11.2026 Nimi: teksti*`.
3. **Automaattinen commit ja push** testisession lopuksi tai muutaman
   minuutin välein: commitin tekijäksi rastin tehnyt henkilö, pushaajaksi
   yksi palvelutunnus.
4. **Haaran suojaus** sen mukaan: poikkeus palvelutunnukselle, tai se tekee
   muutoksistaan pull requestin.

Versiokohtaiset testiajot omine historioineen ja raportteineen vaatisivat
sen sijaan testienhallintatyökalun ja tietokannan; ne eivät kuulu tähän.

## Kehitys

```bash
python3 -m unittest discover -s tests
```
