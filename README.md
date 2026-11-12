# Sulkapalloseura

Sovelluksessa käyttäjät voivat etsiä peliseuraa sulkapalloon. Ilmoituksessa kerrotaan, missä ja milloin pelivuoro on sekä kuinka monta pelaajaa tarvitaan.

## Toiminnot

- Käyttäjä voi luoda tunnuksen, kirjautua sisään ja kirjautua ulos.
- Kirjautunut käyttäjä voi lisätä pelivuoroilmoituksen ja muokata sekä poistaa omia ilmoituksiaan.
- Kaikki käyttäjät voivat nähdä kaikkien lisäämät ilmoitukset ja niiden lisätiedot.
- Ilmoituksia voi etsiä hakusanalla otsikon, pelipaikan tai kuvauksen perusteella.
- Muut käyttäjät eivät voi muokata tai poistaa toisen käyttäjän ilmoituksia.

## Sovelluksen asennus ja käynnistäminen

Sovellus käyttää Pythonia (suositus 3.12), Flaskia ja SQLite-tietokantaa. Muita erikseen asennettavia Python-kirjastoja ei tarvita. Seuraavat komennot on tarkoitettu macOS:lle ja Linuxille; Windowsin venv-aktivointi on eri.

1. Lataa repositorio ja siirry sen kansioon:

   ```bash
   git clone https://github.com/JuusoHY/sulkapalloseura2026.git
   cd sulkapalloseura2026
   ```


2. Luo ja aktivoi virtuaaliympäristö sekä asenna Flask:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install flask
   ```

3. Luo SQLite-tietokanta `schema.sql`-tiedostosta:

   ```bash
   python3 init_db.py
   ```

   Vaihtoehtoisesti voit luoda tietokannan SQLite-komentorivityökalulla:

   ```bash
   sqlite3 database.db < schema.sql
   ```

4. Käynnistä sovellus:

   ```bash
   flask run --debug
   ```

5. Avaa selaimessa <http://127.0.0.1:5000/>.

Tietokantatiedosto `database.db` muodostetaan paikallisesti, eikä sitä lisätä GitHubiin. Jos haluat aloittaa testauksen puhtaalta pöydältä, sammuta sovellus, poista `database.db` ja suorita `python3 init_db.py` uudelleen. Tämä poistaa kaikki aiemmat tiedot.

Windowsin PowerShellissä virtuaaliympäristön voi aktivoida komennolla `.venv\Scripts\Activate.ps1`. Python-komentona voi käyttää `python` ja käynnistykseen `python -m flask run --debug`.

## Sovelluksen testaaminen

1. Luo tunnus sivulla **Luo tunnus** (salasana vähintään 8 merkkiä).
2. Kirjaudu tunnuksellasi sisään.
3. Valitse **Lisää pelivuoro** ja luo ilmoitus, esimerkiksi *Kaksinpeli Kumpulassa*, *Kumpula UniSport*, päivä, aika ja pelaajamäärä.
4. Katso ilmoituksen tietosivu, muokkaa ilmoitusta ja kokeile etusivulla hakua sanalla *Kumpula*.
5. Luo toinen käyttäjätunnus ja tarkista, että kaikki näkevät ilmoituksen, mutta vain alkuperäinen kirjoittaja voi muokata tai poistaa sitä.
6. Kirjaudu takaisin ensimmäisellä tunnuksella, poista ilmoitus ja tarkista, ettei se enää näy hakutuloksissa.

Automaattiset perustestit voi ajaa komennolla:

```bash
python3 -m unittest discover -s tests -v
```

## Toteutus

- Python + Flask, HTML-sivupohjat ja itse kirjoitettu CSS
- SQLite, suorat SQL-kyselyt (`db.py`), ei ORM-kirjastoa
- Ei JavaScriptiä
- Salasanat tallennetaan hash-muodossa; lomakkeissa on CSRF-suojaus ja syötteet tarkastetaan palvelimella

## Jatkokehitys

Myöhempiin välipalautuksiin on suunniteltu käyttäjäsivut, tietokantaan tallennetut pelipaikka- ja tasoluokittelut sekä ilmoituskohtaiset viestit. Nämä eivät vielä kuulu tähän versioon.
