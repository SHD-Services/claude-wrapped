---
name: claude-wrapped
description: Maakt een "Claude Wrapped" in de stijl van Spotify Wrapped van jouw jaar met Claude Code en git, als LinkedIn-carrousel (pdf) plus een deelbare samenvattingskaart (png). Gebruik deze skill zodra iemand vraagt om "mijn Claude Wrapped", "maak mijn Wrapped", "Wrapped van mijn jaar", "jaaroverzicht van wat ik met Claude deed" of vergelijkbaar.
---

# Claude Wrapped

Je maakt voor de gebruiker een Wrapped van zijn jaar: hoeveel uur hij met Claude Code werkte, hoe vaak hij werk opsloeg in git, zijn topprojecten, zijn drukste dag, zijn laatste nachtelijke bericht en zijn bouwpersoonlijkheid. Alles wordt lokaal berekend. Er gaat niets naar internet behalve het laden van de lettertypes.

## Stappen

1. **Cijfers verzamelen.** Draai `python3 <skillmap>/scripts/verzamel.py wrapped-stats.json` in een werkmap (bijvoorbeeld `~/Downloads/claude-wrapped`). Dit leest `~/.claude/projects` en de git-repo's onder de thuismap en schrijft `wrapped-stats.json`.

2. **Laat de gebruiker de cijfers zien** in een korte, leuke samenvatting en vertel eerlijk wat de beperkingen zijn:
   - Claude Code bewaart sessies standaard ongeveer 30 dagen, dus de uren zijn meestal alleen de laatste maand.
   - De uren zijn een schatting: tijd tussen berichten die minder dan 10 minuten uit elkaar liggen.

3. **Stel deze vragen** (één bericht, allemaal optioneel):
   - Welke naam moet op de cover?
   - Staan er projectnamen in de topprojecten die niet openbaar mogen (bijvoorbeeld klantnamen)? Welke andere naam wil je dan, of moet het project eruit?
   - Wil je een soundtrack-slide? Noem dan je topnummer (met artiest en hoe vaak, mag een grap zijn) en je toppodcast.
   - Klopt de bouwpersoonlijkheid, of wil je zelf een titel?

4. **Schrijf `wrapped-extra.json`** in dezelfde werkmap, alleen met de velden die de gebruiker gaf:
   ```json
   {
     "naam": "Voornaam Achternaam",
     "projectnamen": {"klant-x-repo": "Klantproject"},
     "verberg_projecten": ["privé-project"],
     "nummer": "Titel", "nummer_sub": "Artiest, 57 keer",
     "podcast": "Naam podcast",
     "persoonlijkheid": "De Nachtbouwer", "persoonlijkheid_uitleg": "Eén zin waarom."
   }
   ```

5. **Maak de Wrapped:** `python3 <skillmap>/scripts/maak.py wrapped-stats.json wrapped-extra.json .`
   Dit maakt `Claude Wrapped <jaar>.pdf` (de carrousel) en `Claude Wrapped <jaar> - kaart.png` (de deelbare kaart). Er is Chrome, Edge, Brave of Chromium nodig. Is die er niet, dan staat er een html-bestand dat de gebruiker in de browser kan afdrukken als pdf.

6. **Lever op:** noem de twee bestanden en geef de tip: upload de pdf op LinkedIn als document, dan wordt het een carrousel. De png is voor een story of WhatsApp.

## Regels
- Verzin geen cijfers. Ontbreekt iets (bijvoorbeeld geen git), laat die slide dan weg of zeg het eerlijk.
- Laat de gebruiker altijd eerst de projectnamen zien voordat je de pdf maakt: klantnamen horen niet ongevraagd op LinkedIn.
- Lees nooit bestanden buiten `~/.claude/projects` en git-logs, en stuur niets naar een server.
