#!/usr/bin/env python3
"""Maakt van wrapped-stats.json (en optioneel wrapped-extra.json) een Wrapped als pdf (LinkedIn-carrousel) en een
deelbare samenvattingskaart als png. Alleen standaard Python plus Chrome, Edge, Brave of Chromium voor de pdf.
Gebruik: python3 maak.py wrapped-stats.json [wrapped-extra.json] [uitmap]"""
import json, os, sys, html, shutil, subprocess, datetime

stats = json.load(open(sys.argv[1]))
extra = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else {}
UIT = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else os.getcwd())
os.makedirs(UIT, exist_ok=True)
e = lambda s: html.escape(str(s))
cc, gt = stats["claude_code"], stats["git"]
jaar = stats["jaar"]
naam = extra.get("naam") or stats.get("naam") or "Jij"
alias = extra.get("projectnamen", {})          # {"klant-x": "Klantproject"} om namen te verbergen
verberg = set(extra.get("verberg_projecten", []))
pnaam = lambda p: alias.get(p, p)

MAANDEN = ["januari","februari","maart","april","mei","juni","juli","augustus","september","oktober","november","december"]
def maand(s): return MAANDEN[int(s[5:7]) - 1] if s else "?"
def datum(s):
    d = datetime.date.fromisoformat(s); return f"{d.day} {MAANDEN[d.month-1]}"
def getal(n): return f"{n:,}".replace(",", ".")

# persoonlijkheid
if extra.get("persoonlijkheid"): pers, pers_uitleg = extra["persoonlijkheid"], extra.get("persoonlijkheid_uitleg", "")
elif cc["nacht_procent"] >= 12: pers, pers_uitleg = "De Nachtbouwer", f"{cc['nacht_procent']}% van je berichten aan Claude stuurde je na 23:00."
elif cc["weekend_procent"] >= 20: pers, pers_uitleg = "De Weekendwerker", f"{cc['weekend_procent']}% van je werk met Claude viel in het weekend."
elif gt["commits"] >= 1000: pers, pers_uitleg = "De Opslaanverslaafde", f"{getal(gt['commits'])} keer werk opgeslagen. Ctrl+S is je beste vriend."
else: pers, pers_uitleg = "De Doorbouwer", "Rustig, elke dag een stukje verder. Zo komt het er wel."

projecten = [(pnaam(p), u) for p, u in cc["top_projecten"] if p not in verberg][:5]
if not projecten: projecten = [(pnaam(p), n) for p, n in gt["top_repos"] if p not in verberg][:5]
proj_eenheid = "uur" if cc["top_projecten"] else "commits"

LIME, LILA, ZALM, KORAAL = "#CDF564", "#A8A4FF", "#FF8A7A", "#FF6B4A"
GRAIN = "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='220' height='220'%3E%3Cfilter id='r'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.95' numOctaves='3' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='220' height='220' filter='url(%23r)'/%3E%3C/svg%3E\")"
CSS = f"""
@page{{size:1080px 1350px;margin:0}}
*{{box-sizing:border-box;margin:0;padding:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
html,body{{background:#121212;color:#fff;font-family:"Figtree",Helvetica,Arial,sans-serif;-webkit-font-smoothing:antialiased}}
.vel{{position:relative;width:1080px;height:1350px;overflow:hidden;isolation:isolate;display:flex;flex-direction:column;align-items:center;text-align:center;padding:120px 80px 90px;background:#121212;page-break-after:always;break-after:page}}
.vel::after{{content:"";position:absolute;inset:0;background:{GRAIN};opacity:.2;mix-blend-mode:overlay;pointer-events:none;z-index:20}}
.aura{{position:absolute;inset:0;z-index:-1}}\n@media print{{.vel::after{{display:none}}}}
.w{{font-family:"Unbounded",Helvetica,Arial,sans-serif;font-weight:800;letter-spacing:-.02em;line-height:1.04}}
.lab{{font-size:34px;font-weight:700}} .groot{{font-size:200px;margin:24px 0}} .sub{{font-size:32px;line-height:1.45;opacity:.9;max-width:860px}}
.lijst{{width:100%;margin-top:56px;text-align:left}}
.r{{display:grid;grid-template-columns:64px 1fr auto;gap:20px;align-items:center;padding:28px 6px;border-top:2px solid rgba(255,255,255,.18)}}
.r:last-child{{border-bottom:2px solid rgba(255,255,255,.18)}} .r .n{{font-size:34px}} .r .t{{font-size:44px}} .r .v{{font-size:30px;font-weight:800}}
.nr{{position:absolute;bottom:56px;right:60px;font-size:22px;opacity:.55;z-index:6}}
.merk{{position:absolute;bottom:56px;left:60px;font-size:22px;opacity:.55;z-index:6}}
"""
def ringen(cy, kleuren, rx=330, ry=160, dik=66, stap=56, op=1):
    # Zachte ringen als CSS-verloop (geen blur-filter), zodat de pdf klein blijft.
    n = len(kleuren); w = 6.0
    stops = ["transparent 18%"] + [f"{k} {22 + i*w:.0f}%" for i, k in enumerate(kleuren)] + [f"transparent {24 + n*w:.0f}%"]
    pos = f"50% {cy/1350*100:.0f}%"
    return f'<div class="aura" style="opacity:{op*.6};background:radial-gradient(ellipse {rx*2.4:.0f}px {ry*3.2:.0f}px at {pos},{",".join(stops)})"></div>'
