# Sulkapalloseura

Sulkapalloseura on Flaskilla ja SQLite-tietokannalla tehty sovellus sulkapallopelikavereiden etsimiseen. Sovelluksen käyttöliittymä on suomenkielinen. JavaScriptiä tai erillisiä CSS-kirjastoja ei käytetä.

## Toiminnot

- Käyttäjä voi rekisteröityä, kirjautua sisään ja kirjautua ulos.
- Kirjautunut käyttäjä voi lisätä pelivuoroilmoituksia sekä muokata ja poistaa omiaan.
- Kaikki voivat selata ilmoituksia ja hakea niitä otsikon, pelipaikan tai kuvauksen perusteella.
- Jokaisen ilmoituksen kirjoittajan nimeä painamalla avautuu käyttäjäsivu, jossa näkyvät ilmoitusten määrä ja käyttäjän julkaisemien ilmoitusten lista.
- Ilmoitukseen voi liittää yhden tai useamman pelipaikka- ja taitotasoluokittelun. Vaihtoehdot ovat tietokannassa.
- Kirjautunut käyttäjä voi lähettää viestejä toisen käyttäjän ilmoitukseen. Viestit näkyvät ilmoitussivulla kirjoittajan nimellä.
- Ilmoituksen muokkaaminen ja poistaminen on mahdollista vain sen kirjoittajalle. Lomakkeet sisältävät CSRF-suojauksen.

## Asennus ja käynnistys Windows PowerShellissä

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

Jos tietokanta on luotu vanhemmalla sovellusversiolla, aja **kerran**:

```powershell
.\.venv\Scripts\python.exe migrate_v4.py
```

`migrate_v4.py` lisää uudet taulut vanhaan tietokantaan eikä tyhjennä käyttäjiä tai ilmoituksia. Ennen päivitystä on hyvä ottaa `database.db`-tiedostosta varmuuskopio. `init_db.py` luo tietokannan vain, jos sitä ei vielä ole. Tietokantatiedostoa ei tallenneta Gitiin.

## Sovelluksen testaaminen

1. Luo käyttäjä, kirjaudu sisään ja julkaise pelivuoro.
2. Valitse julkaisemisen yhteydessä esimerkiksi **Kumpula UniSport** ja **Aloittelija**. Tarkista, että luokittelut näkyvät ilmoituksen sivulla.
3. Avaa ilmoittajan käyttäjäsivu nimeä klikkaamalla. Tarkista ilmoitusten lukumäärä ja ilmoituslista.
4. Luo toinen tunnus (kirjaudu ensin ulos), avaa ensimmäisen käyttäjän ilmoitus ja lähetä siihen viesti. Tarkista viestin näkyminen ilmoitussivulla.
5. Tarkista, ettei toinen käyttäjä voi muokata eikä poistaa ensimmäisen ilmoitusta.
6. Kokeile hakua. Muokkaa sitten ilmoituksen luokitteluja ja tarkista, että muutokset näkyvät.
7. Kokeile virheellisiä lomakearvoja sekä puuttuvaa CSRF-tunnistetta. Virhetilanteissa tietojen ei tule tallentua.

Automaattiset testit:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Toteutus

Python, Flask, SQLite, Jinja/HTML ja itse tehty CSS. Tietokantaa käytetään parametrisoiduilla SQL-kyselyillä ilman ORM-kirjastoa. Koodissa tietokohteisiin liittyvät SQL-kyselyt on eriytetty moduuleihin `announcements.py`, `users.py`, `classifications.py` ja `comments.py`.
