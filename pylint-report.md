# Pylint-raportti

## Tarkastus

Tarkastus suoritettiin 11.12.2026 Windows ARM64 -ympäristössä. Käytössä olivat
Python 3.14.10 ja Pylint 4.2.0. Pylint asennettiin erilliseen
`.venv-lint`-kehitysympäristöön, eikä sitä tarvita sovelluksen käyttämiseen.

Tarkastus kattoi sovelluksen, tietokantamoduulit, alustus- ja
päivitysohjelmat, testidatan luonti- ja mittausohjelmat sekä automaattiset testit.

Käytetty komento (PowerShell, projektin juurihakemistossa):

```powershell
.\.venv-lint\Scripts\python.exe -m pylint --reports=n app.py announcements.py classifications.py comments.py db.py users.py init_db.py migrate_v4.py migrate_final.py seed.py benchmark.py tests/test_app.py tests/test_v4.py
```

## Pylintin tulos

```text
************* Module test_app
tests\test_app.py:19:23: R1732: Consider using 'with' for resource-allocating operations (consider-using-with)
************* Module test_v4
tests\test_v4.py:20:23: R1732: Consider using 'with' for resource-allocating operations (consider-using-with)

----------------------------------------------------------------------
Your code has been rated at 9.97/10 -- below fail-under threshold (10)
```

Pylintin tulos oli 9,97/10. Tarkastuksessa tuli kaksi samaan asiaan liittyvää
R1732-huomautusta. Pylintin ilmoittama hyväksymisraja oli 10/10.

## Jäljelle jääneiden huomautusten perustelut

### R1732: consider-using-with

Huomautukset koskevat tiedostojen `tests/test_app.py` ja `tests/test_v4.py`
`setUp()`-metodeissa luotavia `tempfile.TemporaryDirectory()`-olioita.

Väliaikaisen hakemiston pitää olla käytettävissä koko yksittäisen testin ajan,
ei vain `setUp()`-metodin suorituksen aikana. Hakemistoon luodaan testin
SQLite-tietokanta. Olio säilytetään testiluokan `self.tempdir`-attribuutissa.
`tearDown()` palauttaa alkuperäisen tietokantapolun ja kutsuu
`self.tempdir.cleanup()`-metodia testin jälkeen. Jos väliaikainen hakemisto
luotaisiin tavallisen `with`-lohkon sisällä `setUp()`-metodissa, se poistettaisiin
liian aikaisin, ennen varsinaisen testin suorittamista.

Huomautukset jätettiin korjaamatta, koska resurssin elinkaari on tarkoituksella
jaettu testin alustus- ja purkumetodien kesken. Huomautukset eivät koske
sovelluksen varsinaista palvelinkoodia. Mahdollisena jatkokehityksenä testien
resurssien siivouksen voisi rekisteröidä `unittest`-kirjaston `addCleanup()`- tai
`enterContext()`-menetelmällä, jolloin siivous toimisi myös `setUp()`-metodin
epäonnistuessa. Nykyisen toteutuksen kaikki yhdeksän automaattista testiä
menivät läpi tarkastetulla versiolla.

Huomautuksia ei piilotettu muuttamalla Pylintin asetuksia.
