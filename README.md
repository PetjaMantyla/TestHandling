# Testikirja

Käsin ajettavien testien läpikäynti puhelimella. Testikirja etsii
projektihakemistosta kaikki `TESTIT.md`- ja `tests.md`-tiedostot, näyttää
testit listana ja kirjoittaa rastit ja päivätyt huomiot **suoraan samaan
tiedostoon**. Tulokset kulkevat siis versionhallinnassa koodin mukana, eikä
erillistä tietokantaa ole.

Tiedostomuoto: [MUOTO.md](MUOTO.md). Vaatii vain Pythonin (3.10+, pelkkä
standardikirjasto) tai Dockerin.

> **In English:** a phone-friendly checklist for manual tests. It finds the
> `TESTIT.md` and `tests.md` files in your projects, shows the tests as a list
> and writes checkmarks and dated notes back into the same Markdown file, so
> the results stay in version control with the code. The UI and the file
> format are in Finnish.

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
väärästä päivämäärämuodosta.

## Rajoitukset

- Ei kirjautumista: tarkoitettu lähiverkkoon. Älä avaa porttia internetiin —
  kuka tahansa verkossa voi muokata testitiedostoja.
- Huomioita ei voi muokata eikä poistaa käyttöliittymästä; tee se editorissa.
- Testi tunnistetaan rivinumerosta ja otsikosta. Jos tiedostoa muokataan
  samaan aikaan ja otsikko muuttuu, muokkaus hylätään ja sivu pyytää
  lataamaan uudelleen.

## Kehitys

```bash
python3 -m unittest discover -s tests
```
