# Claude Wrapped

Je eigen Spotify Wrapped, maar dan van je jaar met Claude Code. Je krijgt een LinkedIn-carrousel (pdf) en een deelbare kaart (png) met onder meer:

- hoeveel uur je met Claude Code werkte
- hoe vaak je werk opsloeg in git
- je topprojecten, je drukste dag en je laatste nachtelijke bericht
- je bouwpersoonlijkheid (en als je wilt je soundtrack)

Alles wordt lokaal berekend op je eigen computer. Er gaat niets naar een server.

## Installeren (Claude Code)

```bash
git clone https://github.com/SHD-Services/claude-wrapped.git
mkdir -p ~/.claude/skills
cp -R claude-wrapped/claude-wrapped ~/.claude/skills/
```

Start daarna Claude Code en typ: **Maak mijn Claude Wrapped**

Nodig: Python 3, git, en Chrome, Edge, Brave of Chromium voor de pdf.

## Goed om te weten

- Claude Code bewaart je sessies standaard ongeveer 30 dagen. De uren gaan dus meestal over de laatste maand. Git-commits tellen wel het hele jaar mee.
- Voordat de pdf gemaakt wordt, vraagt Claude of er projectnamen (bijvoorbeeld klantnamen) verborgen moeten worden.

Gemaakt door [SHD Services](https://shdservices.nl).
