# Sulkapalloseura

Sulkapalloseura on Flaskilla ja SQLite-tietokannalla tehty sovellus sulkapallopelikavereiden etsimiseen. Sovelluksen käyttöliittymä on suomenkielinen. JavaScriptiä tai erillisiä CSS-kirjastoja ei käytetä.

## Toiminnot

- Käyttäjä voi rekisteröityä, kirjautua sisään ja kirjautua ulos.
- Kirjautunut käyttäjä voi lisätä pelivuoroilmoituksia sekä muokata ja poistaa omiaan.
- Kaikki voivat selata ilmoituksia ja hakea niitä otsikon, pelipaikan tai kuvauksen perusteella. Etusivu, hakutulokset ja käyttäjien ilmoituslistat on sivutettu 12 ilmoituksen sivuihin.
- Jokaisen ilmoituksen kirjoittajan nimeä painamalla avautuu käyttäjäsivu, jossa näkyvät ilmoitusten määrä ja käyttäjän julkaisemien ilmoitusten lista.
- Ilmoitukseen voi liittää yhden tai useamman pelipaikka- ja taitotasoluokittelun. Vaihtoehdot ovat tietokannassa.
- Kirjautunut käyttäjä voi lähettää viestejä toisen käyttäjän ilmoitukseen. Viestit näkyvät ilmoitussivulla kirjoittajan nimellä.
- Ilmoituksen muokkaaminen ja poistaminen on mahdollista vain sen kirjoittajalle. Lomakkeet sisältävät CSRF-suojauksen.

## Asennus ja käynnistys Windows PowerShellissä

Suositeltu Python-versio on 3.12. Sovelluksen voi käynnistää myös uudemmalla Python 3 -versiolla.

```powershell
# Lataa projekti, jos sitä ei ole jo koneella.
git clone https://github.com/JuusoHY/sulkapalloseura2026.git
cd sulkapalloseura2026

py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install flask
.\.venv\Scripts\python.exe init_db.py
.\.venv\Scripts\python.exe -m flask run --debug
```

Avaa selaimessa http://127.0.0.1:5000/.