REGEN = ["#7a3cff","#3d6bff","#34e0ff","#4cff7a","#ffb13d","#ff4d4d","#7a3cff"]
GROEN = ["#2b6b2b","#ff5a4a","#8a7dff","#3ee0ff","#4cff7a","#ff5a4a","#2b6b2b"]
LILAR = ["#5a3cff","#8f7dff","#3ee0ff","#7dff6a","#ffcf4a","#8f7dff"]
boven = lambda k: ringen(-130, k); onder = lambda k: ringen(1480, k)

slides = []
def slide(inhoud, aura=""):
    slides.append(f'<section class="vel">{aura}{inhoud}<div class="merk">Claude Wrapped {jaar}</div><div class="nr">{{NR}}</div></section>')

slide(f"""<div style="margin-top:330px"><p class="lab" style="color:{LIME}">{e(naam)}</p>
<h1 class="w" style="font-size:118px;color:{LIME};margin-top:30px">Claude<br>Wrapped<br>{jaar}</h1>
<p class="sub" style="margin-top:40px">Jouw jaar met AI, in cijfers.</p><p class="sub" style="margin-top:50px;font-size:26px;opacity:.7">Swipe voor meer →</p></div>""", boven(REGEN)+onder(REGEN))
slide(f"""<div style="margin-top:290px"><p class="lab" style="color:{LIME}">Fenomenaal</p><div class="w groot" style="color:{LIME}">{getal(cc['uren'])}</div>
<p class="w" style="font-size:46px;color:{LIME}">uur met Claude Code</p>
<p class="sub" style="margin-top:44px">verspreid over {cc['actieve_dagen']} dagen en {getal(cc['sessies'])} gesprekken. En Claude Code bewaart maar een maand, dus dit is alleen het topje.</p></div>""", boven(GROEN)+onder(GROEN))
slide(f"""<div style="margin-top:270px"><p class="lab" style="color:{LILA}">Keer nieuw werk opgeslagen</p><div class="w groot" style="color:{LILA}">{getal(gt['commits'])}</div>
<p class="sub">in {gt['repos']} projecten. Zo vaak zette je werk vast in git, de kluis voor code.{f" Drukste maand: {maand(gt['drukste_maand'][0])}." if gt.get('drukste_maand') else ""}</p></div>""", boven(LILAR)+onder(LILAR))
rijen = "".join(f'<div class="r"><span class="n">{i}</span><span class="t w" style="color:{"#fff" if i==1 else ZALM}">{e(p)}</span><span class="v">{getal(u)} {proj_eenheid}</span></div>' for i, (p, u) in enumerate(projecten, 1))
slide(f"""<h1 class="w" style="font-size:52px;color:{ZALM};margin-top:110px">Jouw topprojecten</h1><div class="lijst">{rijen}</div>""", boven(REGEN))
if cc.get("drukste_dag"):
    d, n = cc["drukste_dag"]
    slide(f"""<div style="margin-top:300px"><p class="lab" style="color:{ZALM}">Je drukste dag</p><div class="w" style="font-size:118px;color:{ZALM};margin:28px 0">{datum(d)}</div>
<p class="sub">{n} berichten aan Claude op één dag. Je favoriete werkdag: <b>{e(cc['favoriete_weekdag'])}</b>.</p></div>""", boven(GROEN)+onder(GROEN))
if cc.get("laatste_tijdstip"):
    slide(f"""<div style="position:absolute;left:150px;right:150px;top:200px;bottom:230px;border-radius:400px;border:6px solid #8f7dff;box-shadow:0 0 60px 18px rgba(255,90,74,.55),inset 0 0 50px 10px rgba(143,125,255,.35)"></div>
<div style="margin-top:400px;position:relative"><p class="lab" style="color:{LIME}">Je laatste bericht aan Claude</p><div class="w" style="font-size:170px;color:{LIME};margin:20px 0">{e(cc['laatste_tijdstip'])}</div>
<p class="sub" style="color:{LIME}">{cc['nacht_procent']}% stuurde je na 23:00.<br>Slaap is ook een feature.</p></div>""", ringen(675, ["#ff5a4a","#2b8a2b","#8f7dff","#ff5a4a"], rx=560, ry=760, dik=110, stap=120, op=.8))
if extra.get("nummer") or extra.get("podcast"):
    items = ""
    if extra.get("nummer"): items += f'<div style="margin-top:40px"><p class="lab" style="color:{LIME}">Je topnummer</p><p class="w" style="font-size:60px;color:{LIME};margin-top:12px">{e(extra["nummer"])}</p><p class="sub">{e(extra.get("nummer_sub",""))}</p></div>'
    if extra.get("podcast"): items += f'<div style="margin-top:60px"><p class="lab" style="color:{LIME}">Je toppodcast</p><p class="w" style="font-size:52px;color:{LIME};margin-top:12px">{e(extra["podcast"])}</p></div>'
    slide(f"""<h1 class="w" style="font-size:50px;color:{LIME};margin-top:130px">De soundtrack<br>van het bouwen</h1>{items}""", boven(GROEN))
