# YouTube Shorts Automatisering — Setup Gids
## OnlinePubquizKopen.nl × GitHub Actions

**Kosten: €0/maand** | Volledig gratis | Draait automatisch in de cloud

---

## Overzicht

```
questions.csv (jij vult vragen in)
       ↓
GitHub Actions (ma/wo/vr 11:00 NL-tijd — automatisch)
       ↓
Python + FFmpeg (video renderen — gratis compute)
       ↓
Google TTS (Nederlandse voice-over — gratis)
       ↓
YouTube API (uploaden — gratis)
       ↓
questions.csv (status → "done", YouTube URL opgeslagen)
```

---

## Stap 1: GitHub repository aanmaken

1. Ga naar [github.com](https://github.com) en log in (of maak gratis account)
2. Klik op **New repository**
3. Naam: `pubquiz-shorts` (of iets anders)
4. Zet op **Private** (jouw vragen zijn dan niet zichtbaar)
5. Klik **Create repository**

---

## Stap 2: Bestanden uploaden

Upload alle bestanden uit de zip naar je repository:

```
pubquiz-shorts/
├── renderer.py          ← Video design engine
├── make_video.py        ← Hoofdscript
├── questions.csv        ← Jouw vragen (dit vul jij in)
├── fonts/
│   └── Montserrat-Variable.ttf
└── .github/
    └── workflows/
        └── make_shorts.yml   ← GitHub Actions schema
```

**Hoe uploaden:**
- Klik **Add file → Upload files** in je repository
- Sleep alle bestanden erin
- Klik **Commit changes**

---

## Stap 3: YouTube API instellen (eenmalig, ~15 minuten)

### 3a. Google Cloud project aanmaken
1. Ga naar [console.cloud.google.com](https://console.cloud.google.com)
2. Maak een nieuw project: **PubquizShorts**
3. Ga naar **APIs & Services → Library**
4. Zoek **YouTube Data API v3** → klik **Enable**

### 3b. OAuth credentials aanmaken
1. Ga naar **APIs & Services → Credentials**
2. Klik **Create Credentials → OAuth client ID**
3. Application type: **Desktop app**
4. Naam: **PubquizShorts**
5. Download het `client_secrets.json` bestand

### 3c. YouTube token genereren (eenmalig op je computer)
1. Installeer Python op je computer: [python.org/downloads](https://python.org/downloads)
2. Open terminal/command prompt
3. Voer uit:
   ```bash
   pip install google-auth-oauthlib google-api-python-client
   python make_video.py --auth
   ```
4. Er opent een browser → log in met je YouTube account → klik **Allow**
5. Er wordt een `youtube_token.json` bestand aangemaakt

### 3d. Token als GitHub Secret opslaan
1. Ga naar je GitHub repository → **Settings → Secrets and variables → Actions**
2. Klik **New repository secret**
3. Naam: `YOUTUBE_TOKEN`
4. Waarde: kopieer de volledige inhoud van `youtube_token.json`
5. Klik **Add secret**

---

## Stap 4: Vragen toevoegen

Open `questions.csv` in Excel of Google Sheets. Voeg rijen toe:

| Kolom | Uitleg | Voorbeeld |
|---|---|---|
| `topic` | Onderwerp (kort) | `WK 2026 Voetbal` |
| `question` | De vraag (Waar/Niet waar stelling) | `Het WK 2026 wordt gespeeld in 3 landen` |
| `answer` | `Waar` of `Niet waar` | `Waar` |
| `fun_fact` | Interessant feitje als uitleg | `Canada, VS en Mexico organiseren samen` |
| `video_title` | YouTube video titel | `WK 2026 Pubquiz Short` |
| `status` | `todo` = nog te doen, `done` = klaar | `todo` |
| `youtube_url` | Wordt automatisch ingevuld | *(leeg laten)* |

**Tip:** Sla altijd op als CSV (UTF-8) en commit naar GitHub.

---

## Stap 5: Automatisch schema

De workflow draait automatisch op:
- **Maandag** om 11:00 Nederlandse tijd
- **Woensdag** om 11:00 Nederlandse tijd  
- **Vrijdag** om 11:00 Nederlandse tijd

Per run wordt **één video** gegenereerd (de eerste rij met `status=todo`).

### Handmatig triggeren
Ga naar je repository → **Actions → Maak YouTube Short → Run workflow**

---

## Stap 6: Resultaten bekijken

Na elke run:
1. Ga naar **Actions** in je repository om de log te zien
2. De `questions.csv` wordt automatisch bijgewerkt: `status=done` + YouTube URL
3. De video staat live op je YouTube kanaal

---

## Veelgestelde vragen

**Hoeveel videos kan ik per maand maken?**
GitHub Actions geeft 2.000 gratis minuten per maand. Eén video renderen duurt ~3-5 minuten. Dat zijn ~400-600 videos per maand — ruim voldoende voor 3x per week.

**Wat als de YouTube token verloopt?**
Google OAuth tokens verlopen na 6 maanden inactiviteit. Herhaal dan stap 3c en 3d.

**Kan ik meerdere videos per dag uploaden?**
Ja — pas het cron schema aan in `make_shorts.yml`. YouTube staat maximaal 6 uploads per dag toe via de gratis API.

**Kan ik het design aanpassen?**
Ja — alle kleuren, lettergroottes en layout zijn te vinden in `renderer.py`. De merkkleur (terracotta) is `ACCENT = (196, 98, 45)`.

---

## Kosten overzicht

| Tool | Kosten |
|---|---|
| GitHub Actions | Gratis (2.000 min/maand) |
| Google TTS (voice-over) | Gratis |
| YouTube Data API | Gratis |
| Google Cloud (OAuth) | Gratis |
| **Totaal** | **€0/maand** |