Linuxilla ja macOS:llä virtuaaliympäristön luonti ja käynnistäminen:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install flask
.venv/bin/python init_db.py
.venv/bin/python -m flask run --debug
```

Muissa alla olevissa komennoissa käytä Linuxilla ja macOS:llä vastaavasti
`.venv/bin/python` Windowsin Python-polun sijaan.

Jos tietokanta on luotu vanhemmalla sovellusversiolla, aja **kerran**:

```powershell
.\.venv\Scripts\python.exe migrate_v4.py
.\.venv\Scripts\python.exe migrate_final.py
```

`migrate_v4.py` lisää luokittelu- ja viestitaulut, ja `migrate_final.py` lisää käyttäjäsivun indeksin. Kumpikaan ei tyhjennä käyttäjiä tai ilmoituksia. Ennen päivitystä on hyvä ottaa `database.db`-tiedostosta varmuuskopio. `init_db.py` luo tietokannan vain, jos sitä ei vielä ole. Tietokantatiedostoa ei tallenneta Gitiin.

## Sovelluksen testaaminen

1. Luo käyttäjä, kirjaudu sisään ja julkaise pelivuoro.
2. Valitse julkaisemisen yhteydessä esimerkiksi **Kumpula UniSport** ja **Aloittelija**. Tarkista, että luokittelut näkyvät ilmoituksen sivulla.
3. Avaa ilmoittajan käyttäjäsivu nimeä klikkaamalla. Tarkista ilmoitusten lukumäärä ja ilmoituslista.
4. Luo toinen tunnus (kirjaudu ensin ulos), avaa ensimmäisen käyttäjän ilmoitus ja lähetä siihen viesti. Tarkista viestin näkyminen ilmoitussivulla.
5. Tarkista, ettei toinen käyttäjä voi muokata eikä poistaa ensimmäisen ilmoitusta.
6. Kokeile hakua. Muokkaa sitten ilmoituksen luokitteluja ja tarkista, että muutokset näkyvät.
7. Kokeile virheellisiä lomakearvoja sekä puuttuvaa CSRF-tunnistetta. Virhetilanteissa tietojen ei tule tallentua.
8. Lisää vähintään 13 ilmoitusta ja kokeile sivutusta etusivulla, haussa ja profiilissa. Hakusanan tulee säilyä sivua vaihdettaessa.
9. Kirjoita kuvaukseen ja viestiin useita rivejä. Tarkista, että rivinvaihdot näkyvät.

Automaattiset testit:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Toteutus

Python, Flask, SQLite, Jinja/HTML ja itse tehty CSS. Tietokantaa käytetään parametrisoiduilla SQL-kyselyillä ilman ORM-kirjastoa. Koodissa tietokohteisiin liittyvät SQL-kyselyt on eriytetty moduuleihin `announcements.py`, `users.py`, `classifications.py` ja `comments.py`.

## Suuren tietomäärän käsittely

Tehokkuustesti luo erillisen väliaikaisen tietokannan, eikä muuta sovelluksen
`database.db`-tiedostoa. Mittaus vertailee käyttäjäsivun muodostamisaikaa
käyttäjäindeksin kanssa ja ilman sitä. Mittausohjelma ei ole osa palvelimen
normaalia toimintaa.

```powershell
.\.venv\Scripts\python.exe benchmark.py --write-readme
```

Saman testidatan voi luoda myös erikseen esimerkiksi tiedostoon `benchmark.db`:

```powershell
.\.venv\Scripts\python.exe seed.py --database benchmark.db --users 1000 --announcements 100000
```

`seed.py` ei ylikirjoita olemassa olevaa tietokantaa. Keinotekoiset käyttäjät
eivät ole kirjautumiseen tarkoitettuja tilejä.

<!-- benchmark-start -->

Testi suoritettiin erillisellä automaattisesti luodulla SQLite-tietokannalla.
Tietokannassa oli 1000 käyttäjää, 100000 ilmoitusta,
200000 luokitteluvalintaa ja 10000 viestiä.
Testidata on toistettavissa tiedostolla `seed.py`.

Testattu sivu: käyttäjän 1 profiilisivu (`/users/1?page=1`). Sivulla näytetään
ilmoitusten kokonaismäärä ja enintään 12 ilmoitusta. Mittaus tehtiin
Flaskin testiasiakkaalla koko HTTP-vastauksen muodostamisesta (SQL-kyselyt ja
HTML-sivupohja mukaan lukien), ilman selaimen tai verkkoyhteyden viivettä.
Kummassakin tilanteessa tehtiin 5 lämmityspyyntöä ja 30 mitattua
pyyntöä. Taulukon ajat ovat mediaaneja.

| Indeksi | Sivun muodostamisaika |
| --- | ---: |
| Ilman käyttäjäindeksiä | 22.979 ms |
| Käyttäjäindeksin kanssa | 0.962 ms |

Indeksi `idx_announcements_user_date` on määritelty sarakkeille
`(user_id, play_date, play_time, id DESC)`. Se auttaa hakemaan käyttäjän
ilmoituksia suoraan oikeassa järjestyksessä ja laskemaan ilmoitusten määrän.
Muut indeksit pysyivät molemmissa mittauksissa samoina.

Ilman indeksiä / indeksin kanssa -aikojen suhde: 23.89.
Yli yhden oleva suhde tarkoittaa, että sivun muodostaminen nopeutui.
Molemmilla kerroilla palvelimen palauttama HTML oli sama.

SQLite `EXPLAIN QUERY PLAN`:

- Ilman indeksiä: `SCAN announcements; USE TEMP B-TREE FOR ORDER BY`
- Indeksin kanssa: `SEARCH announcements USING INDEX idx_announcements_user_date (user_id=?)`

Mittausympäristö: Windows ARM64,
Python 3.14.10, SQLite 3.50.4.
Ajat kuvaavat tätä testiä ja vaihtelevat koneen ja kuormituksen mukaan.

<!-- benchmark-end -->

## Pylint

Pylint on kehitystyökalu eikä sovelluksen käytön edellytys. Lopullisen koodin
Pylint-tulokset ja mahdollisten ilmoitusten perustelut kirjataan tiedostoon
`pylint-report.md`.
