# Testitiedoston vakiomuoto

*In English: [FORMAT.md](FORMAT.md)*

Jokaisen projektin käsin ajettavat testit ovat yhdessä Markdown-tiedostossa,
jonka nimi on `TESTIT.md` tai `tests.md` (kirjainkoolla ei väliä). Testikirja
löytää tiedoston mistä tahansa projektin hakemistosta ja kirjoittaa rastit ja
huomiot suoraan siihen, joten tulokset kulkevat versionhallinnassa koodin
mukana.

Tarkista tiedosto: `python3 testikirja.py tarkista polku/TESTIT.md`

## Säännöt

1. **Yksi testi = yksi valintaruutu.** Rivi alkaa `- [ ]` (avoin) tai `- [x]`
   (tehty). Muut listat ja kappaleet ovat taustaa eivätkä testejä.
2. **Rasti vain ajetulle testille.** `[x]` tarkoittaa, että testi on ajettu
   oikealla raudalla tai palvelimella ja tulos vastasi odotusta. Jos tulos
   poikkesi, ruutu jää tyhjäksi ja poikkeama kirjataan huomioksi.
3. **Otsikko lihavoituna**, jos testin kuvaus on pidempi kuin rivi:
   `- [ ] **Nimi.** Kuvaus jatkuu…`. Ilman lihavointia koko rivi on otsikko.
4. **Laitevaatimus hakasulkeisiin** otsikon alkuun, jos testit vaativat eri
   rautaa: `- [ ] **[TI] Heartbeat.** …`. Merkinnät selitetään tiedoston
   alussa. Testikirja suodattaa niiden mukaan.
5. **Ryhmittely otsikoilla** `##` ja `###`. `#` on tiedoston nimi.
6. **Vaiheet numeroituna, odotettu tulos valintaruutuna** sen alla, kun testi
   on toimenpide + tarkistus. Testikirja näyttää vaiheen testin yhteydessä:

   ```markdown
   1. Avaa puhelimella valikosta **Asetukset**.
      - [ ] Asetukset mahtuvat ruudulle ilman vaakavieritystä.
   ```

7. **Jatkorivit sisennetään** testirivin tekstin kohdalle (tavallisesti
   6 välilyöntiä `- [ ] `:n jälkeen). Tyhjä rivi päättää testin.
8. **Huomio on kursivoitu, päivätty rivi testin alla:**

   ```markdown
   - [ ] **[TI] Sarjaväylä kaapelin yli.** Ohjain näyttää yhteyden…
         *25.11.2026: yhteys toimii, CRC-virheitä 0.*
   ```

   Päivämäärä muodossa `p.k.vvvv`. Huomio voi jatkua usealle riville, kunhan
   loppuu `*`-merkkiin. Lihavointi (`**…**`) huomion sisällä on sallittu.
   Testikirja lisää huomiot tässä muodossa; käsin kirjoitettu samanlainen
   huomio näkyy samalla tavalla.

9. **Tausta osion alussa.** Otsikon alla olevat tavalliset kappaleet (ei
   listoja, taulukoita, sisennettyjä rivejä eikä vaakaviivoja `---`) ovat osion taustaa. Testikirja
   näyttää ne jokaisen osion testin **ⓘ Tausta** -napin takana. Kirjoita sinne,
   mitä testi tarkistaa ja miksi: mikä vika korjattiin, missä commitissa,
   millä tiedoilla se on jo kokeiltu ja mitä on vielä kokeilematta. Kuittaajan
   pitää pystyä päättämään tulos ilman muistikuvia.

10. **Valmis, kun.** Jokaisella osiolla, jossa on avoimia testejä, on taustassa
    kappale, joka alkaa `**Valmis, kun:**`. Se kertoo:
    - mitä täsmälleen pitää nähdä, jotta testi menee läpi, ja milloin tulos on
      hylätty;
    - millä datalla testi tehdään (testikopio vai tuotanto) ja mitä
      tuotannossa saa muuttua;
    - mitä testin jälkeen siivotaan.

    Testikirja näyttää kohdan aina näkyvissä osion alussa ja huomion
    kirjoitusikkunassa. `tarkista` mainitsee osiot, joilta se puuttuu. Jos
    testin tulos näkyy jo tuotannon datasta, kirjaa se päivättynä huomiona
    todisteineen (esim. nimikenumerot ja päivä).

11. **Automaattisten testien katselmointi.** Projektin automaattiset testit
    kuvataan samassa tiedostossa katselmoitaviksi omassa `##`-osiossaan (esim.
    `## Automaattiset testit`). Jokainen testitiedosto tai muu
    testikokonaisuus on oma `###`-osionsa, jossa on kolme nimettyä kappaletta
    ja yksi `[AUTO]`-testi:

    ```markdown
    ### tests/routes/test_fill.py – täyttösivu (6 testiä)

    **Miksi:** mitä vikaa testit estävät ja miksi se on tärkeää.

    **Menetelmä:** mitä testataan ja miten: aineisto, apuvälineet ja mitä
    jätetään testaamatta.

    **Valmis, kun:** milloin katselmoija hyväksyy testit.

    - [ ] **[AUTO] Katselmoitu.** Kuvaus vastaa testejä, ja ne tarkistavat
          oikeat asiat.
    ```

    Testikirja näyttää `[AUTO]`-testit omalla *Automaattiset*-välilehdellään
    ja nimetyt kappaleet osion alussa. Rasti tarkoittaa, että katselmoija on
    lukenut kuvauksen ja hyväksyy testit sellaisinaan. Kun testit muuttuvat
    niin, ettei kuvaus enää pidä, kuvaus päivitetään ja katselmointi avataan
    uudelleen. Kappaleita **Miksi:** ja **Menetelmä:** voi käyttää myös
    käsitestien osioissa.

12. **Ehdotukset.** Minkä tahansa testin alle voi kirjoittaa ehdotuksen:
    `*1.12.2026: Ehdotus (muutos): teksti*` (tai `kehitys` tai `poisto`).
    Testikirjan **✎ Ehdotus** -nappi kirjoittaa sen. Kun ehdotus on
    käsitelty, sen alle kirjoitetaan huomio
    `*2.12.2026: Käsitelty: mitä tehtiin (commit).*`. `tarkista` kertoo
    käsittelemättömät ehdotukset.

## Esimerkki

```markdown
# Projekti – Testit

| Merkintä | Vaatii |
|---|---|
| **[SIM]** | Pelkkä ohjelma, simulointi |
| **[RAUTA]** | Kortti kytkettynä |

## A. Yhteys

**Valmis, kun:** pakettilaskuri kasvaa 10 minuutin ajon ajan eikä
CRC-virheitä kerry. Ajetaan testikortilla; tuotantolaitteeseen ei kosketa.

- [x] **[RAUTA] Paketit menevät perille.** Diagnostiikassa vastaanotettujen
      määrä kasvaa eikä CRC-virheitä kerry.
      *25.11.2026: 699 pakettia, 0 virhettä.*
- [ ] **[SIM] Aikakatkaisu.** Pakota aikakatkaisu: tila vaihtuu vikaan.

## B. Puhelinnäkymä

1. Avaa sivu puhelimella.
   - [ ] Valikko mahtuu ruudulle ilman vaakavieritystä.
```