slide(f"""<div style="margin-top:300px"><p class="lab" style="color:{LILA}">Jouw bouwpersoonlijkheid</p><div class="w" style="font-size:{96 if len(pers) <= 16 else 70}px;color:{LILA};margin:30px 0;max-width:940px;overflow-wrap:anywhere">{e(pers)}</div>
<p class="sub">{e(pers_uitleg)}</p></div>""", boven(LILAR)+onder(LILAR))
samen = f"""<div style="width:100%;height:100%;border-radius:30px;background:#181818;overflow:hidden;display:flex;flex-direction:column;text-align:left;position:relative">
<div style="position:relative;height:420px;overflow:hidden;isolation:isolate">{ringen(560, REGEN, rx=260, ry=140)}
<div class="w" style="position:absolute;inset:0;display:grid;place-items:center;font-size:120px;color:#fff;text-align:center">{jaar}</div></div>
<div class="w" style="text-align:center;font-size:40px;color:{ZALM};margin-top:34px">{e(naam)} · Claude Wrapped</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:30px 40px;padding:40px 60px 0">
<div><div style="font-size:24px;opacity:.75">Topprojecten</div><div style="font-size:29px;font-weight:700;line-height:1.4;color:{ZALM};margin-top:8px">{"<br>".join(f"{i} {e(p)}" for i,(p,_) in enumerate(projecten,1))}</div></div>
<div><div style="font-size:24px;opacity:.75">Uren met Claude Code</div><div class="w" style="font-size:66px;color:{ZALM}">{getal(cc['uren'])}</div>
<div style="font-size:24px;opacity:.75;margin-top:22px">Keer opgeslagen</div><div class="w" style="font-size:66px;color:{ZALM}">{getal(gt['commits'])}</div></div>
<div style="grid-column:1/-1"><div style="font-size:24px;opacity:.75">Bouwpersoonlijkheid</div><div class="w" style="font-size:44px;color:{ZALM}">{e(pers)}</div></div></div>
<div style="margin-top:auto;padding:30px 60px 40px;font-size:22px;opacity:.7">Maak je eigen Claude Wrapped · skill van SHD Services</div></div>"""
slides.append(f'<section class="vel" style="padding:70px 60px 60px">{samen}<div class="nr">{{NR}}</div></section>')

kop = '<!doctype html><html lang="nl"><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Unbounded:wght@800&family=Figtree:wght@400;700;800&display=block" rel="stylesheet"><style>' + CSS + '</style></head><body>'
tot = len(slides)
alle = [s.replace("{NR}", f"{i:02d}/{tot:02d}") for i, s in enumerate(slides, 1)]
pad_html = os.path.join(UIT, "claude-wrapped.html")
open(pad_html, "w").write(kop + "".join(alle) + "</body></html>")
open(os.path.join(UIT, "claude-wrapped-kaart.html"), "w").write(kop + alle[-1] + "</body></html>")

kandidaten = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
              "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser", "/Applications/Chromium.app/Contents/MacOS/Chromium"]
chrome = next((k for k in kandidaten if os.path.exists(k)), None) or next((shutil.which(k) for k in ["google-chrome","chromium","chromium-browser","microsoft-edge","chrome"] if shutil.which(k)), None)
if not chrome:
    print(f"Geen Chrome gevonden. Open {pad_html} in je browser en kies Afdrukken > Opslaan als pdf (marges: geen).")
    sys.exit(0)
basis = [chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=9000"]
pdf = os.path.join(UIT, f"Claude Wrapped {jaar}.pdf"); png = os.path.join(UIT, f"Claude Wrapped {jaar} - kaart.png")
subprocess.run(basis + ["--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + pad_html], capture_output=True)
subprocess.run(basis + ["--window-size=1080,1350", "--force-device-scale-factor=2", f"--screenshot={png}", "file://" + os.path.join(UIT, "claude-wrapped-kaart.html")], capture_output=True)
print(f"Klaar: {pdf}\nDeelbare kaart: {png}")
