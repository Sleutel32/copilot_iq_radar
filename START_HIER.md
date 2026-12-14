# Start hier: Copilot & IQ Radar op GitHub Pages

Dit pakket is ingericht voor **uitsluitend GitHub**: GitHub Pages toont de site en GitHub Actions haalt elke dag nieuwe berichten op en publiceert de site. Google Sites is niet nodig.

## 1. Maak een repository
1. Log in op https://github.com.
2. Klik rechtsboven op **+** > **New repository**.
3. Repository name: `copilot-iq-radar`.
4. Kies **Public** (vereist voor GitHub Pages op een gratis persoonlijk account).
5. Vink **Add a README file** aan zodat `main` meteen bestaat. Klik **Create repository**.

## 2. Upload de bestanden
1. Pak `Copilot_IQ_Radar_GitHub_Pages.zip` eerst uit op je computer. **Upload de ZIP niet als één bestand.**
2. Open je repository, kies **Add file > Upload files**.
3. Upload `index.html`, `data.json`, `update.py`, `enrich.py`, `START_HIER.md` en `.nojekyll`. Klik **Commit changes**.
4. Maak de workflow via GitHub: kies **Add file > Create new file** en typ als bestandsnaam exact `.github/workflows/daily.yml`. Kopieer de volledige inhoud van het meegeleverde `.github/workflows/daily.yml` in het tekstvak en klik **Commit changes**. Zo weet je zeker dat de verborgen `.github`-map goed terechtkomt.

## 3. Activeer GitHub Pages
1. Open je repository: **Settings > Pages**.
2. Onder **Build and deployment > Source** kies **GitHub Actions** (dus NIET Deploy from a branch).
3. Sla op indien GitHub dat vraagt.

## 4. Controleer rechten
1. Open **Settings > Actions > General**.
2. Onder **Workflow permissions** kies **Read and write permissions** en sla op.
3. Als de instelling niet beschikbaar is, controleer je of je beheerrechten hebt. De workflow heeft `contents: write`, `pages: write` en `id-token: write` nodig.

## 5. Start de eerste update
1. Open tabblad **Actions**.
2. Kies links **Update and publish Copilot IQ Radar**.
3. Klik **Run workflow**, selecteer `main`, klik nogmaals **Run workflow**.
4. Open de run en controleer of alle stappen groen worden. Bij fouten open je **Refresh news sources** voor de melding.
5. Ga naar **Settings > Pages**. Hier staat na een succesvolle deployment de gepubliceerde URL, doorgaans `https://JOUW-GEBRUIKERSNAAM.github.io/copilot-iq-radar/`.
6. Open de site en controleer of er berichten staan. Controleer bij twijfel het bestand `data.json` in je repository, vooral `sources_ok` en `sources_failed`.

## 6. Dagelijks gebruik
- De workflow draait dagelijks om **05:17 UTC** (in Nederland doorgaans 06:17 wintertijd of 07:17 zomertijd). GitHub kan geplande taken vertragen.
- De knop **Verversen** op de website haalt de laatst gepubliceerde gegevens op. Met **Actions > Run workflow** start je echt een nieuwe bronupdate.
- Afvinken, volglijst en persoonlijke tenantmarkeringen blijven lokaal in dezelfde browser. Gebruik **Exporteer** voor back-ups.
- Browsermeldingen verschijnen alleen onder de beperkingen van de browser; geen push als de site gesloten is.
- Nederlandstalige samenvattingen vereisen optioneel een Azure AI Translator-resource met secrets `AZURE_TRANSLATOR_KEY` en `AZURE_TRANSLATOR_REGION` in **Settings > Secrets and variables > Actions**. Zonder Azure worden oorspronkelijke Engelstalige samenvattingen getoond.

## Problemen oplossen
- **404:** controleer **Settings > Pages**, wacht tot de deploy klaar is en controleer dat `index.html` in de hoofdmap staat.
- **0 berichten:** controleer de eerste Actions-run. De externe Microsoft- en communityfeeds zijn afhankelijk van hun actuele beschikbaarheid; `sources_failed` vertelt welke mislukten. De bundel bevat bewust geen verzonnen nieuws.
- **Workflow ontbreekt:** controleer dat het bestand precies `.github/workflows/daily.yml` heet op branch `main`.
- **Permission denied bij push:** stel **Settings > Actions > General > Workflow permissions** in op **Read and write**.
- **Deploy mislukt:** kies **Settings > Pages > Source: GitHub Actions**, en start de workflow opnieuw.
- **Geen vertalingen:** stel Azure Translator in of gebruik de originele samenvattingen.

## Privacy en betrouwbaarheid
GitHub Pages is openbaar. Upload geen interne bedrijfsinformatie of secrets. Status 'Inzetbaar' is je eigen markering, geen automatische controle van je Microsoft-tenant. Externe feed-endpoints moeten na de eerste publicatie gecontroleerd worden.
