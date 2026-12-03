"""Deck „Das KI-Content-System, mit dem wir auf LinkedIn 1 Mio+ verdient haben“ · 03.12.2026, 09:30 Uhr · Sprecher Alex (A) und Michael (M)
Kopie des Decks vom 27.10.2026 (LinkedIn Performance System) als Basis für Aufbau und Design.

Gelbe gestrichelte Kästen mit „OFFEN“ = Material fehlt oder ist nicht entschieden. Vor dem Webinar
müssen alle verschwunden sein. Echte Kundennamen und Zahlen stehen nur lokal in deck/referenzen/.

    uv run python webinare/2026-12-03-ki-content-system/build.py
"""
import base64
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

WURZEL = next(p for p in Path(__file__).resolve().parents if (p / "deck" / "folien_lib.py").exists())
sys.path.insert(0, str(WURZEL / "deck"))
from folien_lib import *  # noqa: E402,F401,F403

AUSGANG = WURZEL / "deck" / "Akquise-Copilot.html"
PRIVAT = os.environ.get("LPS_PRIVAT") == "1"
ZIEL = (WURZEL / "deck" / "referenzen" / "ki-content-2026-12-03" / "deck.html") if PRIVAT else Path(__file__).resolve().parent / "deck.html"

d = Deck(AUSGANG)
alt = {l: d.folien[d._index(l)] for l in ("Titel", "Für wen das ist", "Kalender offen", "Live Q&A")}
alt_deck = d

# ---- Bausteine für dieses Deck ----------------------------------------------------------------------
STIL = "padding:88px 96px;background:#0D0D0D;display:flex;flex-direction:column"
STIL_MITTE = STIL + ";justify-content:center"
GRUEN = "padding:88px 96px;background:linear-gradient(120deg,#0D0D0D 0%,#10241A 100%);display:flex;flex-direction:column;justify-content:center"
FOTOS = WURZEL / "deck" / "fotos"
REFERENZEN = WURZEL / "deck" / "referenzen" / "fotos"


def c(t):
    """Text in Terracotta (Problem, Dringlichkeit)."""
    return f'<span style="color:{CORAL}">{t}</span>'


def h2(t, size=72, top=18):
    return (f'<h2 style="margin:{top}px 0 0;font-weight:700;letter-spacing:-0.025em;line-height:1.05;'
            f'font-size:{size}px">{t}</h2>')


def sub(t, size=30, top=28):
    return f'<p style="margin:{top}px 0 0;font-size:{size}px;line-height:1.45;color:#B4AFA6;max-width:1500px">{t}</p>'


def offen(t, flex="0 0 auto", size=22):
    """Sichtbarer Platzhalter für fehlendes Material."""
    return (f'<div style="flex:{flex};border:2px dashed {GELB};border-radius:22px;padding:22px 28px;'
            f'background:rgba(232,201,122,.06);display:flex;align-items:center;gap:14px;{MONO}font-size:{size}px;'
            f'line-height:1.4;color:{GELB}"><span style="font-weight:700;letter-spacing:.12em">OFFEN</span>'
            f'<span style="color:#E9DDB8">{t}</span></div>')


def karte(titel, text="", art="neutral", label="", sichtbar=True, size=44, text_size=31, fuss=""):
    rahmen = {"neutral": "background:#131312;border:1px solid #34322F",
              "mint": f"background:linear-gradient(160deg,#10241A,#152C20);border:1.5px solid {MINT};box-shadow:0 0 80px -30px rgba(125,219,166,.6)",
              "coral": f"background:linear-gradient(160deg,#241512,#2B1915);border:1.5px solid {CORAL}"}[art]
    farbe = {"neutral": "#8C8780", "mint": MINT, "coral": CORAL}[art]
    kopf = f'<div style="{MONO}font-size:18px;letter-spacing:.14em;text-transform:uppercase;color:{farbe}">{label}</div>' if label else ""
    unten = f'<div class="karte-text" style="font-size:{text_size}px;line-height:1.45;color:#B4AFA6">{text}</div>' if text else ""
    vis = "" if sichtbar else "visibility:hidden;"
    # Inhalt oben ausgerichtet: Labels, Titel und Texte stehen in jeder Karte einer Reihe auf derselben Linie
    return (f'<div class="karte karte-{art}" style="{vis}flex:1;{rahmen};border-radius:26px;padding:44px 38px;display:flex;flex-direction:column;'
            f'justify-content:flex-start;gap:18px">{kopf}<div style="font-size:{size}px;font-weight:600;line-height:1.25">{titel}</div>{unten}'
            + (f'<div style="margin-top:auto">{fuss}</div>' if fuss else "") + '</div>')


BOX_H = 480   # Kartenhöhe wie auf „UA OS“ (Review Michael 25.10.)


def reihe(*karten, gap=32, top=52, hoehe=None):
    groesse = f"height:{hoehe}px;flex:0 0 auto" if hoehe else "flex:1;min-height:0"
    return f'<div style="margin-top:{top}px;display:flex;gap:{gap}px;{groesse}">{"".join(karten)}</div>'


def zitat(t, size=88):
    # Anführungszeichen groß und transparent im Hintergrund, wie das Fragezeichen auf den Frage-Folien
    return (f'<div style="position:relative"><div class="zitat-deko" style="position:absolute;left:-60px;top:-430px;z-index:-1;font-family:Newsreader,serif;font-size:1500px;'
            f'line-height:1;opacity:.11;pointer-events:none;user-select:none;background:linear-gradient(160deg,{MINT} 0%,rgba(125,219,166,0) 70%);'
            f'-webkit-background-clip:text;background-clip:text;color:transparent">“</div>'
            f'<div style="font-size:{size}px;font-weight:700;letter-spacing:-0.025em;line-height:1.08;max-width:1600px">{t}</div></div>')


def kunden_bild(hoehe):
    """Reihe mit Kundenfotos: im privaten Bau echt, im öffentlichen ein Platzhalter."""
    if PRIVAT and KUNDEN_BILD.exists():
        return f'<img src="{bild(KUNDEN_BILD)}" alt="" style="height:{hoehe}px;width:auto;display:block">'
    return (f'<div style="height:{hoehe}px;width:{round(hoehe * 3.3)}px;border:2px dashed {GELB};border-radius:{hoehe // 2}px;display:flex;'
            f'align-items:center;justify-content:center;{MONO}font-size:{max(12, hoehe // 5)}px;color:{GELB}">KUNDENFOTOS</div>')


def tuerkis(t):
    """Hervorhebung, die auch in UA-Überschriften türkis bleibt (statt weiß)."""
    return f'<span class="bleibt-tuerkis" style="color:{MINT}">{t}</span>'


def gestrichen_zahl(z):
    return f'<span style="color:#6B665F;text-decoration:line-through;text-decoration-color:{CORAL};text-decoration-thickness:6px">{z}</span>'


def hell(t):
    """Teil einer Überschrift in Weiß statt UA-Grün."""
    return f'<span style="color:#F4F2EC">{t}</span>'


def blasen(liste, k=99):
    """Schräg gestellte Sprechblasen, verteilt über die Folie (Positionen in %)."""
    return ('<div style="position:relative;flex:1;margin-top:20px">'
            + "".join(f'<div class="blase" style="{unsichtbar(j < k)}position:absolute;left:{x}%;top:{y}%;transform:rotate({r}deg);background:#1C1B1A;border:1px solid {CORAL};'
                      f'border-radius:18px;padding:22px 30px;font-size:30px;font-weight:600;color:#F4F2EC;box-shadow:0 20px 40px -20px #000;white-space:nowrap">{txt}</div>'
                      for j, (txt, x, y, r) in enumerate(liste)) + '</div>')


def foto(name, px=190, rand=MINT):
    for ordner in ((FOTOS, REFERENZEN) if PRIVAT else (FOTOS,)):
        for endung in ("jpg", "png"):
            datei = ordner / f"{name}.{endung}"
            if datei.exists():
                b64 = base64.b64encode(datei.read_bytes()).decode()
                return (f'<div style="width:{px}px;height:{px}px;border-radius:50%;flex-shrink:0;'
                        f'background:url(data:image/{endung};base64,{b64}) center/cover;border:3px solid {rand};'
                        f'box-shadow:0 0 60px -18px {rand}"></div>')
    return (f'<div style="width:{px}px;height:{px}px;border-radius:50%;flex-shrink:0;border:3px dashed {GELB};'
            f'display:flex;align-items:center;justify-content:center;{MONO}font-size:18px;color:{GELB}">FOTO</div>')


def live_badge(t="Live-Demo"):
    return (f'<div style="align-self:flex-start;display:inline-flex;align-items:center;gap:10px;padding:13px 26px;border-radius:999px;'
            f'background:{CORAL};color:#3A1B12;{MONO}font-size:15px;font-weight:700;letter-spacing:.16em;text-transform:uppercase">'
            f'<span style="width:9px;height:9px;border-radius:50%;background:#3A1B12;animation:mintPulse 1.4s infinite"></span>{t}</div>')


# ---- Referenzen ---------------------------------------------------------------------------------------
# Echte Namen, Zahlen, Zitate und Fotos liegen nur lokal in deck/referenzen/ (nie im Repo).
# Öffentlicher Bau: Platzhalter. Privater Bau (LPS_PRIVAT=1): echte Referenzen, Ausgabe in deck/referenzen/.
REF_DATEI = WURZEL / "deck" / "referenzen" / "lps-referenzen.json"
REF_REIHE = ["florian", "rebecca", "bettina", "caro_moritz", "barbara", "christine", "thorsten", "sandra_dirk", "chat", "jeanette"]
KUNDEN_BILD = WURZEL / "deck" / "referenzen" / "fotos" / "kunden-avatare.png"   # echte Kunden: nur lokal
REF = {k: {"name": f"[Referenz {i}]", "rolle": "[Rolle]", "ergebnis": "[Ergebnis]", "zusatz": "[Details]",
               "zitat": "[Zitat]", "hebel": "[Der Hebel]", "vorher": "[vorher]", "heute": "[heute]", "nachsatz": "[Nachsatz]"}
           for i, k in enumerate(REF_REIHE, 1)}
if PRIVAT and REF_DATEI.exists():
    REF.update(json.loads(REF_DATEI.read_text(encoding="utf-8")))


def r(key, feld):
    return REF[key].get(feld, "")


def kc(key, feld):
    """Fassung nur für dieses Webinar (Feld „kc_…“ in der privaten Datei), sonst das normale Feld. Deck 27.10. bleibt unberührt."""
    return REF[key].get(f"kc_{feld}") or r(key, feld)


def ref_foto(key, px=190, rand=MINT):
    return foto(REF[key].get("foto", "_keins"), px, rand)


def belege(key, breite=420):
    """Mehrere kleine Screenshots untereinander (Feld „screens“), nur im privaten Bau."""
    teile = []
    for name in REF[key].get("screens", []):
        datei = WURZEL / "deck" / "referenzen" / "screens" / f"{name}.png"
        if PRIVAT and datei.exists():
            b64 = base64.b64encode(datei.read_bytes()).decode()
            teile.append(f'<img src="data:image/png;base64,{b64}" style="width:{breite}px;height:auto;border-radius:16px;box-shadow:0 20px 40px -20px #000">')
    return f'<div style="margin-top:6px;display:flex;flex-direction:column;gap:14px">{"".join(teile)}</div>' if teile else ""


def screen(key, hoehe=300):
    name = REF[key].get("screen")
    datei = WURZEL / "deck" / "referenzen" / "screens" / f"{name}.png" if (PRIVAT and name) else None
    if datei and datei.exists():
        b64 = base64.b64encode(datei.read_bytes()).decode()
        return f'<img src="data:image/png;base64,{b64}" style="height:{hoehe}px;width:auto;border-radius:22px;box-shadow:0 30px 60px -25px #000">'
    return (f'<div style="height:{hoehe}px;width:{int(hoehe * 1.7)}px;border:3px dashed {GELB};border-radius:22px;display:flex;align-items:center;'
            f'justify-content:center;{MONO}font-size:20px;color:{GELB}">SCREENSHOT</div>')


def proof(label, wer, notiz, key, eyebrow_text, kopf="", mit_screen=False, k=99, extra=""):
    """Referenz-Folie im Stil des Akquise-Copilot: große Zahl, Zitat, Hebel, Foto rechts."""
    neu(label, wer, notiz,
        f'<div style="flex:1;display:flex;align-items:center;gap:90px">'
        f'<div style="flex:1">{eyebrow(eyebrow_text)}{h2(kopf, 64, 24) if kopf else ""}'
        # Peer-Identität: die Referenz stand dort, wo der Zuschauer heute steht
        + (f'<div style="margin-top:18px;font-size:30px;color:#B4AFA6">Stand genau da, wo du heute stehst.</div>' if not kopf else "")
        # Stufe 1 nur die Frage, Stufe 2 Ergebnis und Foto, Stufe 3 zusätzlich der Screenshot
        + f'<div style="{unsichtbar(k >= 2)}">'
        + f'<div style="margin-top:30px;font-size:150px;font-weight:700;letter-spacing:-0.04em;line-height:.95;color:{MINT}">{r(key, "ergebnis")}</div>'
        f'<div style="margin-top:12px;font-size:40px;font-weight:600">{r(key, "zusatz")}</div>'
        + (f'<div style="margin-top:40px;font-size:36px;line-height:1.4;color:#E4E0D8">„{r(key, "zitat")}“</div>' if r(key, "zitat") else "")
        + (f'<div style="margin-top:34px;padding-top:22px;border-top:1px solid #34322F"><div style="{MONO}font-size:16px;letter-spacing:.14em;color:{MINT}">DER HEBEL</div>'
           f'<div style="margin-top:10px;font-size:28px;color:#B4AFA6">{r(key, "hebel")}</div></div>' if r(key, "hebel") else "")
        + f'</div></div><div style="{unsichtbar(k >= 2)}display:flex;flex-direction:column;align-items:center;gap:18px">{ref_foto(key, 300 if mit_screen else 380)}'
        f'<div style="font-size:44px;font-weight:700">{r(key, "name")}</div><div style="font-size:24px;color:#8C8780">{r(key, "rolle")}</div>'
        + (f'<div style="{unsichtbar(k >= 3)}">{screen(key, 330)}</div>' if mit_screen else "") + belege(key) + '</div></div>' + extra,
        GRUEN)


FOLGE = []   # (html, kürzel)


def neu(label, wer, notiz, inner, stil=STIL):
    FOLGE.append((section(label, notiz, stil, inner), wer))


def stufen(label, wer, notiz, n, bau, stil=STIL):
    """Dieselbe Folie n-mal, jede Stufe zeigt ein Element mehr. bau(k) liefert den Inhalt für Stufe k (1..n)."""
    for k in range(1, n + 1):
        neu(label, wer, notiz, bau(k), stil)


def kapitel(nr, titel, satz, wer, notiz):
    neu(f"Kapitel {nr}", wer, notiz,
        f'<div style="{MONO}font-size:30px;letter-spacing:.2em;color:{MINT}">KAPITEL {nr}</div>'
        f'<div style="margin-top:20px;font-size:190px;font-weight:700;letter-spacing:-0.04em;line-height:.95">{titel}</div>'
        + sub(satz, 38, 36), GRUEN)


def nummern(punkte, k=99, farbe=MINT):
    """Raster 2 × 3 mit nummerierten Karten, Stufe k zeigt die ersten k."""
    art = "coral" if farbe == CORAL else "mint"
    karten = "".join(
        f'<div class="nummer nummer-{art}" style="{"" if k > j else "visibility:hidden;"}display:flex;align-items:center;gap:28px;background:#131312;'
        f'border:1px solid #34322F;border-radius:22px;padding:0 36px">'
        f'<div class="nummer-zahl" style="width:64px;height:64px;border-radius:16px;background:{farbe};color:#10241A;flex-shrink:0;display:flex;'
        f'align-items:center;justify-content:center;font-size:30px;font-weight:700">{j + 1}</div>'
        f'<div style="font-size:{30 if len(re.sub("<[^>]+>", "", p)) > 60 else 34}px;font-weight:600;line-height:1.25">{p}</div></div>' for j, p in enumerate(punkte))
    return f'<div style="margin-top:48px;flex:1;display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:1fr;gap:24px">{karten}</div>'


def gestrichen(punkte, weiss=False):
    return "".join(f'<div style="display:flex;align-items:center;gap:16px;font-size:32px;color:{"#F4F2EC" if weiss else "#8C8780"}">'
                   f'<span style="color:{CORAL};font-weight:700">✕</span><span style="text-decoration:line-through;text-decoration-color:{CORAL}">{p}</span></div>'
                   for p in punkte)


def haken(punkte, farbe=MINT, zeichen="✓"):
    return "".join(f'<div style="display:flex;align-items:flex-start;gap:18px;font-size:34px;line-height:1.3">'
                   f'<span style="color:{farbe};font-weight:700">{zeichen}</span><span>{p}</span></div>' for p in punkte)


# =====================================================================================================
# TEIL 1 · EINSTIEG  (überarbeitet nach Review 21.10.2026)
# =====================================================================================================
BILDER = Path(__file__).resolve().parent / "bilder"


def bild(pfad, hoehe=None, spiegeln=False, kante=0):
    """Bild als data-URI (WebP), auf Höhe `hoehe` verkleinert, damit das Deck klein bleibt.
    kante > 0 schneidet den hellen Saum von freigestellten Fotos ab (Pixel am Rand der Maske)."""
    from PIL import Image, ImageFilter, ImageOps
    im = Image.open(pfad)
    if kante and im.mode == "RGBA":
        im.putalpha(im.getchannel("A").filter(ImageFilter.MinFilter(kante)).filter(ImageFilter.GaussianBlur(1.2)))
    if spiegeln:
        im = ImageOps.mirror(im)
    if hoehe and im.height > hoehe:
        im = im.resize((round(im.width * hoehe / im.height), hoehe), Image.LANCZOS)
    puffer = io.BytesIO()
    im.save(puffer, "WEBP", quality=86, method=6)
    return "data:image/webp;base64," + base64.b64encode(puffer.getvalue()).decode()


def sprecher(datei, name, hoehe, rechts, spiegeln=False, kante=0):
    """Freigestellter Sprecher, unten angeschnitten, mit Namens-Pille."""
    return (f'<img src="{bild(WURZEL / "assets" / "hosts" / datei, hoehe * 2, spiegeln, kante)}" alt="{name}" '
            f'style="position:absolute;bottom:0;right:{rechts}px;height:{hoehe}px;width:auto;'
            # Foto läuft unten selbst weich aus, ohne dunkle Fläche davor (Logo steht frei)
            f'-webkit-mask-image:linear-gradient(180deg,#000 58%,transparent 84%);mask-image:linear-gradient(180deg,#000 58%,transparent 84%)">')


def namens_pille(name, rechts):
    return (f'<div style="position:absolute;bottom:250px;right:{rechts}px;z-index:3;display:inline-flex;align-items:center;gap:12px;'
            f'padding:12px 24px;border-radius:999px;background:rgba(13,13,13,.82);border:1.5px solid #34322F">'
            f'<span style="width:10px;height:10px;border-radius:50%;background:{MINT}"></span>'
            f'<span style="font-size:30px;font-weight:700">{name}</span></div>')


def countdown(ziel=None, video=False, farbe=MINT):
    """Türkiser Zähler Minuten:Sekunden oben rechts. ziel = Startzeit (Deckblatt) oder video=True (Restlaufzeit des Videos)."""
    if video:
        js = ('var s=document.currentScript,f=s.closest(".slide"),v=f.querySelector("video"),el=f.querySelector(".countdown");'
              'function tick(){var d=isFinite(v.duration)?v.duration:159,r=Math.max(0,Math.ceil(d-v.currentTime));'
              'el.textContent=Math.floor(r/60)+":"+(r%60<10?"0":"")+r%60;}tick();v.addEventListener("timeupdate",tick);'
              'v.addEventListener("loadedmetadata",tick);v.addEventListener("seeked",tick);')
        start = "2:39"
    else:
        js = (f'var s=document.currentScript,el=s.closest(".slide").querySelector(".countdown"),ziel=new Date("{ziel}").getTime();'
              'function tick(){var r=Math.max(0,Math.floor((ziel-Date.now())/1000)),m=Math.floor(r/60),x=r%60;'
              'el.textContent=(m<10?"0":"")+m+":"+(x<10?"0":"")+x;}tick();setInterval(tick,1000);')
        start = "00:00"
    return (f'<div style="position:absolute;top:130px;right:130px;z-index:3;text-align:center">'
            f'<div style="{MONO}font-size:16px;letter-spacing:.16em;text-transform:uppercase;color:{farbe}">Wir starten in</div>'
            f'<div class="countdown" style="margin-top:6px;font-size:84px;font-weight:700;letter-spacing:-0.02em;color:{farbe};'
            f'font-variant-numeric:tabular-nums;text-shadow:0 2px 24px rgba(0,0,0,.6)">{start}</div></div>'
            f'<script>(function(){{{js}}})();</script>')


def ua_logo(**stil):
    return (f'<img src="{bild(WURZEL / "assets" / "logos" / "unternehmensathleten-wortmarke.png", 240)}" alt="unternehmensathleten" '
            f'style="position:absolute;height:80px;width:auto;z-index:3;{";".join(f"{k}:{v}" for k, v in stil.items())}">')


# Titel: fertiges Bild von Michael (22.11.), Anmelde-Knopf herausretuschiert, an seiner Stelle der Counter bis zum Start
neu("Titel", "A", "Willkommen! Heute zeigen wir euch das KI-Content-System, mit dem wir auf LinkedIn über eine Million verdient haben. Live, keine Aufzeichnung.",
    f'<img src="{bild(Path(__file__).resolve().parent / "bilder" / "titelbild-ohne-knopf.webp")}" alt="Das KI-Content-System, mit dem wir auf LinkedIn 1 Mio+ verdient haben" '
    'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:1">'
    + countdown(ziel="2026-12-03T09:36:00+01:00").replace("top:130px;right:130px;z-index:3;text-align:center", "top:768px;left:96px;z-index:3;text-align:left"),
    "padding:0;position:relative;overflow:hidden;background:#0D0D0D")

# Videos liegen in video/ neben build.py. Pfad relativ zum Deck, damit es auch in der privaten Fassung (deck/referenzen/…) läuft.
VIDEO_PFAD = Path(os.path.relpath(Path(__file__).resolve().parent / "video", ZIEL.parent)).as_posix()

# Video füllt die ganze Folie, ohne Eyebrow. Das Video selbst kommt noch.
neu("Video · Unternehmensathlet", "A", "Unternehmensathlet-Video abspielen. Vermittelt sofort unsere Werte, filtert und unterscheidet uns von anderen.",
    # Das Video liegt neben dem Deck (video/…, nicht im Repo, auf OneDrive). Startet beim Hinblättern, Klick = Pause.
    f'<video class="folien-video" src="{VIDEO_PFAD}/trailer-ein-ua-ist-fuer-mich.mp4" preload="auto" playsinline '
    'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;background:#000"></video>'
    f'<div class="video-play" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none">'
    f'<div style="width:150px;height:150px;border-radius:50%;background:{MINT};display:flex;align-items:center;justify-content:center">'
    f'<div style="width:0;height:0;border-left:52px solid #10241A;border-top:32px solid transparent;border-bottom:32px solid transparent;margin-left:12px"></div></div></div>'
    '<script>(function(){var s=document.currentScript,f=s.closest(".slide"),v=f.querySelector("video"),p=f.querySelector(".video-play");'
    'function zeig(){p.style.display=v.paused?"flex":"none";}v.addEventListener("play",zeig);v.addEventListener("pause",zeig);'
    'v.addEventListener("click",function(e){e.stopPropagation();v.paused?v.play():v.pause();});'
    'new MutationObserver(function(){if(f.classList.contains("active")){v.play().catch(function(){});}else{v.pause();}}).observe(f,{attributes:true,attributeFilter:["class"]});})();</script>'
    + countdown(video=True, farbe="#F4F2EC") + ua_logo(left="50%", bottom="56px", transform="translateX(-50%)"),
    "padding:0;position:relative;overflow:hidden;background:#000")


def unsichtbar(bedingung):
    return "" if bedingung else "visibility:hidden;"


def qr_oben():
    return f'<div style="{QR_OBEN_STIL}">{qr_code(150, link=False)}</div>'


# Mitteilungen im Apple-Stil, ganz rechts oben. Die Animation startet jedes Mal neu, wenn die Folie aufgerufen wird.
MITTEILUNG_CSS = (
    '<style>.ios-noti{position:absolute;right:16px;z-index:30;width:310px;display:flex;gap:11px;align-items:center;padding:12px 14px;'
    'border-radius:17px;background:rgba(58,58,60,.72);backdrop-filter:blur(30px) saturate(1.6);-webkit-backdrop-filter:blur(30px) saturate(1.6);'
    'border:1px solid rgba(255,255,255,.14);box-shadow:0 15px 35px -10px rgba(0,0,0,.8);font-family:-apple-system,"SF Pro Text","Helvetica Neue",Montserrat,sans-serif;'
    'opacity:0;transform:translateY(-160%) scale(.96)}'
    '@keyframes iosNotiRein{0%{opacity:0;transform:translateY(-160%) scale(.96)}60%{opacity:1}100%{opacity:1;transform:translateY(0) scale(1)}}'
    '@keyframes iosNotiRaus{0%{opacity:1;transform:translateX(0)}100%{opacity:0;transform:translateX(60px)}}'
    # zweite Mitteilung rutscht nach oben an den Platz der ersten (72 px = Abstand der beiden)
    '@keyframes iosNotiHoch{0%{opacity:1;transform:translateY(0)}100%{opacity:1;transform:translateY(-72px)}}'
    '@keyframes iosNotiRausOben{0%{opacity:1;transform:translate(0,-72px)}100%{opacity:0;transform:translate(60px,-72px)}}</style>')
NOTI_REIN = "iosNotiRein .7s cubic-bezier(.2,1.25,.35,1)"
NOTI_RAUS = "iosNotiRaus .5s ease-in"


def mitteilung(klasse, top, animation, text):
    return (f'<style>.slide.active .{klasse}{{animation:{animation}}}</style>'
            f'<div class="ios-noti {klasse}" style="top:{top}px">'
            '<div style="flex-shrink:0;width:38px;height:38px;border-radius:9px;background:linear-gradient(160deg,#2B7BFF,#0B5CE0);display:flex;align-items:center;justify-content:center">'
            '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="3" y="4.5" width="18" height="16" rx="3"/><path d="M3 9.5h18M8 2.5v4M16 2.5v4"/><path d="m9 15 2 2 4-4"/></svg></div>'
            '<div style="flex:1;min-width:0"><div style="display:flex;justify-content:space-between;align-items:baseline">'
            '<span style="font-size:12px;font-weight:600;color:#FFFFFF">Neue Buchung</span><span style="font-size:10px;color:rgba(235,235,245,.6)">jetzt</span></div>'
            f'<div style="margin-top:2px;font-size:11px;line-height:1.35;color:rgba(235,235,245,.85)">{text}</div></div></div>')


def kurze_mitteilung(klasse, rein):
    """Eine Buchung: erscheint nach `rein` Sekunden, steht 2 Sekunden, verschwindet."""
    return MITTEILUNG_CSS + mitteilung(klasse, 16, f"{NOTI_REIN} {rein}s forwards,{NOTI_RAUS} {rein + 2.7}s forwards",
                                       "Ein Strategie-Call wurde soeben über Calendly gebucht.")


QR_LINK = "https://unternehmensathleten.com/webinar"
# feste Stelle oben rechts, auf Höhe der zweizeiligen Überschrift
QR_OBEN_STIL = "position:absolute;top:88px;right:96px"


def qr_code(groesse, link=True, link_size=18):
    """QR-Code zum Strategie-Call (https://calendly.com/unternehmensathleten/first-mover), optional mit Link darunter."""
    img = (f'<img src="{bild(BILDER / "qr-strategie-call.png", 600)}" alt="QR-Code Strategie-Call" '
           f'style="width:{groesse}px;height:{groesse}px;border-radius:{max(10, groesse // 16)}px;display:block">')
    if not link:
        return img
    return (f'<div style="display:flex;flex-direction:column;align-items:center;gap:{max(10, groesse // 25)}px">{img}'
            f'<div style="{MONO}font-size:{link_size}px;letter-spacing:.04em;color:#A9E8C5;white-space:nowrap">{QR_LINK}</div></div>')


ANTWORT_OBEN = 600


def antworten(opts, farbe="#34322F", sichtbar=True):
    """Antwort-Karten für Umfragen: jede mit Nummer, darunter die Anleitung für den Chat."""
    art = "antwort-problem" if farbe == CORAL else "antwort-gut"
    # feste Höhe auf der Folie, unabhängig davon, ob die Frage zwei oder drei Zeilen hat
    return (f'<div style="{unsichtbar(sichtbar)}position:absolute;left:96px;right:96px;top:{ANTWORT_OBEN}px"><div style="display:flex;gap:20px;height:240px">'
            + "".join(f'<div class="antwort {art}" style="flex:1;border:1.5px solid {farbe};border-radius:20px;background:#131312;display:flex;flex-direction:column;align-items:center;'
                      f'justify-content:center;gap:14px;text-align:center;padding:24px;font-size:{30 if len(o) > 20 else 40}px;font-weight:600;line-height:1.2">'
                      f'<span style="font-size:44px;font-weight:700;line-height:1;opacity:.55">{j}</span>{o}</div>'
                      for j, o in enumerate(opts, 1))
            + "</div>"
            + f'<div style="margin-top:30px;font-size:32px;color:#B4AFA6">Tippe die Zahl {hell(f"1–{len(opts)}")} für deine Antwort in den Chat.</div></div>')


neu("Wie es den meisten geht", "A", "In den meisten Webinaren werden die Teilnehmer mit Theorie überschüttet. Deshalb bekommst du heute eine klare Reihenfolge, die du ab morgen umsetzen kannst. Fragen bitte notieren, am Ende ist Q&A. Keine Aufzeichnung.",
    f'<div style="flex:1;display:flex;gap:70px;align-items:center">'
    + f'<div style="flex:0 0 620px;height:780px;transform:rotate(-3deg);border:3px dashed {GELB};border-radius:30px;background:rgba(232,201,122,.06);'
      f'display:flex;align-items:center;justify-content:center;text-align:center;padding:50px;{MONO}font-size:24px;line-height:1.5;color:{GELB}">'
      f'OFFEN<br><br>Bild oder GIF: Teilnehmer wird mit Infos überschüttet.<br>Eigenes Motiv, Rechte klären.</div>'
    + '<div style="flex:1;display:flex;flex-direction:column">'
    + eyebrow("Ehrlich gesagt") + h2(f"In den meisten Webinaren geht es den Teilnehmern {c('so.')}", 76)
    + sub("Weil sie mit Theorie und unnötigen Infos überschüttet werden.", 34, 26)
    + f'<div style="margin-top:44px;background:linear-gradient(160deg,#10241A,#152C20);border:1.5px solid {MINT};border-radius:26px;padding:40px 44px;font-size:38px;font-weight:600;line-height:1.35">'
      f'Deshalb bekommst du heute eine {m("klare Reihenfolge")}, die du ab morgen umsetzen kannst.</div>'
    + f'<div style="margin-top:28px;background:#131312;border:1px solid #34322F;border-radius:22px;padding:28px 36px;font-size:28px;color:#B4AFA6">'
      f'{w("Wichtig:")} Fragen notieren und am Ende im Q&amp;A stellen. Es gibt keine Aufzeichnung.</div>'
    + "</div></div>")


def stimme(key):
    # Feste Zeilen: Foto, Name (eine Zeile), Ergebnis (max. zwei Zeilen), Zusatz. So stehen alle Karten auf denselben Linien.
    return (f'<div style="background:#131312;border:1px solid #34322F;border-radius:24px;padding:44px 20px 30px;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;text-align:center;gap:18px">'
            f'{ref_foto(key, 190)}<div style="font-size:32px;font-weight:700;white-space:nowrap">{r(key, "name")}</div>'
            f'<div style="font-size:34px;font-weight:600;color:{MINT};line-height:1.25;min-height:2.5em">{kc(key, "ergebnis")}</div>'
            f'<div style="font-size:26px;line-height:1.35;color:#8C8780">{kc(key, "zusatz")}</div></div>')


PROOF_FRUEH = ("barbara", "caro_moritz", "rebecca", "sandra_dirk")   # Alex 02.12.: Bettina und Florian vorerst raus


neu("Social Proof früh", "A", f"Social Proof gleich am Anfang. Über 250 Selbstständige haben mit uns ihre Kundengewinnung aufgebaut. Ein paar davon: {', '.join(r(k, 'name') for k in PROOF_FRUEH)}. Sie saßen vor einigen Monaten genau da, wo du heute sitzt.",
    h2(f"Über {m('250 Coaches, Berater, B2B-Dienstleister')} erfolgreich in ihrem Business begleitet.", 70)
    + sub(hell("Viele von ihnen saßen vor ein paar Monaten genau da, wo du heute sitzt."), 32, 20)
    + f'<div style="margin-top:40px;flex:1;display:grid;grid-template-columns:repeat(4,1fr);gap:28px">{"".join(stimme(k) for k in PROOF_FRUEH)}</div>')

# Alex 30.11.: LinkedIn den anderen Plattformen gegenüberstellen, statt nach Sicherheit zu fragen
stufen("Umfrage 1", "M", "Umfrage im Chat: Auf welcher Social-Media-Plattform siehst du für dich gerade das größte Potenzial für Kundengewinnung? LinkedIn, Instagram, TikTok oder Facebook. Antworten vorlesen. So vergleicht der Chat LinkedIn selbst mit den anderen Plattformen.", 2,
       lambda k: eyebrow("Umfrage im Chat")
       + h2(f"Auf welcher Social-Media-Plattform siehst du für dich gerade {tuerkis('das größte Potenzial')} für Kundengewinnung?", 72, 30)
       + antworten(["LinkedIn", "Instagram", "TikTok", "Facebook"], sichtbar=k >= 2), STIL_MITTE)

neu("Umfrage 2", "M", "Zweite Umfrage. Die Antworten sind unsere Einwand-Landkarte für den Rest des Webinars.",
    eyebrow("Umfrage im Chat")
    + h2(f"Was hält dich bei Kundengewinnung auf LinkedIn {c('aktuell am meisten zurück?')}", 76, 30)
    + antworten(["Zeit", "Wissen", "Technik", "Geld", "Ich weiß nicht, wo ich anfangen soll"], CORAL), STIL_MITTE)

# Ergänzt 30.11. um die „Gedanken über LinkedIn“ aus dem Growth Brand Workshop (Ulrike Röseberg, 24.11.)
chaos = [("KI-Content überall", 3, 0, -4), ("Reichweite sinkt", 38, 2, 3), ("Vernetzt und sofort gepitcht", 63, 0, -2),
         ("Der Feed langweilt", 8, 22, 5), ("„Lass uns mal telefonieren“", 38, 24, 2), ("Noch ein Carousel", 76, 22, -3),
         ("Synergieeffekte besprechen", 2, 46, -2), ("Der Algorithmus mag mich nicht", 36, 48, 3), ("LinkedIn wird zu Facebook", 72, 46, -3),
         ("Zeitfresser", 10, 72, 3), ("Ständig neue Updates", 32, 74, -2), ("Selbstdarstellungsforum", 56, 70, 2), ("Meine Zielgruppe ist hier nicht", 2, 92, -1)]
chaos[-1] = ("Meine Zielgruppe ist hier nicht", 58, 92, -2)
stufen("LinkedIn ist tot?", "A", "Der Elefant im Raum. Viele haben LinkedIn schon totgesagt. KI flutet den Feed, Reichweiten sinken, bei jeder Vernetzung kommt die nächste Pitch-Nachricht. Der Algorithmus mag mich nicht. Ein Zeitfresser, ständig neue Updates, ein Selbstdarstellungsforum. Und meine Zielgruppe ist hier sowieso nicht.", 6,
       lambda k: h2(f'<span style="color:#F4F2EC">LinkedIn ist</span> {c("tot?!")}', 110) + blasen(chaos, 3 * (k - 1)))

neu("Du hast viel probiert", "M", "Vorerfahrungen ansprechen. Ihr habt schon Workshops, Coachings und Programme gekauft. Und am Ende wollte euch wieder jemand was verkaufen. Das hat einen Grund.",
    eyebrow("Ehrlich gesagt") + h2(f"Du hast schon viel ausprobiert. Und am Ende wollte dir {c('wieder jemand was verkaufen.')}", 76)
    + reihe(karte("Workshops", art="neutral", size=48), karte("Coachings", art="neutral", size=48), karte("Programme", art="neutral", size=48)))

stufen("Vertrauenskrise", "A", "Die Erklärung dafür: Wir leben in einer Vertrauenskrise. Und deshalb ist heute wichtig, was persönlich ist: Outreach von Mensch zu Mensch und Direktnachrichten. Funnels nicht schlechtreden, sie sind nicht falsch, aber Vertrauen entsteht im direkten Kontakt.", 3,
       lambda k: eyebrow("Der Grund dafür", CORAL) + h2(f"Wir leben in einer {c('Vertrauenskrise.')}", 84)
       + reihe(karte("Kalender-Link, Landingpage, Funnel", "Funktioniert, wenn das Vertrauen schon da ist.", "coral", "Wirkt anonym"),
               karte("Persönlicher Outreach und Direktnachricht", "Hier entsteht Vertrauen. Mensch zu Mensch.", "mint", "Wirkt heute", sichtbar=k >= 2))
       + f'<div style="margin-top:36px;{"" if k >= 3 else "visibility:hidden"}">'
       + pille("Deshalb gewinnt, wer persönlich wird. Nicht wer lauter wird.") + "</div>")

neu("Marktlage", "A", "Aufhänger vor den Negativpunkten. Kontrastiv, nicht dramatisch: Fast jeder zweite Selbstständige sagt gerade, er hat zu wenig Aufträge. Ihr habt ein Angebot, das verkauft. Aber wisst ihr, was im März passiert?",
    eyebrow("Die Lage", CORAL)
    + f'<div style="margin-top:30px;font-size:200px;font-weight:700;letter-spacing:-0.04em;line-height:.9;color:{CORAL}">1 von 2</div>'
    + h2("Selbstständigen sagt gerade: zu wenig Aufträge.", 62, 24)
    + sub(f"Dein Angebot verkauft sich. Aber weißt du, {w('was im März passiert?')}", 40, 36)
    + f'<div style="margin-top:36px;display:flex">{offen("Quelle für „fast jeder zweite“ fehlt. Ohne Beleg fliegt die Folie.", "1", 18)}</div>', STIL_MITTE)

stufen("Der Ausfall", "A", "Frage in den Chat, keine Antwort nötig: Was passiert mit deinem Kalender, wenn du im Februar zwei Wochen ausfällst? Pause. Für die meisten: nichts Gutes. Und das, obwohl ihr gute Arbeit macht.", 2,
       lambda k: eyebrow("Frage in den Chat") + h2(f"Was passiert mit deinem Kalender, wenn du im Februar {c('zwei Wochen ausfällst?')}", 92, 30)
       + f'<div style="margin-top:60px;{"" if k >= 2 else "visibility:hidden"}">'
       + pille("Es liegt nicht daran, dass du schlecht bist. Dein Kalender hängt an dir, nicht an einem System.", CORAL) + '</div>', STIL_MITTE)

stufen("Kein System", "A", "Wenn du nicht weißt, welche Schritte heute deinen Kalender nächste Woche füllen, hast du kein System.", 2,
       lambda k: zitat(f"Wenn du nicht weißt, welche Schritte heute deinen Kalender nächste Woche füllen, <span style=\"{unsichtbar(k >= 2)}\">{c('hast du kein System.')}</span>", 80), STIL_MITTE)

neu("Empfehlungen", "M", "In den meisten unserer Gespräche sind Empfehlungen als Quelle schon weggefallen. Frage in den Chat: Was machst du aktuell, um nächste Woche deinen Kalender zu füllen, ohne auf Empfehlungen zu hoffen?",
    eyebrow("Frage in den Chat")
    + h2(f"Was machst du aktuell, um nächste Woche deinen Kalender zu füllen, {c('ohne auf Empfehlungen zu hoffen?')}", 80, 30)
    + sub(f"In {w('80 bis 90 %')} unserer Gespräche sind Empfehlungen als Quelle schon weggefallen.", 36, 48)
    + f'<div style="margin-top:28px;display:flex">{offen("80 bis 90 %: Wortlaut und Basis bestätigen", "1", 18)}</div>', STIL_MITTE)

stufen("Stell dir vor", "M", "Zielbild. Ein System, das dir die richtigen Personen vorschlägt. Vernetzung und Termin in zwei bis drei Nachrichten. Es liegt nicht an dir, es liegt am System.", 3,
       lambda k: eyebrow("Stell dir vor") + h2(f"Jeden Montag weißt du, {m('woher deine Termine kommen.')}", 80)
       + reihe(karte("Die richtigen Menschen", "Das System schlägt sie dir vor.", "mint", "01"),
               karte("2 bis 3 Nachrichten", "Vernetzt und im Gespräch.", "mint", "02", sichtbar=k >= 2),
               karte("Termin im Kalender", "Planbar statt zufällig.", "mint", "03", sichtbar=k >= 3))
       + f'<div style="margin-top:40px;{"" if k >= 3 else "visibility:hidden"}">' + pille("Es liegt nicht an dir. Es liegt am System.") + '</div>')


d.folien = [alt["Für wen das ist"]]
d.ed("Für wen das ist", "Experte, Trainer, Coach oder Berater mit einem funktionierenden Angebot bist",
     "Coach, Berater, Freelancer, Agentur oder Interim-Manager mit einem funktionierenden Angebot bist")
d.ed("Für wen das ist", "bereits Kontakte oder frühere Gespräche hast, aus denen du konsequenter qualifizierte Gespräche entwickeln willst",
     "planbar Anschlussprojekte statt Zufall willst")
d.ed("Für wen das ist", "2026 auf ein persönliches, KI-gestütztes Akquise-System setzen und regelmäßig umsetzen willst",
     "2027 auf ein persönliches LinkedIn-System setzen und regelmäßig umsetzen willst")
d.ed("Für wen das ist", "nicht bereit bist, Kontakte konsequent zu priorisieren, nachzufassen und das System regelmäßig zu nutzen",
     "nicht bereit bist, regelmäßig Gespräche zu führen und nachzufassen")
d.notes("Für wen das ist", "Filtern, wie im letzten Webinar. Wer hier falsch ist, darf gehen. Wer bleibt, ist richtig.")
d.ed("Für wen das ist", "padding:60px 76px;background:#0D0D0D;display:flex;flex-direction:column", "padding:60px 76px;background:#0D0D0D;display:flex;flex-direction:column;justify-content:center")
d.ed("Für wen das ist", "Für wen das ist — <span", "Für wen das ist. <span")
d.ed("Für wen das ist", ">und für wen nicht.</span>", ">Und für wen nicht.</span>")
d.ed("Für wen das ist", "letter-spacing:-0.02em;font-size:58px", "letter-spacing:-0.02em;font-size:84px")
d.ed("Für wen das ist", "margin-top:34px;flex:1;display:flex;gap:28px", "margin-top:44px;display:flex;gap:28px")
d.ed("Für wen das ist", "justify-content:space-between;gap:18px", "justify-content:flex-start;gap:20px", n=2)

# Besprechung 29.11.: neue Punkte für „Für wen das ist“ (ersetzt alle Haken und Kreuze der Vorlage)
FUER_DICH = ["an Content glaubst, aber einfach keine Zeit dafür hast",
             "schon Content machst, aber enorm viel Zeit brauchst und kaum Ergebnisse siehst",
             "dich schon mit KI beschäftigt hast, aber noch kein System hast",
             "Coach, Berater, Freelancer, Agentur oder Interim-Manager bist, egal in welcher Branche",
             "2027 mit LinkedIn Kunden gewinnen willst"]
NICHT_FUER_DICH = ["schon ein fertiges Content-System hast",
                   "nur auf den einen perfekten Prompt wartest",
                   "für eine Marke oder einen Online-Shop postest statt als Person",
                   "mit Technik komplett auf Kriegsfuß bist"]


def punkte_ersetzen(html, zeichen, texte):
    muster = re.compile(r'(<div[^>]*>\s*<span[^>]*>' + zeichen + r'</span>\s*<span[^>]*>)(.*?)(</span>\s*</div>)', re.S)
    treffer = list(muster.finditer(html))
    assert len(treffer) >= len(texte), (zeichen, len(treffer))
    vorlage = treffer[0]
    neu_html = "".join(vorlage.group(1) + t + vorlage.group(3) for t in texte)
    return html[:treffer[0].start()] + neu_html + html[treffer[-1].end():]


_i = d._index("Für wen das ist")
d.folien[_i] = punkte_ersetzen(punkte_ersetzen(d.folien[_i], "✓", FUER_DICH), "✕", NICHT_FUER_DICH)
d.notes("Für wen das ist", "Für wen ist das heute? Wenn du an Content glaubst, aber keine Zeit hast. Oder wenn du schon Content machst, aber viel Zeit brauchst und keine Ergebnisse siehst. Wenn du dich mit KI schon beschäftigt hast, aber noch kein System hast. Egal welche Branche, als Personenmarke. Nicht für dich: wenn du schon ein fertiges System hast, wenn du nur auf den einen Prompt wartest, wenn du für eine Marke oder einen Shop postest, oder wenn Technik dich komplett überfordert.")
# Punkt für Punkt einblenden (Alex 30.11.): erst Überschrift, dann jeder Haken und jedes Kreuz einzeln
_punkte = list(re.finditer(r'<div([^>]*)>\s*<span[^>]*>[✓✕]</span>', d.folien[0]))
for _n in range(len(_punkte) + 1):
    _html = d.folien[0]
    for _m in reversed(_punkte[_n:]):
        _html = _html[:_m.start(1)] + _m.group(1).replace('style="', 'style="visibility:hidden;', 1) + _html[_m.end(1):]
    FOLGE.append((_html, "A"))

neu("Warum jetzt · Jahresende", "M", "Wer im Januar sicher ins neue Jahr starten will, baut sein System jetzt. Bis Weihnachten steht es. Nicht im Januar, wenn alle Vorsätze fassen.",
    eyebrow("Warum jetzt") + h2(f"Bis Weihnachten bauen. Im Januar {m('sicher starten.')}", 84)
    + reihe(karte("Jetzt", "System aufbauen.", "neutral", "Oktober bis Dezember", size=64),
            karte("Weihnachten", "Das System steht.", "neutral", "Dezember", size=64),
            karte("Januar", "Du startest mit vollem Kalender.", "mint", "2027", size=64)))

aeren = [("1998", "Internet"), ("2010", "Social Media"), ("Jetzt", "KI")]
stufen("Warum jetzt · KI", "M", "1998 das Internet, 2010 Social Media, jetzt KI. Wer jetzt baut, ist vorne. Danach die dritte Umfrage.", 4,
       lambda k: eyebrow("Die Chance im Umbruch") + h2(f"Jedes Fenster geht {m('einmal')} auf.", 84)
       + reihe(*[karte(f'<span style="font-size:96px;letter-spacing:-0.03em;color:{MINT if j == 2 else "#F4F2EC"}">{jahr}</span>', was,
                       "mint" if j == 2 else "neutral", sichtbar=k > j) for j, (jahr, was) in enumerate(aeren)])
       + f'<div style="margin-top:40px;{"" if k >= 4 else "visibility:hidden"}">'
       + pille("Umfrage: Wie groß siehst du die Chance, die LinkedIn mit KI deinem Business bringt?") + '</div>')

# Michael 02.12.: neue Aussage nach dem Frust-Block
neu("KI macht es schlimmer", "M", "Viele setzen jetzt auf KI und machen alles nur noch schlimmer.",
    zitat(f"Viele setzen jetzt auf KI und {c('machen alles nur noch schlimmer!')}", 96), STIL_MITTE)

# Michael 02.12.: Wir sind der Proof of Concept. Nur LinkedIn, sonst nichts. Stufenweise.
nur_linkedin = ["Keine Ads.", "Keine Website.", "Kein E-Mail-Marketing."]
stufen("Proof of Concept", "A", "Wir sind der Proof of Concept. Die ersten Jahre haben wir ausschließlich auf LinkedIn gesetzt. "
       "Wir haben keine Ads geschaltet. Hatten keine Website. Machten kein E-Mail-Marketing. Ausschließlich LinkedIn. "
       "Und seither haben wir über 250 Kunden erfolgreich begleitet und über 1 Million Umsatz allein mit LinkedIn gemacht.", 6,
       lambda k: eyebrow("Unsere Geschichte") + h2(f"Wir sind der {m('Proof of Concept.')}", 96, 30)
       + sub("Die ersten Jahre haben wir ausschließlich auf LinkedIn gesetzt.", 36, 26)
       + reihe(*[karte(f'<span style="white-space:nowrap">{t_}</span>', "", "neutral", "", sichtbar=k >= j + 2, size=40) for j, t_ in enumerate(nur_linkedin)], hoehe=150, top=44)
       + f'<div style="{unsichtbar(k >= 5)}margin-top:34px;font-size:44px;font-weight:700">Ausschließlich {m("LinkedIn.")}</div>'
       + reihe(karte('<span style="white-space:nowrap">' + "Über 250 Kunden" + '</span>', "erfolgreich begleitet.", "mint", "Seither", sichtbar=k >= 6, size=60, text_size=32),
               karte('<span style="white-space:nowrap">' + "Über 1 Mio. € Umsatz" + '</span>', "allein mit LinkedIn.", "mint", "Seither", sichtbar=k >= 6, size=60, text_size=32), hoehe=330, top=28))

neu("Opportunity LinkedIn", "A", "Der Schwenk: Die größte Chance für Selbstständige mit einem Angebot, das verkauft, ist 2027 LinkedIn. Auch deine potenziellen Kunden sind auf LinkedIn. Und KI kann dir die Freude an dieser Plattform zurückgeben.",
    eyebrow("Die größte Chance 2027") + h2(f"Auch deine potenziellen Kunden sind {m('auf LinkedIn.')}", 100, 30)
    + sub("Und KI kann dir die Freude an<br>dieser Plattform zurückgeben.", 44, 40)
    # LinkedIn-Würfel (eigenes Bild, schwarzer Hintergrund freigestellt)
    + f'<img src="{bild(BILDER / "linkedin-wuerfel.png", 640)}" alt="" style="position:absolute;right:260px;bottom:150px;width:440px;height:auto;'
      'filter:drop-shadow(0 40px 60px rgba(0,0,0,.55))">', GRUEN + ";position:relative;overflow:hidden")

denken = ["Ich muss mehr Content posten.", "Ich muss überall kommentieren.", "Ich brauche mehr Reichweite und Follower.", "Auf den Algorithmus hoffen.",
          "Massenweise Copy-&amp;-Paste-DMs schicken.", "LinkedIn den Rücken kehren."]
wirklich = [("Die Richtigen kennen", "Wer genau kauft bei dir, und wo ist diese Person gerade aktiv?"),
            ("Ins Gespräch kommen", "Persönliche Direktnachricht statt noch ein Beitrag."),
            ("Gespräch in Termin verwandeln", "2 bis 3 Nachrichten, dann ein Termin im Kalender.")]


def vergleich_boxen(k, kopf, links_label, links_punkte, rechts_label, rechts_punkte, schluss=""):
    """Pinke Box (bisher, Problem) links, türkise Box (Lösung) rechts.
    Stufen: 1 Überschrift, 2 linke Box komplett, ab 3 rechte Box Punkt für Punkt, danach der Schlusssatz."""
    rechts = "".join(f'<div style="{unsichtbar(k >= j + 3)}display:flex;gap:20px;align-items:flex-start">'
                     f'<div style="width:52px;height:52px;border-radius:14px;background:{MINT};color:#10241A;flex-shrink:0;display:flex;align-items:center;justify-content:center;font-size:26px;font-weight:700">{j + 1}</div>'
                     f'<div><div style="font-size:36px;font-weight:600">{t}</div>'
                     + (f'<div style="font-size:26px;color:#B4AFA6;margin-top:6px">{x}</div>' if x else "") + '</div></div>'
                     for j, (t, x) in enumerate(rechts_punkte))
    links = "".join(f'<div style="display:flex;align-items:flex-start;gap:18px;font-size:34px;line-height:1.3">'
                    f'<span style="color:{CORAL};font-weight:700">✕</span><span style="color:#F4F2EC">{p}</span></div>' for p in links_punkte)
    return (kopf
            + reihe(f'<div class="karte karte-coral" style="{unsichtbar(k >= 2)}flex:1;background:linear-gradient(160deg,#241512,#2B1915);border:1.5px solid {CORAL};border-radius:26px;padding:44px;display:flex;flex-direction:column;justify-content:flex-start;gap:30px">'
                    f'<div style="{MONO}font-size:18px;letter-spacing:.14em;color:{CORAL}">{links_label}</div>{links}</div>',
                    f'<div class="karte karte-mint" style="{unsichtbar(k >= 3)}flex:1;background:linear-gradient(160deg,#10241A,#152C20);border:1.5px solid {MINT};border-radius:26px;padding:44px;display:flex;flex-direction:column;justify-content:flex-start;gap:30px">'
                    f'<div style="{MONO}font-size:18px;letter-spacing:.14em;color:{MINT}">{rechts_label}</div>{rechts}</div>', gap=36, top=40)
            + (f'<div style="margin-top:30px;text-align:center;{unsichtbar(k >= len(rechts_punkte) + 3)}">{schluss}</div>' if schluss else ""))


def denkfehler(k):
    """Stufen: 1 Überschrift, 2 linke Box komplett, 3–5 rechte Box Punkt für Punkt, 6 Schlusssatz."""
    return vergleich_boxen(k, eyebrow("Auf LinkedIn") + h2(f"2026 hat LinkedIn {m('komplett verändert.')}", 72),
                     "WAS DIR NICHT HILFT", denken, "WIE ES WIRKLICH IST", wirklich,
                     '<div style="font-size:34px;font-weight:600">Du musst nicht mehr posten.</div>'
                     f'<div style="font-size:34px;color:{MINT};margin-top:8px">Du darfst verstehen, welche einkommensproduzierenden Aktivitäten deinen Kalender füllen.</div>')

stufen("Denkfehler", "A", "Was die meisten denken: mehr Content, mehr Kommentare, mehr Reichweite. Wie es wirklich ist: die Richtigen kennen, ins Gespräch kommen, Gespräch in Termin verwandeln. Du musst nur wissen, welche EPAs, also einkommensproduzierende Aktivitäten, deinen Kalender füllen.", 6, denkfehler)

def umsatz_beleg(hoehe):
    """Mitteilung „Umsatz letzter Monat“ als Beleg: nur lokal in deck/referenzen/screens/, im öffentlichen Deck ein Platzhalter."""
    datei = WURZEL / "deck" / "referenzen" / "screens" / "caro_moritz_umsatz.png"
    if PRIVAT and datei.exists():
        return f'<img src="{bild(datei, hoehe * 2)}" alt="" style="height:{hoehe}px;width:auto;display:block;border-radius:26px;box-shadow:0 30px 60px -25px #000">'
    return (f'<div style="height:{hoehe}px;width:{round(hoehe * 4.3)}px;border:3px dashed {GELB};border-radius:26px;display:flex;align-items:center;'
            f'justify-content:center;{MONO}font-size:20px;color:{GELB}">SCREENSHOT UMSATZ</div>')


stufen("Case-Teaser", "A", f"Nur einer, als Vorgriff. {r('caro_moritz', 'name')} kamen mit {r('caro_moritz', 'vorher')} im Monat zu uns. Heute sind es {kc('caro_moritz', 'heute')}. {kc('caro_moritz', 'follower')}. Der Hebel: {kc('caro_moritz', 'hebel')}.", 2,
       lambda k: f'<div style="margin-top:30px;display:flex;align-items:center;gap:70px;flex:1">{ref_foto("caro_moritz", 340)}'
       f'<div style="flex:1">' + h2(f'<span style="white-space:nowrap">{r("caro_moritz", "name")}</span>', 64, 0)
       + f'<div style="margin-top:8px;font-size:28px;color:#8C8780">{kc("caro_moritz", "rolle")}</div>'
       # Vorher-Betrag zuerst, Pfeil und Heute-Betrag im zweiten Schritt; Beträge nie umbrechen
       + f'<div style="margin-top:26px;display:flex;align-items:baseline;gap:30px;font-weight:700;white-space:nowrap"><span style="font-size:80px;color:#8C8780">{r("caro_moritz", "vorher")}</span>'
       f'<span style="{unsichtbar(k >= 2)}font-size:60px;color:{MINT}">→</span><span style="{unsichtbar(k >= 2)}font-size:120px;color:{MINT}">{kc("caro_moritz", "heute")}</span></div>'
       f'<div style="margin-top:8px;font-size:30px;color:#B4AFA6">Umsatz im Monat</div>'
       + f'<div style="{unsichtbar(k >= 2)}margin-top:26px;font-size:34px;font-weight:600">{kc("caro_moritz", "follower")}</div>'
       + f'<div style="{unsichtbar(k >= 2)}margin-top:24px;padding-top:18px;border-top:1px solid #34322F"><div style="{MONO}font-size:16px;letter-spacing:.14em;color:{MINT}">DER HEBEL</div>'
         f'<div style="margin-top:8px;font-size:30px;color:#E4E0D8">{kc("caro_moritz", "hebel")}</div></div>'
       + f'<div style="{unsichtbar(k >= 2)}margin-top:26px">{umsatz_beleg(130)}</div>'
       + "</div></div>")  # Michael 02.12.: Satz „Am Ende zeigen wir dir …“ gestrichen

agenda = [("01", "Foundation", "Wo du wirklich stehst und was du verkaufst."),
          ("02", "Voller Kalender", "Qualifizierte Gespräche mit Framework, geplant statt erhofft."),
          ("03", "Deal closen", "Wie aus Gesprächen Kunden werden, ohne Überzeugungsarbeit.")]
stufen("Heute", "M", "Drei Dinge heute. Wörtlich wie im Event-Text.", 3,
       lambda k: eyebrow("Das zeigen wir dir heute") + h2(f"Drei Dinge. {m('Ein System.')}", 84)
       + reihe(*[karte(titel, text, "mint", nr, sichtbar=k > j, size=64) for j, (nr, titel, text) in enumerate(agenda)])
       + f'<div style="margin-top:22px;display:flex">{offen("Kapitelnamen und Überschrift sind Arbeitstitel, Brainstorming läuft", "1", 18)}</div>')


KAPITEL_CASE = {"01": "jeanette", "02": "bettina", "03": "florian"}


def case_einstieg(nr, wer, notiz):
    key = KAPITEL_CASE[nr]
    proof(f"Case · Kapitel {nr}", wer, f"{notiz} {r(key, 'name')}: {r(key, 'ergebnis')} {r(key, 'zusatz')}. {r(key, 'zitat')}", key, "Aus der Praxis")
    if r(key, "ergebnis").startswith("["):
        FOLGE[-1] = (FOLGE[-1][0].replace("</section>", f'<div style="position:absolute;left:96px;bottom:40px;width:900px;display:flex">{offen("Ergebnis in Zahlen und Foto fehlen", "1", 18)}</div></section>'), FOLGE[-1][1])

kapitel("01", "Foundation", "Wo stehst du, was verkaufst du, an wen.", "A", "Kapitel 1. Kurz, als Voraussetzung für alles andere.")
case_einstieg("01", "A", "Jedes Kapitel startet mit einem echten Fall.")

stufen("Alte Welt, neue Welt", "M", "Alte Welt: 150 bis 200 Euro im Monat. Für 20.000 Euro Umsatz brauchst du rund 100 Kunden. Neue Welt: 2.000 Euro einmalig für vier Monate Betreuung. Für dasselbe Ziel 10 Neukunden.", 2,
       lambda k: eyebrow("Alte Welt, neue Welt") + h2(f"Gleiches Ziel. {m('Ein Zehntel der Kunden.')}", 80)
       + reihe(karte(f'<span style="font-size:110px;letter-spacing:-0.04em;color:{CORAL}">100</span><br>Kunden für 20.000 €', "bei 150 bis 200 € im Monat", "coral", "Alte Welt"),
               karte(f'<span style="font-size:110px;letter-spacing:-0.04em;color:{MINT}">10</span><br>Neukunden für 20.000 €', "bei 2.000 € für vier Monate Betreuung", "mint", "Neue Welt", sichtbar=k >= 2), gap=40)
       + f'<div style="margin-top:22px;display:flex">{offen("Zahlen laut Neumann. Quelle auf der Folie nennen?", "1", 18)}</div>')

aufwand = [("Gleiche Einwände", "Bei 200 € und 2.000 € oft identisch. Günstige Kunden sind teils fordernder.", "coral"),
           ("80 % kündigen", "Monatlich kündbare Abos: rund 80 % sind nach einem Monat weg (laut Neumann).", "coral"),
           ("Marge statt Masse", "Weniger Kunden, bessere Betreuung, höhere Bindung. Viele buchen erneut.", "mint")]
stufen("Gleicher Aufwand", "M", "Der Aufwand im Verkauf ist derselbe. Skalierung läuft über Marge, nicht über Masse.", 3,
       lambda k: eyebrow("Warum das so ist") + h2(f"Gleicher Aufwand. {m('Andere Marge.')}", 84)
       + reihe(*[karte(tt, tx, art, sichtbar=k > j, size=40) for j, (tt, tx, art) in enumerate(aufwand)]))

stufen("KI-Moment · Kundensprache", "A", "Live, maximal drei bis vier Minuten. Letzte zehn Kundengespräche oder Testimonials in eine KI, Kundenworte rausziehen, mit dem eigenen Angebotstext vergleichen. Die KI erfindet nichts, sie zeigt dir, was du schon gesagt bekommen hast. Danach: KI ersetzt kein System. Sie macht es leichter zu fahren.", 2,
       lambda k: live_badge() + h2(f"Wie deine Kunden ihr Problem {m('wirklich beschreiben.')}", 76, 28)
       + reihe(karte("Deine letzten 10 Testimonials", label="Schritt 1"), karte("Die KI zieht die Kundenworte raus", label="Schritt 2"),
               karte("Vergleich mit deinem Angebotstext", "Bei den meisten klafft eine Lücke.", "mint", "Schritt 3"), top=44)
       + f'<div style="margin-top:36px;display:flex;gap:24px;align-items:center;{"" if k >= 2 else "visibility:hidden"}">'
       + pille("KI ersetzt kein System. Sie macht es leichter zu fahren.") + "</div>"
       + f'<div style="margin-top:18px;display:flex">{offen("Testimonials für die Demo bereitlegen (nur lokal)", "1", 18)}</div>')

# =====================================================================================================
# TEIL 3 · VOLLER KALENDER
# =====================================================================================================
kapitel("02", "Voller Kalender", "Ihr wisst nicht, woher euer nächstes Gespräch kommt.", "A",
        "Das Problem ist nicht, dass ihr zu wenig verschickt. Das Problem ist, dass ihr nicht wisst, woher euer nächstes Gespräch kommt.")
case_einstieg("02", "A", "Jedes Kapitel startet mit einem echten Fall.")


def balken(monat, wert, hoehe, farbe):
    return (f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:18px;height:100%">'
            f'<div style="font-size:72px;font-weight:700;color:{farbe}">{wert}</div>'
            f'<div style="width:220px;height:{hoehe}px;border-radius:18px 18px 6px 6px;background:{farbe};opacity:.85"></div>'
            f'<div style="{MONO}font-size:20px;letter-spacing:.14em;color:#B4AFA6">{monat}</div></div>')


neu("Zufall statt System", "A", "Im Oktober hattet ihr vielleicht sechs gute Gespräche. Im November keins. Nicht weil ihr schlechter geworden seid. Weil es Zufall war, kein System.",
    eyebrow("Gute Gespräche, Beispiel") + h2(f"Nicht schlechter geworden. Es war {c('Zufall.')}", 80)
    + f'<div style="flex:1;display:flex;align-items:flex-end;justify-content:center;gap:120px;margin-top:30px">'
    + balken("OKTOBER", "6", 420, MINT) + balken("NOVEMBER", "0", 8, CORAL) + "</div>")

stufen("Wie deine Kunden entstehen", "A", "Vergiss das Bild, das du im Kopf hast. Das alles brauchst du nicht. So machen es unsere Kunden. Du schreibst seit Jahren Nachrichten. Genau damit gewinnst du deine Kunden.", 3,
       lambda k: eyebrow("Wie deine Kunden auf LinkedIn entstehen") + h2(f"Vergiss das Bild, {m('das du im Kopf hast.')}", 72)
    # Stufe 2: pinke Box mit allem, was du nicht brauchst (Text weiß)
    + f'<div class="karte karte-coral" style="{unsichtbar(k >= 2)}margin-top:34px;background:linear-gradient(160deg,#241512,#2B1915);border:1.5px solid {CORAL};border-radius:24px;padding:30px 44px">'
      f'<div style="{MONO}font-size:17px;letter-spacing:.14em;color:{CORAL};margin-bottom:18px">DAS BRAUCHST DU ALLES NICHT</div>'
      f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px 60px">{gestrichen(["Jeden Tag posten", "Viral gehen", "Hunderte Kommentare", "Massen-Anfragen verschicken"], weiss=True)}</div></div>'
    # Stufe 3: der ganze Block „So machen es unsere Kunden“
    + f'<div style="{unsichtbar(k >= 3)}display:flex;flex-direction:column;flex:1;min-height:0">'
    + f'<div style="margin-top:22px;text-align:center;{MONO}font-size:18px;letter-spacing:.14em;color:{MINT}">↓ SO MACHEN ES UNSERE KUNDEN</div>'
    # Kundennamen über r(): im öffentlichen Deck Platzhalter, im privaten Bau echt; Alexander ist Alex selbst
    + reihe(karte(r("bettina", "name"), "Gewinnt Kunden aus ihrem bestehenden Netzwerk.", "mint", "Netzwerk", size=36),
            karte("Alexander", "Gewinnt Kunden, weil er Kaufsignale erkennt und darauf gezielt reagiert.", "mint", "Signale", size=36),
            karte(r("rebecca", "name"), "Gewinnt Kunden über gezielte Direktnachrichten.", "mint", "Direktansprache", size=36), top=18)
    + "</div>")

zeilen = [("Content", "1 bis 2 Stunden pro Beitrag, allein", "KI im Sparring, Beitrag in deiner Stimme"),
          ("Outreach", "Manuell, nach Gefühl", "KI schlägt dir die Richtigen vor")]


def vergleich(k):
    kopf = (f'<div style="display:grid;grid-template-columns:260px 1fr 1fr;gap:24px;{MONO}font-size:16px;letter-spacing:.14em;color:#8C8780">'
            f'<div></div><div style="color:{CORAL}">ALTE WELT</div><div style="color:{MINT}">NEUE WELT</div></div>')
    rows = "".join(f'<div style="display:grid;grid-template-columns:260px 1fr 1fr;gap:24px;flex:1">'
                   f'<div style="display:flex;align-items:center;font-size:40px;font-weight:700">{n}</div>'
                   f'{karte(a, art="coral", size=32)}{karte(b, art="mint", size=32, sichtbar=k >= 2)}</div>' for n, a, b in zeilen)
    return (eyebrow("Content und Outreach") + h2(f"Zwei Hebel. Allein {c('trägt keiner.')}", 80)
            + f'<div style="margin-top:44px;flex:1;display:flex;flex-direction:column;gap:24px">{kopf}{rows}</div>')


stufen("Content und Outreach", "A", "Zwei Hebel: Content und Outreach. Beide funktionieren isoliert schlecht. Alte Welt gegen neue Welt.", 2, vergleich)

quellen = [("Empfehlungen", "Systematisiert statt dem Zufall überlassen. Gute Kunden kennen andere gute Kunden."),
           ("Dein Netzwerk", "Aktiviert statt ignoriert."),
           ("Direktansprache", "Die Richtigen, nicht die Vielen.")]
stufen("Drei Quellen", "A", "Drei Quellen, jede mit einer eigenen Aufgabe.", 3,
       lambda k: eyebrow("Woher deine Gespräche kommen") + h2(f"Drei Quellen. {m('Jede mit eigener Aufgabe.')}", 80)
       + reihe(*[karte(tt, tx, "mint", f"Quelle 0{j + 1}", sichtbar=k > j, size=46) for j, (tt, tx) in enumerate(quellen)], hoehe=BOX_H), STIL_MITTE)


def trichter(k, label_stufen=4):
    stufen_ = [("100", "Nachrichten", 100), ("[?]", "Antworten", 74), ("[?]", "Gespräche", 52), ("3 bis 4", "Termine", 34)]
    zeilen_ = "".join(
        f'<div style="{"" if k > j else "visibility:hidden;"}width:{b}%;margin:0 auto;display:flex;align-items:center;justify-content:space-between;'
        f'padding:0 44px;flex:1;border-radius:18px;background:{"linear-gradient(90deg,#10241A,#1a4231)" if j == 3 else "#1C1B1A"};'
        f'border:1.5px solid {MINT if j == 3 else "#34322F"}"><span style="font-size:52px;font-weight:700;color:{MINT if j == 3 else "#F4F2EC"}">{z}</span>'
        f'<span style="{MONO}font-size:20px;letter-spacing:.14em;text-transform:uppercase;color:#B4AFA6">{t_}</span></div>'
        for j, (z, t_, b) in enumerate(stufen_))
    return f'<div style="margin-top:40px;flex:1;display:flex;flex-direction:column;gap:16px">{zeilen_}</div>'


stufen("Rechenbeispiel", "A", "Runterrechnen auf Termine. Aus 100 Nachrichten werden 3 bis 4 Termine. Jede Stufe mit Begründung, nicht in die Einzelschritte gehen.", 4,
       lambda k: eyebrow("Rechenbeispiel, konservativ") + h2(f"Aus 100 Nachrichten werden {m('3 bis 4 Termine.')}", 72)
       + trichter(k) + f'<div style="margin-top:18px;display:flex">{offen("Eure Erfahrungswerte für Antworten und Gespräche, jede Zahl begründet", "1", 18)}</div>')

stufen("KI-Moment · Kontext", "A", "Bevor du jemanden ansprichst: eine Minute Kontext zur Person von der KI. Eine passende Nachricht an fünf Richtige schlägt zwanzig generische an Beliebige. Die Plattformen bestrafen Volumen.", 2,
       lambda k: eyebrow("KI im Alltag") + h2(f"Fünf Richtige schlagen {m('zwanzig Beliebige.')}", 84)
       + reihe(karte(f'<span style="display:block;font-size:110px;line-height:1;color:{CORAL}">20</span>'
                     '<span style="display:block;margin-top:14px;white-space:nowrap">generische Nachrichten</span>', "Die Plattform bestraft Volumen.", "coral", sichtbar=k >= 2),
               karte(f'<span style="display:block;font-size:110px;line-height:1;color:{MINT}">5</span>'
                     '<span style="display:block;margin-top:14px;white-space:nowrap">passende Nachrichten</span>', "Eine Minute KI-Kontext pro Person.", "mint", sichtbar=k >= 2),
               gap=40, hoehe=BOX_H), STIL_MITTE)

schritte_dm = ["Qualifizieren", "Nach-<br>Qualifizieren", "Problem-<br>bewusstsein", "Hilfs-<br>bereitschaft", "Termin"]


def dm_kette(k):
    teile = []
    for j, s in enumerate(schritte_dm):
        letzter = j == len(schritte_dm) - 1
        vis = "" if k > j else "visibility:hidden;"
        if j:
            teile.append(f'<div style="{vis}font-size:48px;color:{MINT};flex-shrink:0">→</div>')
        teile.append(f'<div style="{vis}flex:1;min-height:300px;border-radius:26px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:20px;'
                     f'{"background:linear-gradient(160deg,#10241A,#1a4231);border:1.5px solid " + MINT + ";box-shadow:0 0 80px -30px rgba(125,219,166,.7)" if letzter else "background:#131312;border:1px solid #34322F"}">'
                     f'<div style="{MONO}font-size:20px;color:{MINT}">0{j + 1}</div>'
                     f'<div style="font-size:{44 if letzter else 32}px;font-weight:700;text-align:center;line-height:1.2;color:{MINT if letzter else "#F4F2EC"}">{s}</div></div>')
    return f'<div style="margin-top:70px;display:flex;align-items:center;gap:16px">{"".join(teile)}</div>'


stufen("Framework", "A", "Unser DM-Framework: fünf Schritte vom Kontakt zum Termin. Nur die Namen nennen, nicht die Formulierungen. Kein Pitch, nur Fragen, bis klar ist, ob es passt.", 5,
       lambda k: eyebrow("Das Framework") + h2(f"In 5 Schritten vom Kontakt {m('zum Termin.')}", 84) + dm_kette(k)
       + f'<div style="margin-top:60px;{"" if k >= 5 else "visibility:hidden"}">' + pille("Kein Pitch. Nur Fragen, bis klar ist, ob es passt.") + "</div>", STIL_MITTE)

# =====================================================================================================
# TEIL 4 · DEAL CLOSEN
# =====================================================================================================
kapitel("03", "Deal closen", "Keine Überzeugungsarbeit. Eine Passungsfrage.", "M",
        "Wenn deine Gespräche planbar kommen, ist das Verkaufsgespräch keine Überzeugungsarbeit mehr. Es ist eine Passungsfrage.")
case_einstieg("03", "M", "Jedes Kapitel startet mit einem echten Fall.")

neu("Wer fragt, führt", "M", "Derjenige, der fragt, führt. Ihr seid nicht der Bittsteller.",
    eyebrow("Im Gespräch") + h2(f"Wer fragt, {m('führt.')}", 120)
    + sub("Du bist nicht der Bittsteller.", 36, 20)
    + reihe(offen("Schritt 1", "1"), offen("Schritt 2", "1"), offen("Schritt 3", "1"), top=44))

stufen("Kein Geld gerade", "M", "Der häufigste Satz in Verkaufsgesprächen gerade. Und so gehst du damit um.", 3,
       lambda k: h2(f"{hell('Einwand oder')} {c('Ausrede?!')}", 110)
    + blasen([("„Ich hab gerade kein Geld.“", 4, 4, -3), ("„Ich schlafe noch eine Nacht drüber!“", 50, 2, 3),
              ("„Das muss ich noch mit meinem Bruder besprechen.“", 14, 27, -2), ("„Jetzt ist gerade kein guter Zeitpunkt.“", 54, 50, 4),
              ("„Schick mir erst mal Unterlagen.“", 4, 62, 2), ("„Ich melde mich nach den Feiertagen.“", 44, 76, -3)], 0 if k == 1 else 3 if k == 2 else 6),
    "padding:88px 96px;display:flex;flex-direction:column;background:radial-gradient(1100px 700px at 75% 60%, rgba(232,145,122,.16), transparent 60%), "
    "radial-gradient(800px 500px at 15% 20%, rgba(232,145,122,.08), transparent 60%), #0D0D0D")

muster_bisher = ["Du führst selten echte Gespräche.", "Empfehlungen brauchen selten Einwandbehandlung.",
                 "Du hast kein richtiges CRM.", "Daher fehlt es dir an den richtigen Informationen."]
muster_leicht = [("Du hast automatisch alle LinkedIn-Infos im CRM.", "Mit einem Klick von LinkedIn übernommen und gespeichert."),
                 ("Nach jedem Call hast du eine Gesprächszusammenfassung im CRM.", ""),
                 ("Deine Calls werden analysiert.", "Du erhältst sofort Feedback und eine klare Empfehlung für den Aufbau des Angebotsgesprächs.")]
stufen("KI-Moment · Muster", "A", "Wie es bisher lief: selten echte Gespräche, Empfehlungen brauchen kaum Einwandbehandlung, kein richtiges CRM, also fehlen die Informationen. Was dir mehr Leichtigkeit gibt: LinkedIn-Infos mit einem Klick im CRM, nach jedem Call eine Zusammenfassung, jeder Call wird analysiert, mit Feedback und Empfehlung fürs Angebotsgespräch.", 5,
       lambda k: vergleich_boxen(k, eyebrow("KI im Alltag") + h2(f"Zwei Minuten nach jedem Gespräch. {m('Muster statt Bauchgefühl.')}", 72),
                           "WIE ES BISHER LIEF", muster_bisher, "WAS DIR MEHR LEICHTIGKEIT GIBT", muster_leicht))

neu("Messung", "A", "Wenn ihr eure Zahlen aus diesen drei Bereichen kennt, wie viele Gespräche aus welcher Quelle, wie viele davon zu Kunden werden, dann wisst ihr im Oktober, wie euer Januar aussieht.",
    eyebrow("Die Brücke") + h2(f"Im Oktober wissen, wie dein {m('Januar')} aussieht.", 84)
    + reihe(karte("Welche Quelle", label="Messen"), karte("Wie viele Gespräche", label="Messen"), karte("Wie viele Kunden", label="Messen"),
            karte("Dein Januar", "Planbar.", "mint", "Ergebnis"), gap=24, hoehe=BOX_H), STIL_MITTE)

fazit = [f"Wir leben in einer {c('Vertrauenskrise')}.",
         f"Content gewinnt {c('keine')} Kunden.",
         f"Fünf {tuerkis('Richtige')} schlagen zwanzig Beliebige.",
         f"Ein Transfergespräch bildet die {tuerkis('Brücke')} zwischen Interessent und Abschluss.",
         f"KI ist dein Hebel. Wenn du sie {tuerkis('richtig')} einsetzt."]
stufen("Zwischenfazit", "M", "Fünf Punkte, jeder einzeln. Wechselnde Satzanfänge.", 5,
       lambda k: eyebrow("Was du heute mitnimmst") + f'<div style="margin-top:40px;flex:1;display:flex;flex-direction:column;gap:18px">'
       + "".join(f'<div style="{"" if k > j else "visibility:hidden;"}flex:1;display:flex;align-items:center;gap:30px;background:#131312;border:1px solid #34322F;border-radius:22px;padding:0 40px">'
                 f'<span style="{MONO}font-size:22px;color:{MINT}">0{j + 1}</span><span style="font-size:36px;font-weight:600">{p}</span></div>'
                 for j, p in enumerate(fazit)) + "</div>")

stufen("Stell dir mal vor", "A", "Nicht zusammenfassen, Verlangen setzen. Stell dir mal vor, es ist Januar 2027 und du weißt, woher deine nächsten Gespräche kommen. Dann die Frage stellen und Pause.", 3,
       lambda k: eyebrow("Stell dir mal vor") + h2(f"Es ist Januar 2027.<br><span style=\"{unsichtbar(k >= 2)}\">Du weißt, woher deine {tuerkis('nächsten Gespräche')} kommen.</span>", 84, 30)
       + f'<div style="margin-top:70px;{"" if k >= 3 else "visibility:hidden"}">'
       + sub(f"Würdest du dich {w('sicherer fühlen')}, wenn du das schon heute wüsstest?", 46, 0) + "</div>", STIL_MITTE)

# =====================================================================================================
# TEIL 5 · KAPAZITÄT UND VERTRAUEN
# =====================================================================================================
neu("System muss gefahren werden", "A", "Und jetzt der Teil, den die wenigsten Programme zeigen, weil er nicht sexy ist. Ein System muss gefahren werden. Von euch. Wenn Energie, Schlaf und Erholung nicht mitspielen, ist das beste System nur eine Powerpoint.",
    eyebrow("Der Teil, den kaum einer zeigt", CORAL) + h2(f"Ein System muss {c('gefahren werden.')}", 110, 30)
    + sub("Von dir. Wenn Energie, Schlaf und Erholung nicht mitspielen, ist das beste System nur eine Powerpoint.", 38, 40), STIL_MITTE)

neu("Kapazität", "A", "Dein Umsatz hängt an deiner Kapazität. Nicht als Nebensatz. Als Bedingung.",
    zitat(f"Dein Umsatz hängt an deiner {m('Kapazität.')} Nicht als Nebensatz. Als Bedingung."), STIL_MITTE)

neu("Mühelos", "A", "Echte Performance sieht mühelos aus, weil das System dahinter stimmt. Nicht weil ihr weniger arbeitet. Weil ihr klüger arbeitet und euch besser erholt.",
    zitat(f"Echte Performance sieht {m('mühelos')} aus, weil das System dahinter stimmt."), STIL_MITTE)


def gruender(name, rolle, fakten, bild):
    return (f'<div style="flex:1;background:#131312;border:1px solid #34322F;border-radius:28px;padding:48px;display:flex;align-items:flex-start;gap:44px">{bild}'
            f'<div><div style="font-size:54px;font-weight:700">{name}</div><div style="{MONO}font-size:17px;letter-spacing:.14em;color:{MINT};margin-top:8px;white-space:nowrap">{rolle}</div>'
            + "".join(f'<div style="margin-top:18px;font-size:30px;display:flex;gap:14px"><span style="color:{MINT}">●</span>{f}</div>' for f in fakten)
            + "</div></div>")


neu("Wer wir sind", "A/M", "Bevor wir zeigen, wie wir mit Leuten arbeiten: kurz, wer wir sind. Michael: Skalierung, mehrfach gegründet, zuletzt ein Medienhaus auf über 400 Mitarbeiter. Alex: Sportökonom, über 100 Gespräche mit Leistungssportlern, Trainingstherapeut. Zwei Welten, Business und Leistungssport. Genau da liegt der Unterschied zu jedem, der euch nur mehr Vertrieb beibringt.",
    eyebrow("Die Unternehmensathleten") + h2(f"Auf LinkedIn<br>{m('hat alles begonnen …')}", 84)
    + reihe(gruender("Michael", "BUSINESS & SKALIERUNG", ["Mehrfach gegründet", "Medienhaus auf über 400 Mitarbeiter"], foto("michi", 230)),
            gruender("Alex", "LEISTUNGSSPORT & PERFORMANCE", ["Sportökonom, Trainingstherapeut", "Über 100 Gespräche mit Leistungssportlern"], foto("alex", 230)), gap=36, top=44)
    + '<div style="margin-top:32px">' + pille(f'<span style="display:inline-flex;align-items:center;gap:16px">{kunden_bild(44)}250+ Kunden aus verschiedenen Branchen erfolgreich begleitet</span>') + "</div>")

# Michael 02.12.: Stempel auf Folie 8, rechts oben, leicht gedreht (Terracotta = Dringlichkeit)
STEMPEL_PLAETZE = ("<style>@keyframes plaetzeRein{0%{opacity:0;transform:rotate(10deg) scale(2.2)}"
                   "70%{opacity:1;transform:rotate(10deg) scale(.94)}100%{opacity:1;transform:rotate(10deg) scale(1)}}</style>"
                   '<div style="position:absolute;right:110px;top:90px;transform:rotate(10deg);z-index:5;'
                   'animation:plaetzeRein .45s cubic-bezier(.3,1.4,.5,1) .4s both;padding:9px;border:5px solid #E8917A;border-radius:20px;'
                   'box-shadow:0 0 50px -10px rgba(232,145,122,.5)">'
                   '<div style="border:2px solid #E8917A;border-radius:12px;padding:18px 34px;text-align:center;color:#E8917A;'
                   'text-transform:uppercase;font-weight:800;letter-spacing:.04em;line-height:1.05">'
                   '<div style="font-size:64px">5 Plätze</div><div style="font-size:34px;margin-top:8px">bereits vergeben</div></div></div>')


def first_mover_chance(label, satz, vorne, bild_breite=820, groesse=84, extra=""):
    """Masterclass-Box links, Satz rechts. vorne = Teil des Satzes vor der farbigen Stelle."""
    neu(label, "A", satz,
    f'<div style="flex-shrink:0;width:{bild_breite}px;display:flex;justify-content:center">'
    f'<img src="{bild(BILDER / "ki-content-masterclass-frei.png", 1600)}" alt="KI Content Masterclass" '
    'style="height:860px;width:auto;filter:drop-shadow(0 40px 60px rgba(0,0,0,.7))"></div>'
    + f'<div style="flex:1">{eyebrow("Deine Chance")}'
    + h2(f"{vorne} {m('einer von 10 First Movern')} zu werden.", groesse, 24) + "</div>" + extra,
    "padding:80px 96px;background:radial-gradient(1100px 760px at 25% 50%, #152C20, #0D0D0D);display:flex;align-items:center;gap:60px;position:relative")


first_mover_chance("First Mover · Chance", "Du hast jetzt die Möglichkeit, einer von 10 First Movern zu werden. Der Stempel: 5 Plätze sind bereits vergeben.", "Du hast jetzt die Möglichkeit,",
                   extra=STEMPEL_PLAETZE)  # Michael 02.12.: Stempel wie auf Folie 8
# Michael 01.12.: Ankündigung vorne im Webinar, gleiche Folie mit „heute am Ende“
first_mover_chance("First Mover · Ankündigung", "Du hast heute am Ende die Möglichkeit, einer von 10 First Movern zu werden. Der Stempel: 5 Plätze sind bereits vergeben.",
                   # Umbruch fest (Michael 01.12.): „Ende die Möglichkeit,“ in einer Zeile, dafür Bild etwas schmaler
                   '<span style="white-space:nowrap">Du hast heute am</span><br><span style="white-space:nowrap">Ende die Möglichkeit,</span>',
                   bild_breite=660, groesse=80, extra=STEMPEL_PLAETZE)

neu("Zertifiziert", "A/M", "Und damit du dich darauf verlassen kannst: Wir sind unabhängig vom TÜV Rheinland zertifiziert.",
    f'<div style="text-align:center">{eyebrow("Die Unternehmensathleten")}</div>'
    + '<div style="text-align:center">' + h2(f"Wir sind {m('unabhängig zertifiziert.')}", 92, 18) + "</div>"
    + f'<img src="{bild(BILDER / "tuev-siegel.png", 900)}" alt="TÜV Rheinland zertifiziert, Prüfzeichen ID 0217465951" '
      'style="margin:70px auto 0;width:1100px;height:auto;border-radius:18px;display:block;box-shadow:0 40px 90px -30px #000">', GRUEN.replace("justify-content:center", "justify-content:center;align-items:center"))

# =====================================================================================================
# TEIL 6 · PITCH
# =====================================================================================================
jahr = ["Deine Reichweite hängt weiter vom Zufall ab.", "Wieder posten und hoffen, statt die Richtigen anzuschreiben.",
        "Weiter auf Empfehlungen warten.", "Wieder ein Monat voll, der nächste kein Umsatz.",
        "Zusehen, wie andere über LinkedIn Kunden gewinnen.", "Und am 03.12.2027 stehst du genau da, wo du heute stehst."]
stufen("Ein weiteres Jahr", "A", "Was dich selbst ausprobieren kostet. Punkt für Punkt, ruhig vorlesen.", 7,
       lambda k: eyebrow("Ehrlich gerechnet", CORAL) + h2(f"{hell('Was dich')} {c('selbst ausprobieren')} {hell('kostet.')}", 84) + nummern(jahr, k - 1, CORAL))

stufen("Zwei Optionen", "A", "Wir könnten dich jetzt allein lassen. Option 1: allein weitermachen. Option 2: die Abkürzung, mit der Reihenfolge, die bei über 250 Selbstständigen funktioniert hat.", 2,
       lambda k: eyebrow("Du hast zwei Optionen") + h2(f"Wer willst du {m('2027')} sein?", 84)
       + reihe(karte("Du bleibst jemand, dessen Erfolg vom Zufall abhängt.", "Allein weiter, auf eigene Faust.", "coral" if k >= 2 else "neutral", "Option 1", size=46),
               karte("Du wirst jemand, der 2027 sein erfolgreichstes Jahr erlebt.", "Nutze die Wochen vor Weihnachten und baue mit uns gemeinsam dein KI-Content-System auf.", "mint", "Option 2", sichtbar=k >= 2, size=46), gap=40))

scheitern = ["Wissen sammeln statt Reihenfolge: noch ein Kurs, noch ein Tool.", "Ohne System nach Lust und Laune Beiträge posten.",
             "Nur auf Reichweite schauen: viele Likes, aber keine Anfragen.", "Alles gleichzeitig probieren und nichts durchziehen.",
             "Den Start verschieben: Aus „mach ich im Januar“ wird Sommer, wird nie.", "Allein: niemand sagt dir, wo du falsch abbiegst."]
stufen("Woran es scheitert", "A", "Woran es meistens scheitert. Jeder Punkt ist ein Grund für Option 2.", 7,
       lambda k: eyebrow("Aus über 250 begleiteten Kunden wissen wir", CORAL) + h2(f"{hell('Woran es')} {c('meistens scheitert.')}", 84) + nummern(scheitern, k - 1, CORAL))

neu("Ergebnis zuerst", "A", "Ergebnis vor Weg. Deinen gesamten Social-Media-Content einer Woche in unter einer Stunde produziert. In 8 Wochen aufgebaut, über Jahre nutzen.",
    eyebrow("Das Ergebnis") + h2(f"Dein gesamter Social-Media-Content einer Woche. {m('In unter einer Stunde produziert.')}", 96, 30)
    + sub("In 8 Wochen aufgebaut. Über Jahre nutzen.", 38, 40), GRUEN)

neu("Was ist das konkret", "A", "Also, was ist das jetzt konkret. Ein Satz, der das Produkt definiert. Hat 2025 gefehlt.",
    eyebrow("Was ist das konkret") + h2(f"{m('Foundation.')} Dein LinkedIn Performance System in 90 Tagen.", 84, 30)
    + f'<div style="margin-top:44px;display:flex">{offen("Produktsatz final formulieren (ein Satz)", "1")}</div>', STIL_MITTE)

bausteine = [("Persönliches Onboarding", "Du erhältst einen klaren Fahrplan für dich persönlich. Deine Termine und Zugänge."),
             ("Signature-Framework", f"Deine Nachrichten. Deine Stimme. {hell('Done for you')}, damit du sofort loslegen kannst."),
             ("Outreach-System", "Wir schalten dir dein Outreach-System frei. Die Richtigen finden und ansprechen."),
             ("1:1 Strategie-Begleitung", "Wir begleiten dich persönlich und individuell in allen Calls."
              '<span style="display:block;margin-top:12px;font-size:20px">Sowohl in Strategie-Fragen als auch in den Umsetzungs-Calls.</span>'),
             ("KI-Sprint", "In deinem Tempo fügen wir Step by Step KI-Prozesse hinzu, die deine Kundengewinnung umgehend erleichtern und effizienter machen.")]
DONE_FOR_YOU = (f'<span style="display:inline-flex;align-items:center;gap:10px;padding:8px 18px;border-radius:999px;background:{MINT};color:#10241A;'
                f'font-size:18px;font-weight:700;letter-spacing:.04em"><span style="width:9px;height:9px;border-radius:50%;background:#10241A;'
                f'animation:punktBlinken 1.1s ease-in-out infinite"></span>Done For You</span>')
# Der Weg: 8 Wochen in zwei Phasen (Besprechung 29.11.): 4 Wochen System aufbauen vor Weihnachten, 4 Wochen Begleitung danach
phasen = [("Woche 1 bis 4", "Dein System steht.", "Wir bauen es gemeinsam auf, Woche für Woche in Live-Calls. Du setzt um, wir sind dabei. Vor Weihnachten steht dein KI-Content-System."),
          ("Woche 5 bis 8", "Dein Content ist live.", "Nach Weihnachten gehen deine Beiträge raus. Wir begleiten dich bei deinem echten Content und justieren gemeinsam nach.")]
DONE_WITH_YOU = DONE_FOR_YOU.replace("Done For You", "Done-With-You")
stufen("Der Weg", "M", "Erst jetzt der Weg. Acht Wochen, Done-With-You: Wir machen es gemeinsam, nicht für dich. Woche 1 bis 4: Wir bauen dein System gemeinsam auf, in Live-Calls. Vor Weihnachten steht es. Woche 5 bis 8: Dein Content ist live, wir begleiten dich bei echten Beiträgen und justieren nach. Am Anfang intensiver, danach lockerer.", 3,
       lambda k: eyebrow("Deine 8 Wochen") + h2(f"Dein KI-Content-System. {m('In 8 Wochen.')}", 84)
       + reihe(*[karte(tt, tx, "mint", lab, sichtbar=k > j + 1, size=56, text_size=30, fuss=DONE_WITH_YOU)
                 for j, (lab, tt, tx) in enumerate(phasen)], gap=40, hoehe=BOX_H), STIL_MITTE)

def punkt_sechs_rot(html):
    """Letzte Karte als Warnung: roter Rahmen und rote Zahl, Schrift bleibt weiß und lesbar."""
    i = html.rfind('class="nummer nummer-mint"')
    html = html[:i] + 'class="nummer nummer-coral"' + html[i + len('class="nummer nummer-mint"'):]
    j = html.rfind(f'background:{MINT};color:#10241A')
    return html[:j] + f'background:{CORAL};color:#FFFFFF' + html[j + len(f'background:{MINT};color:#10241A'):]


# First Mover (Infos von unternehmensathleten.com/ki-content-system/first-mover/)
first_mover = [f"{w('8 Wochen live:')} Nach dem Webinar bauen wir das System Woche für Woche gemeinsam auf.",
               f"{w('Done-With-You:')} Direkt an deinem Business. Du setzt um, während wir dabei sind.",
               f"{w('Exklusive Peer-Group:')} Du arbeitest mit maximal 9 anderen First Movern zusammen.",
               f"{w('Deine Fragen zählen:')} Sie fließen direkt in unsere neue Masterclass ein.",
               f"{w('Dankeschön:')} Die fertige Masterclass bekommst du kostenfrei."]
stufen("First Mover", "A", "Was dich als First Mover erwartet. Nur 10 Plätze. Punkt für Punkt: 8 Wochen live, Done-With-You, exklusive Peer-Group mit maximal 9 anderen, deine Fragen fließen in die neue Masterclass ein, und die fertige Masterclass bekommst du als Dankeschön kostenfrei. Und: Die ersten 5 Plätze sind bereits belegt.", 7,
       lambda k: eyebrow("Nur 10 Plätze", CORAL) + h2(f"Werde einer der {m('10 First Mover.')}", 84)
       + punkt_sechs_rot(nummern(first_mover + ["Die ersten 5 Plätze sind bereits belegt."], k - 1, MINT)))


def stimme_gross(key):
    return (f'<div style="flex:1;background:#131312;border:1px solid #34322F;border-radius:28px;padding:48px;display:flex;flex-direction:column;gap:28px">'
            f'<div style="display:flex;align-items:center;gap:26px">{ref_foto(key, 140)}<div><div style="font-size:40px;font-weight:700">{r(key, "name")}</div>'
            f'<div style="{MONO}font-size:16px;letter-spacing:.14em;color:{MINT};margin-top:6px;text-transform:uppercase">{r(key, "rolle")}</div></div></div>'
            f'<div style="flex:1;display:flex;align-items:center;font-size:40px;font-weight:600;line-height:1.3">„{r(key, "zitat")}“</div>'
            f'<div style="padding-top:20px;border-top:1px solid #34322F;font-size:22px;color:#8C8780">{r(key, "nachsatz")}</div></div>')


# Pfad vom gebauten Deck zum Video-Ordner (die private Fassung liegt woanders als die öffentliche)
# Michael 01.12.: Video statt zwei Referenzen mit Fotos. Das Video liegt nur lokal neben dem Deck (video/…, nicht im Repo).
neu("Stimmen · Umsetzungsbegleitung", "A", "Stimmen aus unserer Umsetzungsbegleitung. Video abspielen, es startet beim Hinblättern. Klick aufs Video = Pause.",
    f'<div style="flex:1;display:flex;flex-direction:column;justify-content:center">{eyebrow("Aus unserer Umsetzungsbegleitung")}'
    + h2(f"Teilnehmer{m('stimmen')}", 96) + "</div>"
    + f'<div style="position:relative;flex:0 0 auto;height:904px;aspect-ratio:9/16;border-radius:28px;overflow:hidden;border:1.5px solid {MINT};'
      f'box-shadow:0 0 90px -30px rgba(125,219,166,.6);background:#000">'
    f'<video class="folien-video" src="{VIDEO_PFAD}/reel-1-mix.mp4" poster="{VIDEO_PFAD}/reel-1-mix.jpg" preload="auto" playsinline '
    'style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"></video>'
    f'<div class="video-play" style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none">'
    f'<div style="width:130px;height:130px;border-radius:50%;background:{MINT};display:flex;align-items:center;justify-content:center">'
    f'<div style="width:0;height:0;border-left:46px solid #10241A;border-top:28px solid transparent;border-bottom:28px solid transparent;margin-left:10px"></div></div></div>'
    '<script>(function(){var s=document.currentScript,f=s.closest(".slide"),v=f.querySelector("video"),p=f.querySelector(".video-play");'
    'function zeig(){p.style.display=v.paused?"flex":"none";}v.addEventListener("play",zeig);v.addEventListener("pause",zeig);'
    'v.addEventListener("click",function(e){e.stopPropagation();v.paused?v.play():v.pause();});'
    'new MutationObserver(function(){if(f.classList.contains("active")){v.currentTime=0;v.play().catch(function(){});}else{v.pause();}}).observe(f,{attributes:true,attributeFilter:["class"]});})();</script></div>',
    "padding:88px 96px;background:#0D0D0D;display:flex;flex-direction:row;align-items:center;gap:80px")

neu("Proof · Gruppen-Chat", "A", f"Aus unseren Umsetzungsbegleitungen: {r('chat', 'ergebnis')}. {r('chat', 'zusatz')} Die Zahlen aus dem Trichter sind kein Wunschdenken.",
    # Aufbau wie „Kalender offen“: Text links, Bild rechts, beides zusammen mittig auf der Folie
    f'<div style="flex:0 0 auto">{eyebrow("Ergebnisse")}'
    # genau zwei Zeilen: „4 Neukunden“ / „im September“, keine weiteren Umbrüche
    + "".join(f'<div style="{"margin-top:30px;" if j == 0 else ""}font-size:100px;font-weight:700;letter-spacing:-0.03em;line-height:1.05;white-space:nowrap">{m(z)}</div>'
              for j, z in enumerate(r("chat", "ergebnis").split(" im ", 1)[:1] + ["im " + t for t in r("chat", "ergebnis").split(" im ", 1)[1:]]))
    + f'<div style="margin-top:50px;display:flex">{qr_code(230, link_size=16)}</div></div>'
    + f'<div style="flex-shrink:0">{screen("chat", 460)}</div>',
    "padding:100px 80px;background:linear-gradient(120deg, #0D0D0D 0%, #10241A 100%);display:flex;align-items:center;justify-content:center;gap:100px;position:relative;overflow:hidden")

neu("Einmal aufbauen", "A", "Das Beste daran: Du baust dieses System einmal auf und nutzt es für den Rest deiner Selbstständigkeit. Das System gehört dir. Es läuft komplett ohne uns. Du zahlst uns dafür nichts monatlich.",
    f'<div style="text-align:center">{eyebrow("Das Beste daran")}</div>'
    + f'<div style="margin-top:30px;text-align:center;font-size:96px;font-weight:700;letter-spacing:-0.03em;line-height:1.08">Du baust dieses System {m("einmal")} auf<br>und nutzt es für den Rest deiner Selbstständigkeit.</div>'
    + sub(f"Das System gehört dir. {w('Es läuft komplett ohne uns, ohne monatliche Kosten.')}", 38, 50).replace("max-width:1500px", "max-width:1500px;text-align:center;margin-left:auto;margin-right:auto"),
    GRUEN.replace("justify-content:center", "justify-content:center;align-items:center"))

DREI = ["caro_moritz", "rebecca", "barbara"]   # Alex 02.12.


def drei(key, feld):
    """Feld für die Folie „Drei Cases“: eigene Fassung („drei_…“), sonst das normale Feld."""
    return REF[key].get(f"kc_drei_{feld}") or REF[key].get(f"drei_{feld}") or r(key, feld)


def case_karte(key):
    return (f'<div style="flex:1;background:#131312;border:1px solid #34322F;border-radius:26px;padding:40px;'
            f'display:flex;flex-direction:column;align-items:center;text-align:center;gap:20px">{ref_foto(key, 180)}'
            f'<div style="font-size:42px;font-weight:700">{r(key, "name")}</div>'
            + (f'<div style="font-size:24px;color:#8C8780">{drei(key, "rolle")}</div>' if drei(key, "rolle") else "")
            # Ergebnis immer zwei Zeilen hoch, Ergebnis unten bündig: so stehen die Texte darunter in allen Karten auf einer Linie
            + f'<div style="height:2.2em;display:flex;align-items:flex-end;justify-content:center;font-size:44px;font-weight:700;line-height:1.1;color:{MINT}"><div>{drei(key, "ergebnis")}</div></div>'
            f'<div style="font-size:24px;line-height:1.45;color:#B4AFA6">{drei(key, "hebel")}</div></div>')


neu("Drei Cases", "A", "Drei völlig unterschiedliche Ausgangslagen. Ein identischer Mechanismus: der Moment, in dem jemand sieht, wo er wirklich steht und was als Nächstes dran ist.",
    eyebrow("Wir haben dir heute vorgestellt") + h2(f"Mit unserem {m('System')}", 76)
    + reihe(*[case_karte(k) for k in DREI], top=40, hoehe=600))

markt_fragen = ["Wie viele Stunden sitzt du vor einem leeren Bildschirm?",
                "Wie sehr frustriert es dich, dass am Ende für den ganzen Aufwand nur 50 bis 150 Impressions entstehen?",
                "Wie viel Umsatz lässt du in dieser Zeit liegen?"]
stufen("Marktanker", "A", "Frage in den Chat: Was kostet es dich aktuell, jede Woche deinen Content zu produzieren? Dann Satz für Satz: Wie viele Stunden sitzt du vor einem leeren Bildschirm? Wie sehr frustriert es dich, dass am Ende für den ganzen Aufwand nur 50 bis 150 Impressions entstehen? Wie viel Umsatz lässt du in dieser Zeit liegen? Einfach, weil du kein System hast.", 5,
       lambda k: eyebrow("Frage in den Chat")
       + h2(f"Was kostet es dich aktuell, {c('jede Woche deinen Content zu produzieren?')}", 80, 30)
       + '<div style="margin-top:40px;display:flex;flex-direction:column;gap:22px;max-width:1300px">'
       + "".join(f'<div style="{unsichtbar(k > j + 1)}display:flex;gap:20px;align-items:flex-start;font-size:36px;line-height:1.3">'
                 f'<span style="color:{CORAL};font-weight:700">•</span><span>{q}</span></div>' for j, q in enumerate(markt_fragen))
       + f'<div style="{unsichtbar(k >= 5)}margin-top:14px;font-size:40px;font-weight:700">Einfach, weil du kein System hast.</div></div>', STIL_MITTE)

# Ja-Kette nach dem Marktanker (Michael 01.12.): jede Frage einzeln, jede soll ein inneres „Ja“ auslösen
ja_kette = ["in nur einer Stunde pro Woche deinen gesamten Content zu produzieren?",
            "die freie Zeit für Gespräche mit echten Menschen zu nutzen?",
            "für deine Expertise? Für deine Kunden?",
            "für Umsatz?"]
stufen("Ja-Kette", "A", "Wäre es da nicht deutlich effizienter, in nur einer Stunde pro Woche deinen gesamten Content zu produzieren? Die freie Zeit für Gespräche mit echten Menschen zu nutzen? Für deine Expertise? Für deine Kunden? Für Umsatz? Jede Frage einzeln, kurz Pause lassen.", 5,
       lambda k: eyebrow("Stell dir vor")
       + h2(f"Wäre es da nicht {m('deutlich effizienter,')}", 80, 30)
       + '<div style="margin-top:56px;display:flex;flex-direction:column;gap:34px;max-width:1500px">'
       + "".join(f'<div style="{unsichtbar(k > j + 1)}display:flex;gap:20px;align-items:flex-start;font-size:48px;line-height:1.3">'
                 f'<span style="color:{MINT};font-weight:700">•</span><span>{q}</span></div>' for j, q in enumerate(ja_kette))
       + "</div>", STIL_MITTE)

STEMPEL = ("<style>@keyframes stempelRein{0%{opacity:0;transform:translate(-50%,-50%) rotate(14deg) scale(2.2)}"
           "70%{opacity:1;transform:translate(-50%,-50%) rotate(14deg) scale(.94)}100%{opacity:1;transform:translate(-50%,-50%) rotate(14deg) scale(1)}}</style>"
           # Mitte im oberen rechten Drittel-Kreuzpunkt (x = 2/3, y = 1/3 der Folie), Michael 01.12.
           f'<div style="position:absolute;left:1340px;top:330px;transform:translate(-50%,-50%) rotate(14deg);z-index:5;'
           f'animation:stempelRein .45s cubic-bezier(.3,1.4,.5,1) .15s both;padding:10px;border:5px solid {MINT};border-radius:22px;opacity:.95;'
           f'box-shadow:0 0 50px -10px rgba(125,219,166,.5)">'
           f'<div style="border:2px solid {MINT};border-radius:14px;padding:22px 38px;text-align:center;color:{MINT};text-transform:uppercase;'
           f'font-weight:800;letter-spacing:.04em;line-height:1.05">'
           f'<div style="font-size:52px">1 Neukunde</div><div style="font-size:30px;margin:6px 0">=</div><div style="font-size:66px">100 % ROI</div></div></div>')

stufen("Dein Invest", "A", "Invest, nie Preis. Erst: Künftig kostet dieses Programm 6.780 Euro. Dann: Jetzt, zum Start, für dich 2.750 Euro als Einmalzahlung oder drei Teilbeträge à 995 Euro. Zum Schluss der Stempel: 1 Neukunde, und das System hat sich zu 100 Prozent bezahlt.", 3,
       # Beide Stufen haben dasselbe Gerüst, damit die 6.780 beim Weiterschalten nicht springt
       lambda k: (eyebrow("Dein Invest künftig" if k == 1 else "Webinar-Special am 03.12.2026:")
                  # #B4AFA6 wird in der UA-Fassung zu UA-Grün
                  + '<div style="margin-top:20px;font-size:90px;font-weight:700;letter-spacing:-0.03em;line-height:1">'
                  + ('<span style="color:#B4AFA6">6.780 €</span>' if k == 1 else gestrichen_zahl("6.780 €")) + '</div>'
                  + f'<div style="{unsichtbar(k >= 2)}">'
                  + f'<div style="margin-top:20px;display:flex;align-items:baseline;gap:30px"><div style="font-size:220px;font-weight:700;letter-spacing:-0.04em;line-height:1;color:{MINT}">2.750 €</div>'
                  + '<div style="font-size:44px;color:#B4AFA6">einmalig</div></div>'
                  + '<div style="margin-top:18px;font-size:42px;color:#F4F2EC">oder 995 € monatlich über 3 Monate</div></div>'
                  + (f'<div style="position:absolute;left:250px;bottom:110px;display:flex;align-items:center;gap:22px">{kunden_bild(80)}'
                     '<span style="font-size:26px;line-height:1.35;color:#B4AFA6">250+ Coaches, Berater und B2B-Dienstleister<br>erfolgreich begleitet</span></div>')
                  + (STEMPEL if k >= 3 else "")), GRUEN.replace("padding:88px 96px", "padding:88px 250px") + ";position:relative")

neu("Garantie", "A", "Wir lassen niemanden am Anfang stehen. Kein ROI nach 90 Tagen, dann drei weitere Monate kostenlos. In der Runde, mit priorisierten Hot Seats, mit anderen, die dasselbe durchmachen.",
    eyebrow("Unser Versprechen") + h2(f"Wir lassen niemanden {m('am Anfang stehen.')}", 92)
    + reihe(karte("Kein ROI nach 90 Tagen?", "Das kann passieren.", size=44),
            karte("3 weitere Monate kostenlos", "In der Gruppe, mit priorisierten Hot Seats.", "mint", size=44), gap=40)
    + f'<div style="margin-top:22px;display:flex;gap:20px">{offen("Wie messen wir ROI?", "1", 18)}{offen("Rücktrittsrecht nach dem Workshop?", "1", 18)}</div>')

neu("Return", "M", "Der Trichter von vorhin. Gleiche Optik, gleiche Werte.",
    eyebrow("Zur Erinnerung") + h2(f"Aus 100 Nachrichten werden {m('3 bis 4 Termine.')}", 72) + trichter(4))

def referenz_invest(k):
    """Stufe 1 nur die Frage, Stufe 2 Foto und Zitat vorher, Stufe 3 Zitat heute."""
    key = "barbara"
    return (f'<div style="flex:1;display:flex;align-items:center;gap:90px"><div style="flex:1">'
            + eyebrow(f"Erinnerst du dich an {r(key, 'name')}?") + h2(f"Denkst du, für {r(key, 'name')} {m('hat es sich gelohnt?')}", 64, 24)
            + f'<div style="{unsichtbar(k >= 2)}margin-top:44px;font-size:36px;line-height:1.4;color:#8C8780">„{kc(key, "zitat_vorher")}“</div>'
            + f'<div style="{unsichtbar(k >= 3)}margin-top:30px;font-size:44px;font-weight:600;line-height:1.35;color:{MINT}">„{kc(key, "zitat_heute")}“</div>'
            + f'</div><div style="{unsichtbar(k >= 2)}display:flex;flex-direction:column;align-items:center;gap:18px">{ref_foto(key, 360)}'
            f'<div style="font-size:44px;font-weight:700">{r(key, "name")}</div><div style="font-size:24px;color:#8C8780">{kc(key, "drei_rolle")}</div></div></div>')


stufen("Referenz nach Invest", "A", f"Erst nur die Frage: Denkst du, für {r('barbara', 'name')} hat es sich gelohnt? Dann ihr Satz von vorher: {kc('barbara', 'zitat_vorher')} Dann heute: {kc('barbara', 'zitat_heute')} Danach Kalender öffnen.",
       3, referenz_invest, GRUEN)

nicht = ["… du nur mal gucken willst, was es kostet.", "… du keine 3 Stunden pro Woche investieren kannst.",
         "… du keine Ratschläge annehmen willst.", "… du nicht bereit bist, in dich selbst zu investieren.",
         "… du erst perfekt sein willst, bevor du loslegst.", "… du dir sicher bist, dass du es allein besser kannst."]
stufen("Buch dir keinen Call, wenn", "A", "Ganz klare Qualifizierung. Wir nehmen nicht jeden. Jeden Punkt einzeln.", 7,
       lambda k: eyebrow("Ehrlich gesagt")
       + h2(f'<span style="white-space:nowrap">{hell("Buch dir bitte")} {c("keinen Call,")}</span><br>{hell("wenn …")}', 84) + qr_oben()
       + nummern(nicht, k - 1, CORAL))

schritte = [("01", "Termin wählen", "Du suchst dir einen passenden Termin aus."),
            ("02", "Fragen beantworten", "Ein paar kurze Fragen, damit wir vorbereitet ins Gespräch gehen."),
            ("03", "Engpass-Analyse", "Alex und Michael machen den Call persönlich und schauen sich an, wo du stehst, wo du konkret hin willst, und wenn es passt, laden sie dich ein.")]


TERMINE = [("Donnerstag, 3. Dezember", ["14:00", "15:30", "17:00"]), ("Freitag, 4. Dezember", ["09:30", "11:00", "14:00"])]


def terminauswahl(sichtbar):
    """Buchungsansicht im Stil des alten Bildes (Oktober), jetzt Dezember 2026. Der 1.12.2026 ist ein Dienstag."""
    tage = "".join(f'<div style="color:#8C93A0;font-size:17px">{t}</div>' for t in ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"))
    zellen = '<div></div>'
    for d in range(1, 32):
        if d == 3:
            stil = f"background:{MINT};color:#0D0D0D;font-weight:700"
        elif d == 4:
            stil = f"border:2px solid {MINT};color:{MINT};font-weight:600"
        else:
            stil = "color:#F4F2EC"
        zellen += (f'<div style="display:flex;justify-content:center"><span style="width:44px;height:44px;border-radius:50%;display:flex;'
                   f'align-items:center;justify-content:center;font-size:18px;box-sizing:border-box;{stil}">{d}</span></div>')
    slots = "".join(f'<div style="margin-top:20px;font-size:20px;font-weight:600">{tag}</div><div style="display:flex;gap:12px;margin-top:12px">'
                    + "".join(f'<span style="width:84px;height:42px;border:2px solid {MINT};border-radius:9px;color:{MINT};font-size:18px;'
                              f'display:flex;align-items:center;justify-content:center;font-weight:600">{z}</span>' for z in zeiten) + "</div>"
                    for tag, zeiten in TERMINE)
    links = (f'<div style="width:200px;flex-shrink:0;border-right:1px solid #262A31;padding:30px 26px;display:flex;flex-direction:column;gap:20px">'
             f'<div style="width:62px;height:62px;border-radius:50%;background:#4A5260;display:flex;align-items:flex-end;justify-content:center;overflow:hidden">'
             f'<svg width="50" height="50" viewBox="0 0 24 24"><circle cx="12" cy="9" r="4.5" fill="#9AA3B2"/><path d="M3.5 23c.8-5 4.3-7.5 8.5-7.5s7.7 2.5 8.5 7.5" fill="#9AA3B2"/></svg></div>'
             f'<div style="font-size:24px;font-weight:700">Strategie-Call</div>'
             f'<div style="display:flex;align-items:center;gap:10px;font-size:17px;color:#C9CED6">'
             f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#9AA3B2" stroke-width="2"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>45 Min.</div>'
             f'<div style="display:flex;align-items:center;gap:10px;font-size:17px;color:#C9CED6">'
             f'<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#9AA3B2" stroke-width="2"><rect x="2.5" y="6" width="13" height="12" rx="2"/><path d="m15.5 10.5 6-3.5v10l-6-3.5"/></svg>Zoom</div></div>')
    rechts = (f'<div style="flex:1;padding:28px 26px">'
              f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:22px;font-weight:600">'
              f'<span style="color:#C9CED6">‹</span>Dezember 2026<span style="color:#C9CED6">›</span></div>'
              f'<div style="margin-top:18px;display:grid;grid-template-columns:repeat(7,1fr);row-gap:8px;text-align:center">{tage}{zellen}</div>'
              f'{slots}</div>')
    return (f'<div style="{unsichtbar(sichtbar)}flex:0 0 auto;align-self:center;width:660px;height:660px;box-sizing:border-box;display:flex;'
            f'background:#12161B;border-radius:28px;border:1.5px solid #34322F;box-shadow:0 34px 80px -18px rgba(0,0,0,.7);overflow:hidden;'
            f'font-family:\'Space Grotesk\',sans-serif;color:#F4F2EC">{links}{rechts}</div>')


stufen("So läuft dein Call ab", "A/M", "Auch wenn es selbsterklärend wirkt: einmal klar benennen, wie der Strategie-Call abläuft. Schritt für Schritt.", 4,
       lambda k: eyebrow("Der nächste Schritt") + h2(f"So geht es weiter {m('für dich.')}", 84) + qr_oben()
    + f'<div style="margin-top:44px;flex:1;display:flex;gap:56px">'
    + '<div style="flex:1.1;display:flex;flex-direction:column;gap:22px">'
    + "".join(f'<div style="{unsichtbar(k >= i + 2)}flex:1;display:flex;gap:30px;align-items:center;padding:0 34px;border-radius:24px;{"background:#131312;border:1.5px solid " + MINT if nr == "03" else "border:1px solid #34322F"}">'
              f'<div style="font-family:Newsreader,serif;font-style:italic;font-size:72px;color:{MINT if nr == "03" else "#2C4A3A"}">{nr}</div>'
              f'<div><div style="font-size:36px;font-weight:700">{t}</div><div style="font-size:24px;color:#B4AFA6;margin-top:6px;line-height:1.4">{x}</div></div></div>'
              for i, (nr, t, x) in enumerate(schritte))
    # Terminauswahl als HTML nachgebaut (Michael 01.12.): Webinar 03.12., Termine Do 03.12. nachmittags und Fr 04.12.
    + "</div>" + terminauswahl(k >= 2) + "</div>")

neu("Kalender offen", "A", "QR-Code zum ersten Mal, vor den Boni. Ab sofort ist unser Kalender offen. Nur noch 5 von 10 Plätzen verfügbar. Kein Verkaufsgespräch, kein Risiko. Du kennst den Deal. Jetzt geht es nur darum, ob es für dich passt.",
    '<div style="flex:0 1 760px">'
    f'<div style="display:inline-flex;align-items:center;gap:16px;background:rgba(125,219,166,.1);border:1px solid rgba(125,219,166,.35);border-radius:999px;padding:8px 26px 8px 8px;margin-bottom:28px">'
    f'{kunden_bild(48)}<span style="font-size:20px;font-weight:600;color:#A9E8C5">250+ Kunden erfolgreich begleitet</span></div>'
    f'<h2 style="margin:0;font-weight:700;letter-spacing:-0.03em;line-height:0.98;font-size:92px">Unser Kalender<br>ist ab {m("jetzt offen.")}</h2>'
    f'<div style="margin-top:40px;display:inline-flex;align-items:center;gap:10px;padding:15px 28px;border-radius:999px;background:{CORAL};color:#FFFFFF;font-weight:700;font-size:18px">'
    '<span style="width:8px;height:8px;border-radius:50%;background:#FFFFFF;animation:mintPulse 1.4s infinite"></span>Nur noch 5 von 10 verfügbar!</div>'
    f'<div style="margin-top:38px;{MONO}font-size:22px;line-height:1.5;color:#B4AFA6">Kein Verkaufsgespräch. Kein Risiko. Du kennst den Deal. Jetzt geht’s nur darum, {m("ob es für dich passt.")}</div></div>'
    '<div style="flex-shrink:0;display:flex;flex-direction:column;align-items:center;gap:22px">'
    # QR-Code führt auf https://calendly.com/unternehmensathleten/first-mover (mit zxing geprüft)
    + qr_code(560, link_size=22) + '</div>',
    "padding:100px 80px;background:linear-gradient(120deg, #0D0D0D 0%, #10241A 100%);display:flex;align-items:center;justify-content:center;gap:100px;position:relative;overflow:hidden")

def bonus_karte(nr, titel, text):
    return (f'<div style="flex:1;background:#F0EEE6;color:#141413;border-radius:24px;padding:34px 28px;display:flex;flex-direction:column;gap:16px;'
            f'transform:rotate({(-3, 2, -1, 3, -2)[nr - 1]}deg);box-shadow:0 30px 60px -25px #000">'
            f'<div style="align-self:flex-end;{MONO}font-size:14px;letter-spacing:.12em;background:#141413;color:#F0EEE6;border-radius:8px;padding:6px 12px">BONUS {nr}</div>'
            f'<div style="font-size:34px;font-weight:700;line-height:1.15">{titel}</div><div style="font-size:22px;line-height:1.4;color:#5A564F">{text}</div></div>')


neu("Bonus erste [N]", "M", "Boni einzeln, ausführlich, mit Geschichte. Nur für die ersten [N], die heute buchen. Danach der Gesamtvorteil.",
    '<div style="text-align:center">' + h2(f"Bonus nur für die {m('ersten [N].')}", 92, 0) + "</div>"
    + f'<div style="margin-top:56px;flex:1;display:flex;gap:26px;padding:0 20px">'
    + bonus_karte(1, "Strategie-Call", "Analyse deiner Situation mit Alex oder Michi.")
    + bonus_karte(2, "[Masterclass?]", "Kandidat. Gibt es noch nicht.")
    + bonus_karte(3, "[Bonus 3]", "Kandidat: Athleten-Call für Kopf und Körper.")
    + bonus_karte(4, "[Bonus 4]", "Kandidat: Geschenk mit Proof-of-Concept.")
    + "</div>"
    + f'<div style="margin-top:40px;display:flex;justify-content:center"><div style="background:{CORAL};color:#3A1B12;border-radius:20px;padding:22px 60px;text-align:center">'
      f'<div style="{MONO}font-size:16px;letter-spacing:.16em">DEIN GESAMTVORTEIL</div><div style="font-size:64px;font-weight:700">[Betrag] €</div></div></div>'
    + f'<div style="margin-top:18px;display:flex">{offen("Boni, Werte, Zahl [N] und Gesamtvorteil festlegen", "1", 18)}</div>',
    "padding:70px 96px;background:radial-gradient(1200px 700px at 50% 40%, #152C20, #0D0D0D);display:flex;flex-direction:column")

neu("Webinar-Code", "A", "Exklusiv für die Teilnehmer heute: euer Webinar-Code. Nennt ihn im Strategie-Call.",
    f'<div style="text-align:center">{eyebrow("Nur für dich als Teilnehmer")}</div>'
    + f'<div style="margin:40px auto 0;background:#131312;border:1.5px solid #2C4A3A;border-radius:30px;padding:60px 140px;text-align:center">'
      f'<span style="font-family:Newsreader,serif;font-size:140px;color:{MINT}">“</span>'
      f'<span style="font-size:120px;font-weight:700;letter-spacing:.02em">FIRSTMOVER27</span>'
      f'<span style="font-family:Newsreader,serif;font-size:140px;color:{MINT}">”</span></div>'
    + sub("Nenn ihn im Strategie-Call. Dein Vorteil als Webinar-Teilnehmer.", 38, 44).replace("max-width:1500px", "max-width:1500px;text-align:center;margin-left:auto;margin-right:auto")
    + f'<div style="margin-top:30px;display:flex;justify-content:center">{offen("Was der Code bringt", "0 0 auto", 18)}</div>',
    GRUEN.replace("justify-content:center", "justify-content:center;align-items:center"))

neu("Knappheit", "A", "Die Crew startet am [Datum] mit der Foundation. Wir nehmen [N] Leute auf. Nicht wegen Marketing, sondern weil Hot Seats nur funktionieren, wenn jeder in jedem Call wirklich drankommt. Wer bis [Datum] startet, hat den Roadmap-Call noch vor Weihnachten.",
    eyebrow("Warum die Plätze begrenzt sind", CORAL) + h2(f"Hot Seats funktionieren nur, wenn {c('jeder drankommt.')}", 80)
    + reihe(karte(f'<span style="font-size:96px;color:{CORAL}">[N]</span> Plätze', "Die Zusammensetzung der Runde ist Teil dessen, wofür du investierst.", "coral"),
            karte("Crew-Start am [Datum]", "Foundation-Phase.", size=44),
            karte("Roadmap-Call vor Weihnachten", "Für alle, die bis [Datum] starten.", "mint", size=44))
    + f'<div style="margin-top:22px;display:flex">{offen("Startdatum, Platzzahl, Stichtag", "1", 18)}</div>')

neu("Einwände", "A/M", "Bevor ihr fragt, drei Sachen, die uns oft gefragt werden. Wir stellen sie uns selbst.",
    eyebrow("Das werden wir oft gefragt") + h2(f"Drei Fragen, {m('bevor ihr fragt.')}", 84)
    + reihe(offen("Einwand 1 aus euren Sales-Calls", "1"), offen("Einwand 2", "1"), offen("Einwand 3", "1"), top=44))

d.folien = [alt["Live Q&A"]]
d.ed("Live Q&A", "Stell deine Fragen — wir gehen sie gemeinsam durch, bevor die Plätze weg sind.", "Stelle deine Fragen jetzt direkt in den Chat oder nutze den Q&amp;A-Button.")
# Mitteilung im Apple-Stil: gleitet ein paar Sekunden nach dem Aufrufen der Folie oben rechts herein
# Live Q&A: erste Mitteilung nach 3 s, zweite nach 6 s. Die erste geht bei 12 s, die zweite rutscht an ihren Platz und geht bei 14 s.
MITTEILUNG = (MITTEILUNG_CSS
              + mitteilung("noti-qa-1", 16, f"{NOTI_REIN} 3s forwards,{NOTI_RAUS} 12s forwards", "Ein Strategie-Call wurde soeben über Calendly gebucht.")
              + mitteilung("noti-qa-2", 88, f"{NOTI_REIN} 6s forwards,iosNotiHoch .45s ease-in-out 12.35s forwards,iosNotiRausOben .5s ease-in 14s forwards",
                           "Noch ein Strategie-Call wurde soeben über Calendly gebucht.")
              # 5 s nachdem beide weg sind (14,5 s) kommt eine dritte, steht gut 2 s und geht wieder
              + mitteilung("noti-qa-3", 16, f"{NOTI_REIN} 19.5s forwards,{NOTI_RAUS} 22.7s forwards", "Ein weiterer Strategie-Call wurde soeben über Calendly gebucht."))
QA_QR = f'<div style="position:absolute;right:250px;top:50%;transform:translateY(-50%)">{qr_code(400, link_size=20)}</div>'
FOLGE.append((d.folien[0].replace("padding:120px;", "padding:120px 250px;", 1).replace("</section>", QA_QR + MITTEILUNG + "</section>"), "A/M"))

neu("Finaler CTA", "A", "Der Link steht im Chat. Nehmt euch zwei Minuten, wir warten. Wer heute bucht, ist noch vor Weihnachten startklar. Dann bewusst Pause, nicht weiterreden.",
    eyebrow("Jetzt") + h2(f"Der Link steht im Chat. {m('Wir warten.')}", 120, 30)
    + sub("Nimm dir zwei Minuten. Wer heute bucht, ist vor Weihnachten startklar.", 40, 40), GRUEN)

# =====================================================================================================
# SKRIPT 23.10.2026 · Einleitung, Teil 1 Vertrauen, Pipeline-Umbau, iPhone-Effekt, Boni nach Einwand
# Quelle: Notion „Webinar-Aufbau LinkedIn Performance System 2027 – Script“ und Skript-Review vom 23.10.
# =====================================================================================================
stufen("Hook", "A", "Bevor wir loslegen: Heute geht es um eine Sache. Wir schauen uns gemeinsam an, warum deine Kundengewinnung auf LinkedIn 2026 nicht mehr funktioniert und wieso 2027 noch herausfordernder wird, wenn du eine Sache nicht für dich meisterst.", 2,
       lambda k: eyebrow("Heute geht es um eine Sache")
       + h2(f"Warum deine Kundengewinnung auf LinkedIn 2026 {c('nicht mehr funktioniert.')}", 84, 30)
       + f'<div style="{"" if k >= 2 else "visibility:hidden"}">' + sub(f"Und wieso 2027 noch herausfordernder wird, {w('wenn du eine Sache nicht meisterst.')}", 42, 40) + "</div>", STIL_MITTE)

neu("Gib uns eine Chance", "M", "Doch bevor wir starten: Gib uns eine Chance. Wir wissen, du warst schon bei vielen Webinaren. Du hörst oft das Gleiche und gehst mit mehr Fragezeichen raus als rein. Und gefühlt jeder hat schon mal bei einem Coach gekauft und war enttäuscht. Deshalb zeigen wir dir heute vor allem die Menschen, die mit uns in den letzten 5 Jahren ihr Business aufgebaut haben. Und es lohnt sich, bis zum Schluss dabei zu sein: Am Ende gibt es ein Geschenk.",
    f'<div style="flex:1;display:flex;gap:90px;align-items:center">'
    # Bild: KI-generiert über Higgsfield (Nano Banana 2.1), Teilnehmer wird mit Infos überschüttet
    + f'<img src="{bild(Path(__file__).resolve().parent / "bilder" / "ueberschuettet.jpg", 1100)}" alt="" '
      'style="flex:0 0 auto;height:820px;width:auto;transform:rotate(-3deg);border-radius:30px;border:1.5px solid #34322F;'
      'box-shadow:0 40px 90px -30px #000,0 0 90px -40px rgba(125,219,166,.5)">'
    + '<div style="flex:1;display:flex;flex-direction:column">'
    + eyebrow("Bevor wir starten") + h2(f"Gib uns {m('eine Chance.')}", 112)
    + sub("Du warst schon bei vielen Webinaren. Du hörst oft das Gleiche und gehst mit mehr Fragezeichen raus als rein.", 42, 34)
    + "</div></div>")


def code_box(px=100):
    return (f'<div style="margin:40px auto 0;background:#131312;border:1.5px solid #2C4A3A;border-radius:30px;padding:50px 90px;text-align:center;white-space:nowrap">'
            f'<span style="font-size:{px}px;font-weight:700;letter-spacing:.02em">FIRSTMOVER27</span></div>')


ZENTRIERT = GRUEN.replace("justify-content:center", "justify-content:center;align-items:center")
neu("Deal", "A", "Ein Wort. Kurze Pause.",
    h2(tuerkis("Deal."), 360, 0), "padding:0;display:flex;align-items:center;justify-content:center;background:#0D0D0D")

neu("Code merken", "A", "Diesen Code wirst du heute noch brauchen. Schreib ihn dir jetzt auf oder mach einen Screenshot. Am Ende sagen wir dir, wofür.",
    f'<div style="text-align:center">{eyebrow("Merk dir diesen Code.")}</div>' + code_box()
    + sub(f"Mach einen Screenshot.<br>{w('Du brauchst den Code am Ende.')}", 40, 44).replace("max-width:1500px", "max-width:1500px;text-align:center;margin-left:auto;margin-right:auto"), ZENTRIERT)

neu("Zustand · Kalender", "M", "Erste Frage in den Chat, ganz ohne LinkedIn: Was machst du aktuell, um nächste Woche deinen Kalender zu füllen, ohne auf Empfehlungen zu hoffen?",
    eyebrow("Frage in den Chat")
    + h2(f"Was machst du aktuell, um nächste Woche deinen Kalender zu füllen, {c('ohne auf Empfehlungen zu hoffen?')}", 86, 30), STIL_MITTE)

stufen("Zustand · LinkedIn", "M", "Umfrage im Chat. Die Antworten sind unsere Einwand-Landkarte für den Rest des Webinars.", 2,
       lambda k: eyebrow("Umfrage im Chat")
       + h2(f"Was hält dich ab, {c('regelmäßig wertvollen Content zu posten?')}", 86, 30)
       + antworten(["Keine Zeit", "Keine neuen Ideen", "Angst, mich zu zeigen", "Meine Themen sind längst gesagt",
                    "Ich weiß nicht, wo ich anfangen soll"], CORAL, k >= 2), STIL_MITTE)

stufen("Marktlage · 1 von 2", "A", "1 von 2 Selbstständigen sagt gerade: Ich habe zu wenig Aufträge. Und: Ich kann nicht sagen, wie es in 3 bis 4 Monaten aussieht.", 4,
       lambda k: eyebrow("Die Lage", CORAL)
       + f'<div style="margin-top:30px;font-size:200px;font-weight:700;letter-spacing:-0.04em;line-height:.9;color:{CORAL}">1 von 2</div>'
       + h2(f'<span style="{unsichtbar(k >= 2)}">{hell("Selbstständigen sagt gerade:")}</span> <span style="{unsichtbar(k >= 3)}">{c("Ich habe zu wenig Aufträge.")}</span>', 62, 24)
       + f'<div style="{"" if k >= 4 else "visibility:hidden"}">' + sub(f"Und: {w('Ich kann nicht sagen, wie es in 3 bis 4 Monaten aussieht.')}", 42, 36) + "</div>", STIL_MITTE)


def stat(zahl, text, sichtbar=True):
    return (f'<div class="karte karte-coral" style="{unsichtbar(sichtbar)}flex:1;background:linear-gradient(160deg,#241512,#2B1915);border:1.5px solid {CORAL};border-radius:26px;padding:48px 38px;'
            f'display:flex;flex-direction:column;justify-content:flex-start;gap:20px">'
            f'<div style="font-size:104px;font-weight:700;letter-spacing:-0.04em;line-height:.9;color:{CORAL};white-space:nowrap">{zahl}</div>'
            f'<div style="font-size:34px;font-weight:600;line-height:1.3">{text}</div></div>')


stufen("Marktlage · Zahlen", "A", "Kurz gesagt: Die Stimmung im deutschsprachigen Raum ist schlecht. 48,4 Prozent der Solo-Selbstständigen haben Auftragsmangel. 80,6 Prozent haben Schwierigkeiten, die Geschäftsentwicklung vorherzusagen. Und 85 Prozent der Selbstständigen in unseren Gesprächen sagen: Empfehlungen sind als Lead-Quelle weggebrochen. Es fehlt Planbarkeit. Es fehlen Signale. Es fehlt ein klares System.", 4,
       lambda k: reihe(stat("48,4 %", "der Solo-Selbstständigen haben Auftragsmangel."),
                       stat("80,6 %", "können ihre Geschäftsentwicklung kaum vorhersagen.", k >= 2),
                       stat("85 %", "sagen: Empfehlungen sind als Lead-Quelle weggebrochen.", k >= 3), gap=28, top=0, hoehe=BOX_H)
       + f'<div style="{"" if k >= 4 else "visibility:hidden"}">' + h2(f'<span style="color:#F4F2EC">Es fehlt</span> {c("Planbarkeit.")}', 96, 56) + "</div>",
       STIL_MITTE)

stufen("Alte Welt · Covid", "M", "Alte Welt: Covid hat einen regelrechten Boom ausgelöst. Es war einfach. Die meisten lebten von Empfehlungen, weil der Aufholbedarf riesig war. Und deshalb werden wir immer öfter gefragt, und vielleicht fragst du dich das gerade selbst: Ist LinkedIn tot?", 4,
       lambda k: h2(f"Covid hat einen {m('Boom')} ausgelöst. Es war einfach.", 84)
       + reihe(karte("Aufholbedarf", "Online war plötzlich Pflicht. Es bestand ein großer Nachholbedarf.", size=48, sichtbar=k >= 2),
               karte("Empfehlungen", "Die meisten lebten davon. Der Kalender füllte sich von selbst. Es herrschte eine große Nachfrage.", size=48, sichtbar=k >= 3),
               karte("Vorbei", "Und jetzt fragen sich viele: Ist LinkedIn tot?", "coral", size=48, sichtbar=k >= 4), top=48, hoehe=BOX_H), STIL_MITTE)

stufen("Vertrauenskrise 2027", "A", "Neue Welt: LinkedIn funktioniert. Das Thema ist ein ganz anderes. Wir haben kein LinkedIn-Problem. Wir leben in einer Vertrauenskrise: politische Unsicherheit, Anbieter am Markt, die enttäuscht haben, und KI-Content, der alles überschwemmt.", 5,
       lambda k: reihe(karte("Politische Unsicherheit", "Menschen sind verunsichert und halten Geld zurück.", "coral", size=40),
                       karte("Enttäuschende Anbieter", "Fast jeder hat schon gekauft und wurde enttäuscht.", "coral", size=40, sichtbar=k >= 2),
                       karte("KI-Content überall", "Der Feed ist voll. Niemand weiß mehr, wem er glauben kann.", "coral", size=40, sichtbar=k >= 3),
                       top=0, hoehe=BOX_H)
       + f'<div style="{"" if k >= 4 else "visibility:hidden"}">'
       + h2(f'{hell("Kein LinkedIn-Problem.")}<br><span style="color:{CORAL};{"" if k >= 5 else "visibility:hidden"}">Eine Vertrauenskrise.</span>', 84, 56)
       + "</div>", STIL_MITTE)

stufen("Wendepunkt", "M", "Doch in jeder Krise liegt eine Chance. Krise bedeutet eigentlich nur Wendepunkt. Wer jetzt seine Hausaufgaben macht, geht gestärkt aus der Krise. Doch jede Chance hat nur ein kurzes Fenster.", 3,
       lambda k: zitat(f"Krise heißt Wendepunkt. <span style=\"{'' if k >= 2 else 'visibility:hidden'}\">Wer jetzt seine Hausaufgaben macht, {m('geht gestärkt raus.')}</span>", 84)
       + f'<div style="{"" if k >= 3 else "visibility:hidden"}">' + sub("Doch jede Chance hat nur ein kurzes Fenster.", 40, 50) + "</div>", STIL_MITTE)

fenster = [("1998", "Internet"), ("2010", "Facebook und Instagram"), ("2020", "LinkedIn-Reichweite, kostenfrei"), ("Jetzt", "KI")]
stufen("Chance · Fenster", "M", "1998 war das Internet eine große Chance. 2010 Facebook und Instagram. 2020 schenkte dir LinkedIn enorme Reichweite, völlig kostenfrei. Jetzt erleben wir dank KI die größte Chance. Wenn du sie nutzt. Frage: Wie oft hast du dir bei einer vertanen Chance ein paar Jahre später gesagt: Hätte ich doch …", 5,
       lambda k: eyebrow("Jede Chance hat ein Fenster")
       + f'<div style="{"" if k >= 5 else "visibility:hidden"}">' + h2(f"Jetzt ist {m('KI')} die größte Chance.<br>Wenn du sie nutzt.", 76) + "</div>"
       + reihe(*[karte(f'<span style="font-size:84px;letter-spacing:-0.03em;color:{MINT if j == 3 else "#F4F2EC"}">{jahr}</span>', was,
                       "mint" if j == 3 else "neutral", size=40, sichtbar=k > j) for j, (jahr, was) in enumerate(fenster)], gap=24, top=44, hoehe=BOX_H)
       + f'<div style="margin-top:36px;{"" if k >= 5 else "visibility:hidden"}">' + pille("Frage in den Chat: Wie oft hast du dir schon gesagt: Hätte ich doch …?") + "</div>", STIL_MITTE)

stufen("Chance · Umfrage", "M", "Deshalb noch eine Frage: Wie groß siehst du aktuell die Chance, mit KI dein Business voranzubringen? Und wirst du sie nutzen? Egal, wie du sie siehst: Dein Mitbewerb nutzt sie. Wer KI heute als festen Bestandteil integriert, hat einen Vorsprung, den andere nicht mehr aufholen.", 3,
       lambda k: eyebrow("Umfrage im Chat")
       + h2(f"Wie groß siehst du aktuell die Chance, mit KI dein Business {m('voranzubringen?')}", 76, 30)
       + antworten(["Riesig", "Groß", "Eher klein", "Weiß ich nicht"], sichtbar=k >= 2)
       + f'<div style="margin-top:50px;{"" if k >= 3 else "visibility:hidden"}">' + pille("Egal, wie du sie siehst: Dein Mitbewerb nutzt sie.", CORAL) + "</div>", STIL_MITTE)

stufen("KI ersetzt nichts", "A", "Damit meinen wir nicht, dass du alles an die KI auslagerst. Du kannst mit KI auf Knopfdruck LinkedIn mit Content überschwemmen. Dann hast du enorm viel Müll ohne Resonanz. Oder du lässt dir deine Positionierung per Prompt schreiben. Dann klingst du wie alle anderen, weil die KI nicht weiß, wofür du stehst. KI verstärkt nur, was schon da ist.", 4,
       lambda k: eyebrow("Aber Vorsicht", CORAL)
       + f'<div style="{"" if k >= 4 else "visibility:hidden"}">' + h2(f"{hell('KI verstärkt nur,')} {c('was schon da ist.')}", 84) + "</div>"
       + reihe(karte('<span style="display:block;min-height:2.5em">Content auf Knopfdruck</span>', "Enorm viel Müll, der keine Resonanz erzeugt." if k >= 3 else "", "coral", size=42),
               f'<div style="flex:1;display:flex;{unsichtbar(k >= 2)}">'
               + karte('<span style="display:block;min-height:2.5em">Positionierung per Prompt</span>', "Austauschbar. Die KI weiß nicht, wofür du stehst." if k >= 3 else "", "coral", size=42) + "</div>",
               gap=36, top=44, hoehe=BOX_H), STIL_MITTE)

stufen("Heute 2027", "M", "Heute zeigen wir dir, wie du mit LinkedIn in 2027 Kunden gewinnst. Drei Punkte, einzeln einblenden.", 4,
       lambda k: eyebrow("Heute zeigen wir dir") + h2(f"Wie du mit LinkedIn {m('in 2027 Kunden gewinnst.')}", 84)
       + reihe(*[karte(tt, "", "mint", f"0{j + 1}", sichtbar=k > j + 1, size=46)
                 for j, tt in enumerate(["Wie du in der Vertrauenskrise Vertrauen zurückgewinnst.",
                                         "Woher deine Gespräche kommen, wenn du sie planst statt hoffst.",
                                         "Der iPhone-Effekt: Wie du aus deinen Terminen zahlende Kunden machst."])], hoehe=BOX_H), STIL_MITTE)

# ---- Teil 1 · Vertrauen --------------------------------------------------------------------------------
kapitel("1", "So wirkt Content", "Content kann dir Kunden bringen. Wenn du weißt, wie.", "M", "Teil 1. Wie Content auf LinkedIn funktioniert.")

stufen("Vertrauen braucht Zeit?", "M", "Jetzt wirst du vielleicht sagen: Vertrauen braucht Zeit. Dabei funktionieren wir Menschen ganz anders. Sonst würden wir alle nichts mehr kaufen. Und Menschen kaufen. Nach wie vor.", 2,
       lambda k: zitat(f"„Vertrauen braucht Zeit.“ <span style=\"{'' if k >= 2 else 'visibility:hidden'}\">Dabei kaufen Menschen {m('nach wie vor.')}</span>", 96), STIL_MITTE)

IPHONE = bild(Path(__file__).resolve().parent / "bilder" / "iphone-duo-frei.png", 1300)   # freigestellt über Higgsfield (Background Remover)   # Higgsfield (Nano Banana 2.1), fiktives „iPhone Duo“
stufen("iPhone", "M", "Das iPhone hat es vor ein paar Wochen wieder gezeigt: alle Preise um 100 bis 200 Euro erhöht. Ein neues Modell für 2.500 Euro. Und LinkedIn ist voll von Leuten, die schreiben: Hab ich mir schon geholt. Keiner weiß, ob es funktioniert. Warum? Vertrauen ist immer ein Vorschuss.", 3,
       lambda k: (eyebrow("Ein Beispiel")
                  + h2(f"Apple hat gerade alle Preise um {m('200 €')} angehoben. Und das neue iPhone Duo um {m('<span style=\"white-space:nowrap\">2.500 €</span>')} vorgestellt.", 76, 18)
                  .replace("font-size:76px", "font-size:76px;max-width:1150px"))
       if k == 1 else
       (eyebrow("Ein Beispiel") + '<div style="margin-top:18px;display:flex;align-items:flex-start;gap:80px"><div style="flex:1">'
        + h2(f"Vorbestellungen, noch bevor du es überhaupt {m('in der Hand halten kannst.')}", 76, 0)
        + sub("Lieferzeit mittlerweile Januar 2027.", 40, 34)
        + f'<div style="margin-top:44px;{unsichtbar(k >= 3)}">' + pille("Vertrauen ist immer ein Vorschuss.") + "</div></div>"
        + f'<img src="{IPHONE}" alt="" style="flex:0 0 auto;height:700px;width:auto;margin-right:60px;filter:drop-shadow(0 40px 60px rgba(0,0,0,.6))"></div>'), STIL_MITTE)

fails = ["Akkus, die viel zu schnell leer waren.", "iPhone 4: Antenne an der falschen Stelle. Apple verschenkt Hüllen, statt das Gerät zurückzurufen.",
         "iPhone 6: verbiegt sich in der Hosentasche.", "Und trotzdem: Lieferzeiten über mehrere Monate, ohne es je gesehen zu haben."]
stufen("Apple Fails", "M", "Ich nehme ganz bewusst Apple. Die haben schon so oft etwas falsch gemacht. Akkus. Die Antenne beim iPhone 4, Apple hat Hüllen verschenkt statt das Gerät vom Markt zu nehmen. Ein iPhone, das sich in der Hosentasche verbiegt. Fails über Fails. Und trotzdem wird das neue Modell für 2.500 Euro vorbestellt.", 5,
       lambda k: eyebrow("Fails über Fails", CORAL) + h2(f"{hell('Apple hat')} {c('oft danebengelegen.')} {hell('Und trotzdem kaufen alle.')}", 76)
       + nummern(fails, k - 1, CORAL))

stufen("Was Apple richtig macht", "M", "Weil Apple eines richtig macht: Sie kennen ihre Zielgruppe. Sie kennen deren Bedürfnisse. Und sie verpacken ihre Produkte in die passende Story. Und du hast dieselben Voraussetzungen: Du hast in der Vergangenheit großartige Ergebnisse bei deinen Kunden erzeugt. Du hast großartige Angebote.", 6,
       lambda k: eyebrow("Was Apple richtig macht")
       + reihe(karte("Apple kennt seine Zielgruppe.", label="01", size=44), karte("Apple kennt die Bedürfnisse genau.", label="02", size=44, sichtbar=k >= 2),
               karte("Apple kommuniziert jedes Produkt in der passenden Story.", label="03", size=44, sichtbar=k >= 3), top=36, hoehe=400)
       + f'<div style="margin-top:40px;display:flex;flex-direction:column">'
       + f'<div style="{unsichtbar(k >= 4)}">' + pille("Du hast großartige Ergebnisse bei deinen Kunden erzeugt. Du hast ein großartiges Angebot.") + "</div>"
       + f'<div style="{unsichtbar(k >= 5)}">' + h2(f"Du hast also {m('dieselben Voraussetzungen.')}", 84, 30) + "</div>"
       + f'<div style="{unsichtbar(k >= 6)}">' + h2(c("Dir fehlt die richtige Kommunikation."), 64, 20) + "</div></div>", STIL_MITTE)


def spalte(titel, punkte, art):
    # Inhalt oben ausgerichtet, damit „Weniger davon“ und „Mehr davon“ auf einer Linie stehen
    farbe = MINT if art == "mint" else CORAL
    zeichen = "✓" if art == "mint" else "✕"
    return (f'<div style="flex:1;{"background:linear-gradient(160deg,#10241A,#152C20);border:1.5px solid " + MINT if art == "mint" else "background:#131312;border:1px solid #34322F"};'
            f'border-radius:26px;padding:44px;display:flex;flex-direction:column;justify-content:flex-start;gap:28px">'
            f'<div style="{MONO}font-size:18px;letter-spacing:.14em;color:{farbe}">{titel}</div>{haken(punkte, farbe, zeichen)}</div>')


stufen("Kommunikation 2027", "M", "Vor ein paar Jahren hat es gereicht zu sagen: Ich mache X, und ich mache das so und so. Heute hat jeder schon Erfahrungen damit. Um 2027 Vertrauen zu bekommen, brauchst du weniger Tipps, Expertise und Methode. Und mehr Zielgruppenverständnis, ihre Focus Pain Situations, eine Positionierung, die auf ihr Motiv einzahlt, und eine Brücke: dein transformatives Angebot.", 2,
       lambda k: h2(f"Was 2027 {m('Vertrauen')} schafft.", 84)
       + reihe(spalte("WENIGER DAVON", ["Fach-Content: Tipps und Tricks", "Expertise", "Deine Methode", "Belehrend wirken", "Sich perfekt inszenieren"], "coral"),
               f'<div style="flex:1;display:flex;{unsichtbar(k >= 2)}">'
               + spalte("MEHR DAVON", ["Zielgruppenverständnis", "Bedürfnisse und Focus Pain Situations",
                                       f"Positionierung auf das {m('verkaufspsychologische')} Motiv deiner Zielgruppe",
                                       "Eine Brücke bauen: dein transformatives Angebot"], "mint") + "</div>", gap=36, top=44))

stufen("UA OS", "M", "Stell dir vor, du hast ein System: unser UAPS. Maximal drei bis vier Minuten: Deine letzten zehn Testimonials in die KI, sie zieht die Kundenworte raus, du vergleichst mit deinem Angebotstext. Die KI erfindet nichts, sie zeigt dir, was du schon gesagt bekommen hast. KI ersetzt kein System. Sie macht es leichter zu fahren.", 2,
       lambda k: h2(f"Stell dir vor, du hast ein System: {m('UAPS.')}", 80, 28)
       + reihe(karte("Deine letzten 10 Testimonials", label="Schritt 1"), karte("Die KI zieht die Kundenworte raus", label="Schritt 2"),
               karte("Vergleich mit deinem Angebotstext", "z.&nbsp;B. deinem LinkedIn-Profil.<br>Und sieht sofort, was du optimieren kannst.", "mint", "Schritt 3"), top=44)
       + f'<div style="margin-top:36px;display:flex;gap:24px;align-items:center;{"" if k >= 2 else "visibility:hidden"}">'
       + pille("KI gewinnt nicht deine Kunden. Sie hilft dir, gezielter voranzukommen.") + "</div>")

stufen("UAPS · Akquise-Copilot", "A", "Stell dir vor, du hast ein System: UAPS. Unser Akquise-Copilot prüft deine bestehenden Kontakte, schlägt dir passende Vernetzungen vor und gibt dir stets drei Vorschläge, wie deine DM für den nächsten Schritt passend formuliert ist. KI übernimmt nicht dein LinkedIn.", 2,
       lambda k: h2(f"Stell dir vor, du hast ein System: {m('UAPS.')}", 80, 28)
       + reihe(karte("Unser Akquise-Copilot prüft deine bestehenden Kontakte", label="Schritt 1"),
               karte("Schlägt dir passende Vernetzungen vor", label="Schritt 2"),
               karte("Gibt dir stets 3 Vorschläge, wie deine DM für den nächsten Schritt passend formuliert ist", "", "mint", "Schritt 3"), top=44)
       + f'<div style="margin-top:36px;display:flex;gap:24px;align-items:center;{"" if k >= 2 else "visibility:hidden"}">'
       + pille("KI übernimmt nicht dein LinkedIn. Sie hilft dir, strukturiert und gezielt voranzukommen.") + "</div>")

# ---- Teil 2 · Volle Pipeline ---------------------------------------------------------------------------
kapitel("2", "Deine Stimme", "Klingt das wirklich nach mir?", "A", "Teil 2. Wie die KI nach dir klingt, statt generischem Einheitsbrei.")

weg = [("40", "Nachrichten an die Richtigen", False), ("70", "Kontakte", False), ("28", "DM-Gespräche", False),
       ("3 bis 4", "Termine im Kalender", True), ("1 bis 2", "neue Kunden, je nach Abschlussquote", True)]


def rechenweg(k=99, zeilen=None):
    html = "".join(
        f'<div style="{"" if k > j else "visibility:hidden;"}width:1100px;margin:0 auto;flex:1;display:flex;align-items:center;gap:40px;padding:0 50px;border-radius:20px;'
        f'{"background:linear-gradient(90deg,#10241A,#1a4231);border:1.5px solid " + MINT if gut else "background:#1C1B1A;border:1px solid #34322F"}">'
        f'<div style="width:260px;font-size:60px;font-weight:700;color:{MINT if gut else "#F4F2EC"}">{z}</div>'
        f'<div style="font-size:34px;color:{"#F4F2EC" if gut else "#B4AFA6"}">{t_}</div></div>'
        for j, (z, t_, gut) in enumerate(zeilen or weg))
    return f'<div style="margin-top:40px;flex:1;display:flex;flex-direction:column;gap:14px">{html}</div>'


weg_100 = [("100", "Massennachrichten", False), ("70", "Kontakte", False), ("28", "DM-Gespräche", False),
           ("3 bis 4", "Termine im Kalender", True), ("1 bis 2", "neue Kunden, je nach Abschlussquote", True)]
weg_100_40 = [(gestrichen_zahl("100") + f' <span style="color:{MINT}">40</span>', "Nachrichten an die Richtigen", False),
              (gestrichen_zahl("70"), "Kontakte", False), (gestrichen_zahl("28"), "DM-Gespräche", False)] + weg_100[3:]

stufen("Nachrichten · 100", "A", "So lief Outreach bisher: 100 Massennachrichten. Daraus wurden 3 bis 4 Termine, je nach Abschlussquote 1 bis 2 neue Kunden. Heute brauchst du nicht mehr 100, sondern nur noch 40, die richtigen, für dasselbe Ergebnis. Die KI zeigt dir mit Signalen, wen du ansprechen solltest und warum gerade jetzt.", 7,
       lambda k: eyebrow("Rechenbeispiel")
       + (h2(f"{c('Statt 100 wahllos.')}<br>{m('Nur noch 40,')} {tuerkis('die Richtigen.')} {m('Mit UAPS.')}", 72) if k >= 7 else
          h2(f"Aus 100 Nachrichten werden<br>{m('1 bis 2 Kunden.')}", 72))
       + rechenweg(k, weg_100_40 if k >= 6 else weg_100))


# Michael 01.12.: positiv geframt, Mint statt Terracotta
stufen("Reichweite", "A", "Wir haben dieses System in den letzten Wochen mehrfach getestet. Das sind unsere Ergebnisse: Screenshots aus unserer LinkedIn-Statistik.", 2,
       lambda k: eyebrow("Unsere Ergebnisse") + h2(f"Wir haben dieses System in den letzten Wochen {m('mehrfach getestet.')}", 72)
    # Screenshots aus der LinkedIn-Statistik: viel Reichweite, Breite der Karten nach Seitenverhältnis der Bilder
    + f'<div style="{unsichtbar(k >= 2)}margin-top:44px;display:flex;gap:28px;justify-content:flex-start;height:500px">'
    + "".join(f'<div class="karte karte-mint" style="flex:0 0 auto;height:100%;background:linear-gradient(160deg,#10241A,#152C20);border:1.5px solid {MINT};border-radius:24px;padding:14px;box-sizing:border-box">'
              f'<img src="{bild(BILDER / datei, 1100)}" alt="" style="height:100%;width:auto;border-radius:14px;display:block"></div>'
              for datei in ("reichweite-1.png", "reichweite-2.png")) + "</div>", STIL_MITTE)

stufen("Das meinen wir nicht", "A", "Und damit meinen wir nicht solche Nachrichten. Ich habe diese Woche wieder zwei, drei davon bekommen. Kurz vorlesen. Das meinen wir nicht. Wir meinen persönliche Nachrichten an die Richtigen.", 2,
       lambda k:     eyebrow("Wenn wir von DMs sprechen …", CORAL) + h2(f"{hell('Solche Nachrichten')} {c('meinen wir nicht.')}", 84)
    # Echte Pitch-Nachrichten an Alex, Absender, Profilbilder und Vorname unkenntlich gemacht
    + reihe(*[f'<div class="karte karte-coral" style="{unsichtbar(k >= 2)}flex:1;background:linear-gradient(160deg,#241512,#2B1915);border:1.5px solid {CORAL};border-radius:24px;padding:14px">'
              f'<img src="{bild(BILDER / f"pitch-nachricht-{i}.png", 900)}" alt="" style="width:100%;height:100%;object-fit:contain;border-radius:14px;display:block"></div>'
              for i in (1, 2, 3)], gap=28, top=50, hoehe=392), STIL_MITTE)

stufen("Rechenweg", "A", "Das macht das Ergebnis messbar. Aus 40 Nachrichten an die Richtigen werden 3 bis 4 Termine. Je nach Abschlussquote sind das 1 bis 2 neue Kunden. Und im persönlichen Gespräch kommt dein größter USP voll zur Geltung: deine Persönlichkeit.", 5,
       lambda k: eyebrow("Rechenbeispiel, konservativ") + h2(f"Aus 40 Nachrichten werden {m('1 bis 2 Kunden.')}", 72) + rechenweg(k)
       + f'<div style="margin-top:16px;display:flex">{offen("Erfahrungswerte für Antworten und Gespräche, jede Zahl begründet", "1", 18)}</div>')

# ---- Teil 3 · Abschluss --------------------------------------------------------------------------------
kapitel("3", "Leicht gemacht", "Kostet dich keine Zeit. Bringt dir mehr, als es kostet.", "M", "Teil 3. Warum so ein System einfach ist und dir mehr bringt, als es kostet.")

def rechenzeichen(z, sichtbar):
    return (f'<div style="{unsichtbar(sichtbar)}flex:0 0 auto;align-self:center;font-size:120px;font-weight:700;line-height:1;color:{MINT}">{z}</div>')


stufen("iPhone-Effekt", "M", "Beim iPhone macht keiner eine Einwandbehandlung. Wenn dein Angebot und deine Pipeline zusammenspielen, wird dein Abschluss zum Selbstläufer. Das ist der iPhone-Effekt.", 4,
       lambda k: eyebrow("Der iPhone-Effekt")
       + h2(f"Beim iPhone macht {m('keiner eine Einwandbehandlung.')}", 96, 30)
       + reihe(karte("Vertrauen", "Dein Angebot trifft die Zielgruppe.", size=48, sichtbar=k >= 2), rechenzeichen("+", k >= 3),
               karte("Volle Pipeline", "Die Richtigen sprechen mit dir.", size=48, sichtbar=k >= 3), rechenzeichen("=", k >= 4),
               karte("Selbstläufer", "Der Abschluss passiert fast von allein.", "mint", size=48, sichtbar=k >= 4), top=50, hoehe=BOX_H)
       # Wie eine Formel: Titel und Texte aller Karten mittig auf einer Höhe, + und = genau dazwischen
       .replace("justify-content:flex-start;gap:18px", "justify-content:center;gap:18px"), STIL_MITTE)

iphone_uaps = [f"Mit Content erstes {tuerkis('Vertrauen')} aufbauen.",
               f"Die {tuerkis('richtigen')} Menschen ansprechen.",
               f"Mit DMs die {tuerkis('Brücke')} von deinem Content zum Angebot bauen.",
               f"Ein passendes Transfergespräch schafft {tuerkis('Vertrauen &amp; Problembewusstsein')}.",
               f"Im Angebotsgespräch deinen Kunden {tuerkis('gewinnen')}."]
stufen("iPhone-Effekt · UAPS", "M", "Der iPhone-Effekt mit dem UAPS nachgebaut. Fünf Schritte, jeder einzeln.", 5,
       lambda k: eyebrow("Der iPhone-Effekt mit dem UAPS") + f'<div style="margin-top:40px;flex:1;display:flex;flex-direction:column;gap:18px">'
       + "".join(f'<div style="{"" if k > j else "visibility:hidden;"}flex:1;display:flex;align-items:center;gap:30px;background:#131312;border:1px solid #34322F;border-radius:22px;padding:0 40px">'
                 f'<span style="{MONO}font-size:22px;color:{MINT}">0{j + 1}</span><span style="font-size:36px;font-weight:600">{p}</span></div>'
                 for j, p in enumerate(iphone_uaps)) + "</div>")

# ---- Pitch -----------------------------------------------------------------------------------------------
stufen("Garantie 2027", "A", "Unsere Zufriedenheitsgarantie. Über Weihnachten kommt etwas dazwischen, Familie, eine Erkältung? Irgendwas läuft nicht rund, der Content, der rauskommt, macht dich nicht happy? Jeder, der jetzt First Mover wird, profitiert nicht nur davon, dass wir Done-With-You das gesamte System aufbauen, sondern kann 2027, egal wann, beim Start der nächsten Runde noch einmal komplett dabei sein. Das heißt: Du startest noch einmal bei Woche 1. Und du hast wieder die vollen 8 Wochen Support.", 6,
       # Siegel „100 % zufrieden“ über Higgsfield erzeugt; schwarzer Grund verschwindet per mix-blend-mode. Siegel rechts neben den Karten.
       lambda k: eyebrow("Unser Versprechen") + h2(f"Unsere {tuerkis('Zufriedenheitsgarantie.')}", 92)
       + '<div style="margin-top:36px;display:flex;align-items:center;gap:40px"><div style="flex:1;display:flex;flex-direction:column">'
       # Michael 01.12.: die zwei Problem-Karten einzeln einblenden; statt Masterclass-Pille zwei Punkte in der Mint-Karte
       + reihe(karte(f'<span style="color:{CORAL}">Über Weihnachten kommt etwas dazwischen?</span>', "Familie? Eine Erkältung?", "coral", size=38, sichtbar=k >= 2),
               karte(f'<span style="color:{CORAL}">Irgendwas läuft nicht rund?</span>', "Der Content, der rauskommt, macht dich nicht happy.", "coral", size=38, sichtbar=k >= 3),
               gap=30, top=0, hoehe=330)
       + reihe(karte(f'<span style="color:{MINT}">Du bist 2027 beim Start der nächsten Runde noch einmal komplett dabei. Egal wann.</span>',
                     "".join(f'<div style="{unsichtbar(k >= 5 + j)}display:flex;align-items:center;gap:18px;margin-top:{6 if j else 0}px;color:#F4F2EC">'
                             f'<span style="width:12px;height:12px;border-radius:50%;background:{MINT};box-shadow:0 0 12px {MINT};flex-shrink:0"></span>{p_}</div>'
                             for j, p_ in enumerate(["Nochmal bei Woche 1 starten", "Volle 8 Wochen Support"])),
                     art="mint", size=40, text_size=32, sichtbar=k >= 4),
               gap=30, top=24, hoehe=310) + "</div>"
       + f'<img src="{bild(BILDER / "siegel-zufrieden.png", 900)}" alt="100 % zufrieden" '
         f'style="{unsichtbar(k >= 4)}flex-shrink:0;width:460px;height:460px;mix-blend-mode:lighten;margin:-30px -30px -30px 0"></div>')

neu("Return 2027", "A", "Erinnerst du dich? Aus 40 Nachrichten an die Richtigen werden 3 bis 4 Termine, je nach Abschlussquote 1 bis 2 neue Kunden.",
    # Gleiche Zeilen wie im Rechenbeispiel (100 → 40, 70 und 28 durchgestrichen)
    eyebrow("Zur Erinnerung") + h2(f"Aus 40 Nachrichten werden<br>{m('1 bis 2 Kunden.')}", 72) + rechenweg(zeilen=weg_100_40))


def bonus_karte_bild(nr, titel, datei, fuellen=True, neu_stern=False):
    """Bonus-Karte: Label, Titel, Bild. fuellen=True schneidet Fotos randlos zu, sonst steht das Bild frei (Produktboxen)."""
    stern = (f'<div style="position:absolute;top:-34px;right:-30px;width:132px;height:132px;transform:rotate(14deg);z-index:2;'
             f'background:{CORAL};display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:800;letter-spacing:.04em;color:#FFFFFF;'
             'clip-path:polygon(50% 0%,61% 18%,82% 9%,80% 31%,100% 38%,86% 55%,98% 75%,76% 78%,70% 100%,52% 87%,33% 100%,26% 79%,4% 77%,15% 57%,0% 38%,20% 30%,18% 9%,39% 18%)">NEW</div>'
             if neu_stern else "")
    bild_stil = ("width:100%;height:100%;object-fit:cover;border-radius:16px" if fuellen
                 else "width:100%;height:100%;object-fit:contain;filter:drop-shadow(0 24px 30px rgba(0,0,0,.6))")
    return (f'<div class="karte karte-mint" style="position:relative;flex:1;height:560px;background:linear-gradient(160deg,#10241A,#152C20);border:1.5px solid {MINT};'
            f'border-radius:26px;padding:30px 28px;display:flex;flex-direction:column;gap:14px;box-shadow:0 0 80px -30px rgba(125,219,166,.6)">{stern}'
            f'<div style="{MONO}font-size:16px;letter-spacing:.14em;color:{MINT}">BONUS {nr}</div>'
            f'<div style="font-size:34px;font-weight:700;line-height:1.15;min-height:2.3em">{titel}</div>'
            f'<div style="flex:1;min-height:0"><img src="{bild(BILDER / datei, 900)}" alt="" style="{bild_stil}"></div></div>')


def versteckt(sichtbar, html):
    """Blendet ein fertiges Element aus, ohne das Layout zu verschieben."""
    return html if sichtbar else html.replace(' style="', ' style="visibility:hidden;', 1)


stufen("Boni nach Einwand", "M", "Dein exklusiver Webinar-Bonus. Bonus 1: der 2027 Re-Start Joker. Bonus 2: unsere LinkedIn Masterclass. Bonus 3: der Signature Workshop im Wert von 2.750 Euro, für dich kostenfrei. Bonus 4, ganz neu: die KI Content Masterclass.", 5,
    lambda k: '<div style="text-align:center">' + h2(f"Dein exklusiver {m('Webinar-Bonus.')}", 84, 0) + "</div>"
    + '<div style="margin-top:70px;display:flex;gap:28px;padding:0 10px">'
    # Bilder: Joker, Starterpaket und KI-Box über Higgsfield erzeugt; LinkedIn-Box ist das bestehende Produktbild
    + versteckt(k >= 2, bonus_karte_bild(1, "2027 Re‑Start Joker", "bonus-joker.jpg"))
    + versteckt(k >= 3, bonus_karte_bild(2, "LinkedIn Masterclass", "linkedin-masterclass.png", fuellen=False))
    + versteckt(k >= 4, bonus_karte_bild(3, 'Signature Workshop<span style="display:block;margin-top:6px;font-size:21px;font-weight:600;color:#B4AFA6">im Wert von 2.750 €, kostenfrei</span>', "bonus-signature-workshop.jpg"))
    + versteckt(k >= 5, bonus_karte_bild(4, "KI Content Masterclass", "ki-content-masterclass-frei.png", fuellen=False))   # „NEU“ steht schon auf der Box
    + "</div>" + (kurze_mitteilung("noti-boni", 0.3) if k == 5 else ""),
    "padding:70px 96px;background:radial-gradient(1200px 700px at 50% 40%, #152C20, #0D0D0D);display:flex;flex-direction:column;justify-content:center")

neu("Code einlösen", "A", "Erinnerst du dich an den Code vom Anfang? Dieses Angebot, die Zufriedenheitsgarantie und der gesamte Bonus gelten nur für dich, weil du jetzt im Webinar dabei warst. Damit wir wissen, dass du dabei warst, nenne diesen Code im Call.",
    f'<div style="text-align:center">{eyebrow("Erinnerst du dich an deinen Code?")}</div>' + code_box()
    + sub(f"Dieses Angebot, die Zufriedenheitsgarantie und der gesamte Bonus gelten nur für dich, weil du jetzt im Webinar dabei warst.<br>{w('Damit wir wissen, dass du dabei warst, nenne diesen Code im Call.')}", 36, 40).replace("max-width:1500px", "max-width:1400px;text-align:center;margin-left:auto;margin-right:auto")
    + f'<div style="margin-top:40px;display:flex;justify-content:center">{qr_code(240, link_size=16)}</div>', ZENTRIERT)

neu("iPhone-Effekt · Schluss", "A", "Zum Schluss: Wenn dein Angebot und deine Pipeline zusammenspielen, verkaufst du wie Apple. Ohne Einwandbehandlung. Das ist der iPhone-Effekt. Und genau den bauen wir in 90 Tagen mit dir.",
    f'<div style="text-align:center">{eyebrow("Zum Schluss")}</div>'
    + f'<div style="margin-top:30px;text-align:center;font-size:104px;font-weight:700;letter-spacing:-0.03em;line-height:1.05">Vertrauen plus volle Pipeline<br>ist dein {m("iPhone-Effekt.")}</div>'
    + sub("Kein Überzeugen. Keine Einwandbehandlung. Menschen, die längst wissen, dass du das Richtige für sie bist.", 38, 44).replace("max-width:1500px", "max-width:1400px;text-align:center;margin-left:auto;margin-right:auto"),
    ZENTRIERT)


# =====================================================================================================
# NEUER MITTELTEIL 03.12.2026 · nach Besprechung Michael (Transkript 18.11.2026)
# Versprechen: KI-Content-System. Drei Glaubenssätze: 1. Warum jetzt (LinkedIn + KI), 2. Klingt das nach mir?,
# 3. So ein System ist einfach und spart mehr Zeit, als es kostet. Sportlogik ja, Sportbegriffe nein.
# Einstieg, „Für wen das ist“, „Wer wir sind“ und der Pitch bleiben wie im Deck vom 27.10.
# =====================================================================================================
stufen("Hook · Content", "A", "Bevor wir loslegen: Heute geht es um eine Frage, die sich gerade viele stellen. Lohnt sich Content auf LinkedIn überhaupt noch? Und warum KI das gerade komplett neu verteilt.", 2,
       lambda k: eyebrow("Heute geht es um eine Frage")
       + h2(f"Lohnt sich Content auf LinkedIn {c('überhaupt noch?')}", 96, 30)
       + f'<div style="{unsichtbar(k >= 2)}">' + sub(f"Und warum KI gerade {w('alles noch einmal auf null setzt.')}", 42, 40) + "</div>", STIL_MITTE)

heute_drei = ["Warum LinkedIn und KI gerade noch einmal alles verändern.",
              "Wie die KI nach dir klingt. Statt generischem Einheitsbrei.",
              "Wie einfach so ein System im Alltag für dich funktioniert."]
stufen("Heute · Drei Dinge", "M", "Wir zeigen dir heute drei Dinge. Einzeln einblenden. Zum Schluss den Loop öffnen: Warum du kein Technik-Profi sein musst, um dieses System zu nutzen. Das lösen wir in Teil 3 auf.", 5,
       lambda k: eyebrow("Heute zeigen wir dir") + h2(f"Drei Dinge für dein {m('KI-Content-System.')}", 84)
       + reihe(*[karte(tt, "", "mint", f"0{j + 1}", sichtbar=k > j + 1, size=42) for j, tt in enumerate(heute_drei)], hoehe=BOX_H)
       + f'<div style="margin-top:36px;{unsichtbar(k >= 5)}">'
       + pille(f"Warum du {w('kein Technik-Profi')} sein musst, um dieses System zu nutzen!") + "</div>")

# ---- Teil 1 · Warum jetzt ---------------------------------------------------------------------------------
frust = ["Der Algorithmus hat sich verändert.", "Die Impressions sind eingebrochen.",
         "Jeden Tag eine Stunde für einen einzigen Beitrag.", "Mir gehen die Ideen aus.",
         "Es reagiert sowieso niemand.", "Für 50 Impressions lohnen sich keine zwei Stunden."]
stufen("Frust · Content", "M", "Abholen. Wir wissen, viele sind auf LinkedIn frustriert. Ja, der Algorithmus hat sich verändert. Ja, die Impressions sind gesunken. Jeden Tag eine Stunde, die Ideen gehen aus, es reagiert eh niemand. Immer zwei Punkte zusammen einblenden.", 4,
       lambda k: eyebrow("Ehrlich gesagt", CORAL) + h2(f"Viele sind auf LinkedIn {c('frustriert.')}", 84)
       + nummern(frust, 2 * (k - 1), CORAL))

stufen("Lohnt sich Content?", "M", "Die Frage, die sich gerade viele stellen: Kann ich mit LinkedIn und Content überhaupt noch Kunden gewinnen? Kurze Pause. Dann klar: Ja.", 2,
       lambda k: eyebrow("Die Frage, die sich gerade viele stellen")
       + h2(f"Kann ich mit LinkedIn und Content {c('überhaupt noch Kunden gewinnen?')}", 86, 30)
       + f'<div style="{unsichtbar(k >= 2)}">' + h2(m("Ja."), 200, 50) + "</div>", STIL_MITTE)

werkzeuge = [("Feder und Kohle", "Vor Hunderten von Jahren."), ("Kugelschreiber", "Schneller, sauberer."),
             ("Schreibmaschine", "Vor 50 Jahren konnte das kaum jemand."), ("Computer", "Heute schreibt jeder so."),
             ("KI", "Das nächste Werkzeug, mit dem geschrieben wird.")]
# Fotos über Higgsfield erzeugt (29.11.), je Werkzeug eins
WERKZEUG_FOTO = ["werkzeug-feder.jpg", "werkzeug-kugelschreiber.jpg", "werkzeug-schreibmaschine.jpg", "werkzeug-computer.jpg", "werkzeug-ki.jpg"]


def mit_foto(j, titel):
    return (f'<img src="{bild(BILDER / WERKZEUG_FOTO[j], 360)}" alt="" '
            'style="display:block;width:100%;height:170px;object-fit:cover;border-radius:14px;margin-bottom:16px">' + titel)
stufen("Schreibwerkzeuge", "M", "KI nicht als große Revolution verkaufen, sondern als natürliche Fortsetzung des Schreibens. Füllfeder, Kugelschreiber, Schreibmaschine, Computer. Und jetzt KI. Die Story war auf der Füllfeder dieselbe wie auf der Schreibmaschine. Die erzählst du. Es ändert sich nur das Werkzeug.", 6,
       lambda k: eyebrow("Wie wir schreiben")
       + f'<div style="{unsichtbar(k >= 6)}">' + h2(f"Die Story bleibt {m('deine.')} Nur das Werkzeug ändert sich.", 76) + "</div>"
       # Fünf gleich breite Karten: min-width:0 und weniger Innenabstand, damit „Schreibmaschine“ hineinpasst
       + reihe(*[karte(mit_foto(j, t_), txt, "mint" if j == 4 else "neutral", f"0{j + 1}", sichtbar=k > j, size=32, text_size=24)
                 .replace("flex:1;", "flex:1;min-width:0;", 1).replace("padding:44px 38px", "padding:40px 26px", 1)
                 for j, (t_, txt) in enumerate(werkzeuge)], gap=20, top=44, hoehe=BOX_H), STIL_MITTE)


# Michael 02.12.: nach „Halbtagsjob“ der Rückgriff auf die Schreibwerkzeuge, Computer → KI
def werkzeug_gross(j, art, sichtbar):
    titel, txt = werkzeuge[j]
    rahmen = f"border:1.5px solid {MINT};box-shadow:0 0 80px -30px rgba(125,219,166,.6)" if art == "mint" else "border:1px solid #34322F"
    return (f'<div style="{"" if sichtbar else "visibility:hidden;"}flex:1;min-width:0;background:#131312;{rahmen};border-radius:26px;padding:26px;'
            f'display:flex;flex-direction:column;gap:18px"><img src="{bild(BILDER / WERKZEUG_FOTO[j], 900)}" alt="" '
            f'style="display:block;width:100%;flex:1;min-height:0;object-fit:cover;border-radius:16px">'
            f'<div style="font-size:48px;font-weight:700;color:{MINT if art == "mint" else "#F2EFE9"}">{titel}</div>'
            f'<div style="font-size:28px;color:#B4AFA6;margin-top:-8px">{txt}</div></div>')


stufen("Computer zu KI", "M", "Erinnerst du dich an die Schreibwerkzeuge? Feder, Kugelschreiber, Schreibmaschine, Computer. "
       "Da ist es doch klar, dass früher oder später alle auf KI wechseln werden.", 2,
       lambda k: eyebrow("Wie wir schreiben") + h2(f"Da ist es doch klar, dass früher oder später {m('alle auf KI wechseln werden.')}", 70)
       + f'<div style="margin-top:120px;display:flex;align-items:center;gap:40px;height:540px">'
       + werkzeug_gross(3, "neutral", True)
       + f'<div style="{unsichtbar(k >= 2)}font-size:110px;color:{MINT};flex:0 0 auto">→</div>'
       + werkzeug_gross(4, "mint", k >= 2) + "</div>")

stufen("Von Hand schneller", "M", "Beim Computer gab es immer den Einwand: Wozu? Ich schreibe von Hand viel schneller, viel besser. Viele machen ihren Kalender heute noch auf Papier statt in Outlook. Am Anfang war der Computer für dich auch neu. Heute gehst du selbstverständlich damit um. Genauso wird es mit KI.", 2,
       lambda k: zitat(f"„Ich schreibe von Hand {c('viel schneller.')}“ <span style=\"{unsichtbar(k >= 2)}\">Heute schreibst du {m('selbstverständlich am Computer.')}</span>", 88), STIL_MITTE)

stufen("Du bist hier", "M", "Gratulieren. Du bist heute hier, du scheinst es zu checken. Die Chance ist da, und du hast sie erkannt. Danach direkt die Umfrage.", 2,
       lambda k: eyebrow("Und du?") + h2(f"Du bist heute hier. {m('Glückwunsch.')}", 110, 30)
       + f'<div style="{unsichtbar(k >= 2)}">' + sub("Das heißt: Du hast die Chance schon erkannt.", 46, 40) + "</div>", STIL_MITTE)

stufen("Umfrage · Was hält dich ab", "M", "Umfrage im Chat. Antworten vorlesen. Wahrscheinlich ist die häufigste Antwort: Ich weiß nicht, wo ich anfangen soll. Damit ist Teil 1 geschafft: LinkedIn und KI sind eine Chance.", 2,
       lambda k: eyebrow("Umfrage im Chat")
       + h2(f"Was hält dich bei LinkedIn und KI {c('aktuell am meisten zurück?')}", 80, 30)
       + antworten(["Zeit", "Klingt nach KI", "Technik", "Keine Ideen", "Ich weiß nicht, wo ich anfangen soll"], CORAL, k >= 2), STIL_MITTE)

# ---- Teil 2 · Klingt das nach mir? --------------------------------------------------------------------------
stufen("KI klingt nach KI", "A", "Der größte Einwand: Ich habe es mit KI probiert, das ist nur generisch. Das erkennt doch jeder gleich. Das stimmt. Solange du der KI nur einen Prompt gibst. So einfach dürfen wir es nicht darstellen.", 2,
       lambda k: zitat(f"„Das klingt doch alles {c('nach KI.')}“ <span style=\"{unsichtbar(k >= 2)}\">Stimmt. Solange du der KI {m('nur einen Prompt')} gibst.</span>", 88), STIL_MITTE)

stufen("KI-Posts · Das meinen wir nicht", "A", "Negativbeispiele zeigen, so wie bei den Outreach-Nachrichten: zwei, drei typische KI-Beiträge. Das will niemand lesen. Das meinen wir nicht.", 2,
       lambda k: eyebrow("Wenn wir von KI-Content sprechen …", CORAL) + h2(f"{hell('Solche Beiträge')} {c('meinen wir nicht.')}", 84)
       + f'<div style="{unsichtbar(k >= 2)}flex:0 0 auto;display:flex;gap:28px;margin-top:50px;height:392px">'
       + "".join(offen(f"Screenshot {i}: typischer KI-Beitrag, Absender unkenntlich", "1", 22) for i in (1, 2, 3)) + "</div>", STIL_MITTE)

stufen("Mehr als ein Prompt", "A", "Damit daraus richtig guter Content wird, ist einiges notwendig. Zum Beispiel eine Stimme, die nach dir klingt. Bewusst nicht alles aufzählen: Sonst denken die einen, das habe ich alles nicht, und die anderen, das baue ich mir selbst. Stattdessen: Wir haben ein System gebaut, das genau das sicherstellt.", 3,
       lambda k: eyebrow("Damit richtig guter Content entsteht") + h2(f"Dafür braucht es {m('mehr als einen Prompt.')}", 84)
       + reihe(karte("Deine Stimme", "Eine Brand Voice, die nach dir klingt. Nicht nach KI.", "mint", "Zum Beispiel", sichtbar=k >= 2),
               f'<div style="flex:1;display:flex;{unsichtbar(k >= 2)}">'
               + offen("Welche weiteren Bausteine zeigen wir? Bewusst nicht alles nennen.", "1", 24) + "</div>", hoehe=360)
       + f'<div style="margin-top:40px;{unsichtbar(k >= 3)}">' + pille(f"Wir haben ein System gebaut, {w('das genau das sicherstellt.')}") + "</div>")

stufen("So klingt es mit System", "A", "Keine Live-Demo. Nur fertige Beispiele zeigen. Erst der generische Beitrag, dann derselbe Gedanke mit dem System, in deiner Stimme.", 2,
       lambda k: eyebrow("Vorher und nachher") + h2(f"So klingt es, wenn das System {m('dich kennt.')}", 84)
       + reihe(offen("Vorher: generischer KI-Beitrag (fertiger Screenshot)", "1", 24),
               f'<div style="flex:1;display:flex;{unsichtbar(k >= 2)}">'
               + offen("Nachher: derselbe Gedanke mit dem System, in deiner Stimme (fertiger Screenshot)", "1", 24) + "</div>", hoehe=BOX_H))

# ---- Teil 3 · Einfach und spart Zeit ------------------------------------------------------------------------
system_einwaende = ["„Das ist wieder ein System, das ich pflegen muss.“", "„Der Aufbau kostet mehr Zeit, als er mir spart.“",
                    "„Für so ein System bin ich technisch nicht fit genug.“"]
stufen("Einwände · System", "M", "Jetzt glaubst du an die Chance, und du weißt, dass KI nach dir klingen kann. Vielleicht denkst du trotzdem gerade eines davon. Jeden Punkt einzeln. Dann: Schauen wir uns alle drei an.", 5,
       lambda k: eyebrow("Vielleicht denkst du gerade", CORAL) + h2(f"Klingt gut. {c('Aber …')}", 84)
       + reihe(*[karte(e, "", "coral", sichtbar=k > j + 1, size=40) for j, e in enumerate(system_einwaende)], hoehe=400)
       + f'<div style="margin-top:40px;{unsichtbar(k >= 5)}">' + pille("Schauen wir uns alle drei an.") + "</div>")

stufen("Zeit · Vorher nachher", "M", "Du musst nicht mehr stundenlang an einem Post sitzen, der dann nicht funktioniert. Für 50 Impressions lohnen sich keine zwei Stunden. Mit dem System: so und so viele Minuten rein, so und so viele Beiträge raus. Echte Zahlen aus dem Alltag.", 2,
       lambda k: eyebrow("Was das im Alltag heißt") + h2(f"Weniger Zeit rein. {m('Mehr Beiträge raus.')}", 84)
       + reihe(karte("Ohne System", "Ein bis zwei Stunden an einem Beitrag. Und am Ende 50 Impressions.", "coral", "Vorher"),
               f'<div style="flex:1;display:flex;{unsichtbar(k >= 2)}">'
               + karte("Mit dem System", "", "mint", "Nachher", fuss=offen("Echte Zahlen: x Minuten pro Woche rein, y Beiträge raus", "1", 22)) + "</div>",
               hoehe=BOX_H))

stufen("Zoom kannst du", "A", "Die Technik: Wenn du heute in Zoom reingefunden hast, bringst du schon mehr mit als nötig. Zoom installieren, updaten, anmelden ist aufwendiger, als mit einer KI zu sprechen. Mit einer KI arbeiten heißt: chatten. Das machst du jeden Tag.", 3,
       lambda k: eyebrow("Und die Technik?")
       + h2(f"Du hast heute in Zoom reingefunden? {m('Dann kannst du mehr als nötig.')}", 76)
       + reihe(karte("Zoom", "Installieren, updaten, anmelden, Kamera und Ton einstellen.", "neutral", "Hast du heute geschafft"),
               karte("KI", "Schreiben, wie du chattest. So wie jeden Tag.", "mint", "Mehr braucht es nicht", sichtbar=k >= 2), hoehe=360)
       + f'<div style="margin-top:40px;{unsichtbar(k >= 3)}">' + pille(f"Mit einer KI arbeiten heißt: {w('chatten.')} Das kannst du längst.") + "</div>")

stufen("Riesenvorteil", "M", "Den Loop vom Anfang schließen. Du hast noch nie mit KI gearbeitet? Das ist ein Riesenvorteil. Fast niemand kennt sich wirklich aus. Du bist ganz am Anfang. Und KI ist so einfach wie chatten.", 2,
       lambda k: eyebrow("Versprochen ist versprochen")
       + h2(f"Du hast noch nie mit KI gearbeitet? {m('Das ist ein Riesenvorteil.')}", 86, 30)
       + f'<div style="{unsichtbar(k >= 2)}">' + sub(f"Fast niemand kennt sich wirklich aus. Du bist ganz am Anfang. {w('Und KI ist so einfach wie chatten.')}", 42, 40) + "</div>"
       + f'<div style="margin-top:40px;display:flex">{offen("Begründung wie bei Tim ergänzen: warum der Neustart ein Vorteil ist", "0 0 auto", 20)}</div>', STIL_MITTE)

kette = [("Beitrag", "Baut Vertrauen auf."), ("Gespräch", "Jemand meldet sich."), ("Termin", "Ihr sprecht wirklich."), ("Kunde", "Aus Vertrauen wird Auftrag.")]
stufen("Content bringt Kunden", "A", "Wichtig für unseren Titel, wir haben damit über eine Million verdient. Viele hatten schon Reichweite und trotzdem keine Anfragen. Die Kette existiert: Beitrag, Gespräch, Termin, Kunde. Zum Schluss der Beweis: bei über 250 Coaches, Beratern und B2B-Dienstleistern täglich im Einsatz.", 6,
       lambda k: eyebrow("Unser Weg") + h2(f"So sieht unser Weg aus, mit dem wir auf LinkedIn {m('1 Mio+ rein organisch')} verdient haben.", 72)
       + reihe(*sum([[karte(t_, txt, "mint" if j == 3 else "neutral", f"0{j + 1}", sichtbar=k > j + 1, size=44, text_size=27)]
                     + ([rechenzeichen("→", k > j + 2)] if j < 3 else []) for j, (t_, txt) in enumerate(kette)], []), gap=20, hoehe=400)
       + f'<div style="margin-top:40px;display:flex;align-items:center;gap:26px;{unsichtbar(k >= 6)}">{kunden_bild(90)}'
       + f'<span style="font-size:32px;line-height:1.35;color:#B4AFA6">Bei über {w("250 Coaches, Beratern und B2B-Dienstleistern")}<br>täglich im Einsatz.</span></div>')


mitnehmen = ["Warum KI auf LinkedIn gerade alles auf null setzt.", "Wie KI nach dir klingt.",
             "Warum du dich nicht mit Technik herumschlagen musst, egal, wo du gerade stehst."]  # Michael 02.12.
stufen("Was du heute mitnimmst", "M", "Was du heute mitnimmst. Erstens: Warum KI auf LinkedIn gerade alles auf null setzt. Zweitens: Wie KI nach dir klingt. Drittens: Warum du dich nicht mit Technik herumschlagen musst, egal, wo du gerade stehst. Damit holen wir Technik-Einwände früh ab. Jeden Punkt einzeln einblenden.", 4,
       lambda k: eyebrow("Bevor wir starten") + h2(f"Was du heute {m('mitnimmst.')}", 84)
       + reihe(*[karte(tt, "", "mint", lab, sichtbar=k > j + 1, size=44)
                 for j, (lab, tt) in enumerate(zip(["Erstens", "Zweitens", "Drittens"], mitnehmen))], hoehe=BOX_H))

# ---- Teil 1 · So wirkt Content (Vorlage Michael 22.11.2026) ------------------------------------------------
# Aufgabe: Content hat das Potenzial, Kunden zu bringen, wenn ich weiß, wie.
stufen("Likes, keine Kunden", "M", "Mein Content bringt Likes, aber keine Kunden. Meistens tun alle deine Beiträge dasselbe.", 2,
       lambda k: zitat(f"„Mein Content bringt Likes, aber {c('keine Kunden.')}“", 88)
       + f'<div style="{unsichtbar(k >= 2)}">'
       + sub(f"Meistens {w('tun alle deine Beiträge dasselbe.')}", 42, 50) + "</div>", STIL_MITTE)

aufgaben = [("Reichweite", "Menschen, die dich noch nicht kennen, werden auf dich aufmerksam."),
            ("Vertrauen", "Menschen, die dich kennen, trauen dir die Lösung zu."),
            ("Anfragen", "Menschen, die dir vertrauen, melden sich.")]
def trichter(k, vertrauen_rot=False):
    """Drei Aufgaben als Trichter: oben breit (Reichweite), unten schmal (Anfragen). Jede Ebene ein Trapez.
    vertrauen_rot: die mittlere Ebene (Vertrauen) in Terracotta, wenn das Problem genannt wird (Michael 01.12.)."""
    ebenen = ""
    stellen = ["Top of Funnel", "Middle of Funnel", "Bottom of Funnel"]
    for j, (t_, txt) in enumerate(aufgaben):
        oben, unten = 84 - j * 19, 65 - j * 19          # Breite oben/unten in % der vollen Trichterbreite
        rand = (oben - unten) / 2 / oben * 100           # Einzug unten in % der Ebenenbreite
        rot = vertrauen_rot and j == 1
        rgb, schrift = ("232,145,122", CORAL) if rot else ("125,219,166", MINT)
        ebenen += (f'<div style="{unsichtbar(k > j + 1)}width:{oben}%;height:170px;margin:0 auto;'
                   f'clip-path:polygon(0 0,100% 0,{100 - rand:.2f}% 100%,{rand:.2f}% 100%);'
                   f'background:linear-gradient(180deg,rgba({rgb},{.16 + j * .12:.2f}),rgba({rgb},{.08 + j * .12:.2f}));'
                   f'display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:6px">'
                   f'<div style="{MONO}font-size:16px;letter-spacing:.14em;color:{schrift};text-transform:uppercase">Aufgabe {j + 1} · {stellen[j]}</div>'
                   f'<div style="font-size:48px;font-weight:700;line-height:1.1">{t_}</div>'
                   f'<div style="font-size:24px;line-height:1.3;color:#B4AFA6;max-width:{560 - j * 60}px">{txt}</div></div>')
    return f'<div style="margin-top:36px;align-self:stretch;width:100%;display:flex;flex-direction:column;gap:12px">{ebenen}</div>'


stufen("Drei Aufgaben", "M", "Content hat drei Aufgaben. Aufgabe 1: Reichweite. Menschen, die dich noch nicht kennen, werden auf dich aufmerksam. Aufgabe 2: Vertrauen. Menschen, die dich kennen, trauen dir die Lösung zu. Aufgabe 3: Anfragen. Menschen, die dir vertrauen, melden sich. Oben im Trichter Reichweite, unten Anfragen. Die meisten posten nur Content für Vertrauen. Deshalb bleibt es bei ein paar Likes. Selten Kommentare. Und wenig Reichweite.", 5,
       lambda k: eyebrow("So funktioniert Content auf LinkedIn") + h2(f"Content hat {m('drei Aufgaben.')}", 84)
       + trichter(k, vertrauen_rot=k >= 5)
       + f'<div style="margin-top:40px;{unsichtbar(k >= 5)}">'
       + pille(f"Die meisten posten nur Content für Vertrauen.<br>{w('Deshalb bleibt es bei ein paar Likes. Selten Kommentare. Und wenig Reichweite.')}", CORAL) + "</div>")

stufen("Kette · 1 Million", "M", "So ist bei uns aus diesem Zusammenspiel eine Million Umsatz geworden. Die Kette in einem Bild.", 2,
       lambda k: eyebrow("Das Zusammenspiel") + h2(f"So ist bei uns daraus {m('eine Million Umsatz')} geworden.", 84)
       + f'<div style="{unsichtbar(k >= 2)}flex:0 0 auto;display:flex;margin-top:50px;height:560px">'
       + offen("Bild: unsere Kette von Reichweite über Vertrauen und Anfragen bis zur Million, in einem Bild", "1", 24) + "</div>")

stufen("Halbtagsjob", "M", "So viele Aufgaben, jede Woche. Von Hand ist das ein Halbtagsjob.", 2,
       lambda k: eyebrow("Und jetzt ehrlich", CORAL) + h2(f"So viele Aufgaben. {hell('Jede Woche.')}", 110, 30)
       + f'<div style="{unsichtbar(k >= 2)}">' + h2(f"Von Hand ist das {c('ein Halbtagsjob.')}", 84, 40) + "</div>", STIL_MITTE)

# ---- Überleitung zu Teil 2 --------------------------------------------------------------------------------
stufen("Wer schreibt das?", "M", "Überleitung. Du weißt jetzt, was dein Content leisten muss. Bleibt die Frage: Wer schreibt das alles?", 2,
       lambda k: eyebrow("Zwischenstand") + h2(f"Du weißt jetzt, was dein Content {m('leisten muss.')}", 96, 30)
       + f'<div style="{unsichtbar(k >= 2)}">' + h2(f"Bleibt die Frage: {c('Wer schreibt das alles?')}", 84, 40) + "</div>", STIL_MITTE)

neu("Nie LinkedIn", "M", "Das Problem war nie LinkedIn. Es war der Aufwand. Und genau da hilft KI: Wie schreibst du das jetzt mit KI? Weiter mit Teil 2.",
    zitat(f"Das Problem war nie LinkedIn. Es war {c('der Aufwand.')}", 96), STIL_MITTE)

# ---- Einleitung · Platzhalter statt Hook (Michael 22.11.) ----------------------------------------------------
# Alex 02.12.: Big-Domino-Satz statt Platzhalter
neu("Platzhalter Einstieg", "A", "2027 bringt nur noch jener Content Kunden, der nach dir klingt. Und genau den kann KI jetzt für dich schreiben.",
    zitat(f"2027 bringt nur noch jener Content Kunden, der {w('nach dir klingt.')}<br>{m('Und genau den kann KI jetzt für dich schreiben.')}", 84), STIL_MITTE)

# ---- Teil 2 · Klingt das nach mir? (Liste Michael 22.11.) -----------------------------------------------------
neu("Klingt nach KI", "A", "Der größte Einwand: Das klingt doch alles nach KI.",
    zitat(f"„Das klingt doch alles {c('nach KI.')}“", 110), STIL_MITTE)

# ---- Beitrags-Mockups (Texte Alex 30.11.: echte Beiträge aus dem Signature Content System, KI-Beispiele nachgestellt) ----
import html as _html
ALEX_FOTO = WURZEL / "assets" / "hosts" / "alex.png"


def beitrag(text, autor=True, size=20):
    """LinkedIn-Beitrag als Mockup: heller Kasten wie ein Screenshot, Text oben, unten abgeschnitten mit „… mehr“.
    autor=True zeigt Alex, autor=False einen unkenntlichen Absender."""
    if autor:
        avatar = (f'<img src="{bild(ALEX_FOTO, 160)}" alt="" style="width:58px;height:58px;border-radius:50%;object-fit:cover;'
                  f'object-position:top;background:#DCE6E4;flex:0 0 auto">')
        name = ('<div style="flex:1;min-width:0"><div style="font-size:21px;font-weight:600;color:#1D1D1B">Alex Osterried <span style="font-weight:400;color:#666666">• 1.</span></div>'
                '<div style="font-size:16px;color:#666666;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">Founder Unternehmensathleten® | Unternehmertum ist Leistungssport</div>'
                '<div style="font-size:15px;color:#666666">1 Wo. • 🌐</div></div>')
    else:
        avatar = '<div style="width:58px;height:58px;border-radius:50%;background:#C9C9C9;flex:0 0 auto"></div>'
        name = ('<div style="flex:1;display:flex;flex-direction:column;gap:7px"><div style="width:170px;height:16px;border-radius:8px;background:#C9C9C9"></div>'
                '<div style="width:230px;height:12px;border-radius:6px;background:#DDDDDD"></div><div style="font-size:15px;color:#666666">2 Tg. • 🌐</div></div>')
    absaetze = "".join(f'<p style="margin:0 0 {round(size * .55)}px">{_html.escape(z) or "&nbsp;"}</p>' for z in text.strip().split("\n"))
    return (f'<div style="flex:1;min-height:0;background:#FFFFFF;border-radius:18px;padding:24px 26px 18px;display:flex;flex-direction:column;'
            f'gap:16px;box-shadow:0 20px 60px -30px rgba(0,0,0,.8);font-family:-apple-system,BlinkMacSystemFont,\'Segoe UI\',Roboto,sans-serif">'
            f'<div style="display:flex;align-items:flex-start;gap:12px">{avatar}{name}'
            f'<div style="display:flex;align-items:center;gap:14px;flex:0 0 auto"><span style="font-size:19px;font-weight:600;color:#0A66C2">+ Folgen</span>'
            f'<span style="font-size:24px;color:#666666;letter-spacing:1px">···</span></div></div>'
            f'<div style="position:relative;flex:1;min-height:0;overflow:hidden;font-size:{size}px;line-height:1.38;color:#1D1D1B">{absaetze}'
            f'<div style="position:absolute;left:0;right:0;bottom:0;height:70px;background:linear-gradient(rgba(255,255,255,0),#FFFFFF)"></div></div>'
            f'<div style="font-size:17px;color:#666666;text-align:right;margin-top:-8px">… mehr</div>'
            f'<div style="display:flex;align-items:center;gap:2px;font-size:17px;color:#666666">{REAKTIONEN}</div>'
            f'<div style="border-top:1px solid #E0E0E0;padding-top:12px;display:flex;justify-content:space-between;font-size:17px;font-weight:600;color:#666666">'
            + "".join(f'<span style="display:flex;align-items:center;gap:7px">{ico}{t}</span>' for ico, t in LI_AKTIONEN) + '</div></div>')


def _kreis(farbe, zeichen):
    return (f'<span style="width:22px;height:22px;border-radius:50%;background:{farbe};border:2px solid #FFFFFF;margin-left:-5px;display:inline-flex;'
            f'align-items:center;justify-content:center;font-size:12px;line-height:1">{zeichen}</span>')


# Reaktionen ohne Zahlen (nichts erfinden), Aktionsleiste wie im LinkedIn-Feed
REAKTIONEN = '<span style="margin-left:5px;display:inline-flex">' + _kreis("#378FE9", "👍") + _kreis("#DF704D", "❤️") + _kreis("#6DAE4F", "👏") + "</span>"
_SVG = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#666666" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{}</svg>'
LI_AKTIONEN = [(_SVG.format('<path d="M7 11v9H4v-9h3zm0 0l4-8c1.5 0 2.5 1 2.5 2.5V9h5a2 2 0 0 1 2 2.3l-1.2 7A2 2 0 0 1 17.3 20H7"/>'), "Gefällt mir"),
               (_SVG.format('<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/>'), "Kommentieren"),
               (_SVG.format('<path d="M17 2l4 4-4 4"/><path d="M3 11V9a3 3 0 0 1 3-3h15"/><path d="M7 22l-4-4 4-4"/><path d="M21 13v2a3 3 0 0 1-3 3H3"/>'), "Reposten"),
               (_SVG.format('<path d="M22 2L11 13"/><path d="M22 2l-7 20-4-9-9-4 20-7z"/>'), "Senden")]


KI_BEISPIELE = ["""Erfolg ist kein Zufall. 💪
Er ist das Ergebnis täglicher Gewohnheiten.
Die erfolgreichsten Unternehmer haben eines gemeinsam: Sie investieren in sich selbst.
Hier sind 5 Gewohnheiten, die mein Leben verändert haben:
1️⃣ Früh aufstehen 🌅
2️⃣ Täglich lesen 📚
3️⃣ Sport treiben 🏃
4️⃣ Dankbarkeit praktizieren 🙏
5️⃣ Klare Ziele setzen 🎯
Welche Gewohnheit würdest du ergänzen? 👇
#Mindset #Erfolg #Leadership #Motivation""",
"""Ich habe 10 Jahre gebraucht, um das zu verstehen.
Kunden kaufen keine Produkte. Sie kaufen Vertrauen. 🤝
Und Vertrauen entsteht nicht über Nacht.
Es entsteht durch:
➡️ Konsistenz
➡️ Ehrlichkeit
➡️ Echten Mehrwert
Die Wahrheit ist: Wer heute nicht in Beziehungen investiert, hat morgen keine Kunden.
Stimmst du zu?
♻️ Teile diesen Beitrag, wenn er dir geholfen hat.""",
"""Die Zukunft ist jetzt. 🤖
KI wird deinen Job nicht ersetzen. Aber jemand, der KI nutzt, wird es.
In einer sich ständig wandelnden Welt ist Anpassungsfähigkeit die wichtigste Fähigkeit überhaupt.
Die Frage ist nicht OB, sondern WIE du KI einsetzt.
Bist du bereit für den Wandel? 🚀
#KI #Zukunft #Innovation #Transformation #Leadership"""]

KI_OHNE_KONTEXT = """🚀 KI im Outreach: Fluch oder Segen?
In der heutigen digitalen Welt verändert Künstliche Intelligenz die Art und Weise, wie wir Kunden gewinnen, grundlegend.
Doch viele schöpfen ihr Potenzial noch nicht aus. 🤔
Hier sind 3 Tipps für erfolgreichen Outreach mit KI:
✅ Personalisierung ist der Schlüssel
✅ Authentizität bewahren
✅ Den Mehrwert in den Fokus stellen
Am Ende gilt: KI ist ein Werkzeug, aber der Mensch macht den Unterschied. 💡
#KI #Outreach #Vertrieb #LinkedIn"""

# Alex, veröffentlicht 17.06.2026, mit dem System erstellt
ALEX_OUTREACH = """Du nutzt KI für deinen Outreach.
Das ist genau dein Problem.
Ich sehe es täglich.
Coaches, die ChatGPT ihre DMs schreiben lassen.
Berater, die KI-Tools für "personalisierte" Kaltakquise einsetzen.
Dienstleister, die sich fragen, warum niemand antwortet.
(Und ich hoffe jedes Mal, dass es ein Witz ist.)
KI macht schlechten Outreach nicht besser.
KI macht schlechten Outreach nur schneller schlecht."""

# Alex, veröffentlicht 11.09.2026, mit dem System erstellt
ALEX_SELBSTBILD = """Ich habe an Funnels geschraubt.
An meiner Positionierung gefeilt.
Preise verändert.
Mehr Content produziert.
Und noch eine Strategie getestet.
Und ja, es lief. Irgendwie.
Aber es war zäh. Anstrengend.
Heute weiß ich: Ich habe am falschen Engpass optimiert."""

# Alex, veröffentlicht 08.10.2026, von Hand geschrieben (Auflösung im Quiz)
ALEX_MEDITATION = """Diese Woche habe ich versucht jeden Morgen zu meditieren.
Bis jetzt habe ich kein einziges Mal meditiert.
Und genau das beschreibt meinen aktuellen Zustand wahrscheinlich besser als jeder durchdachte LinkedIn-Post.
Ich will gerade wieder schreiben.
Ich will wieder sichtbar werden.
Ich will wieder reinfinden."""


def mit_label(text_label, farbe, inhalt, sichtbar=True):
    return (f'<div style="{"" if sichtbar else "visibility:hidden;"}flex:1;min-width:0;display:flex;flex-direction:column;gap:14px">'
            f'<div style="{MONO}font-size:20px;letter-spacing:.14em;text-transform:uppercase;color:{farbe}">{text_label}</div>{inhalt}</div>')


stufen("Bei diesen schon", "A", "Stimmt. Bei diesen Beiträgen schon. Drei typische KI-Beiträge, nachgestellt, kein echter Absender. Emojis, Listen, Floskeln, Frage am Ende. Austauschbar.", 2,
       lambda k: eyebrow("Ehrlich gesagt", CORAL) + h2(f"Stimmt. {c('Bei diesen Beiträgen schon.')}", 84)
       + f'<div style="{unsichtbar(k >= 2)}flex:0 0 auto;display:flex;gap:28px;margin-top:50px;height:560px">'
       + "".join(beitrag(t, autor=False) for t in KI_BEISPIELE) + "</div>")

neu("Kennt dich nicht", "A", "Die KI kann schreiben. Sie kennt dich nur noch nicht.",
    zitat(f"Die KI kann schreiben. {m('Sie kennt dich nur noch nicht.')}", 96), STIL_MITTE)


# ---- Deine Stimme (aus dem Akquise-Copilot, Kapitel Brand Voice, für Content umgebaut, Alex 30.11.) ----------
STIMM_REGLER = [("Sachlich", "Locker", 74), ("Lang", "Kurz und knackig", 84), ("Distanziert", "Nahbar", 80), ("Floskeln", "Klartext", 90)]


# Michael 01.12.: Auf der ersten Stufe schieben sich die Regler langsam hin und her, bleiben auf unterschiedlicher
# Höhe stehen und justieren nach, in Dauerschleife. Ab der nächsten Stufe (und im PDF) stehen sie still auf ihrem Wert.
REGLER_WEGE = [[74, 22, 22, 88, 88, 55, 55, 81, 81, 68, 68, 74],
               [84, 96, 96, 30, 30, 62, 62, 45, 45, 90, 90, 84],
               [80, 35, 35, 52, 52, 93, 93, 70, 70, 86, 86, 80],
               [90, 60, 60, 18, 18, 76, 76, 97, 97, 83, 83, 90]]
REGLER_DAUER = [13, 15, 14, 16]


def regler_css():
    teile = []
    for j, weg in enumerate(REGLER_WEGE):
        schritte = len(weg) - 1
        breite = "".join(f"{i * 100 / schritte:.1f}%{{width:{v}%}}" for i, v in enumerate(weg))
        links = "".join(f"{i * 100 / schritte:.1f}%{{left:{v}%}}" for i, v in enumerate(weg))
        teile.append(f"@keyframes reglerBreite{j}{{{breite}}}@keyframes reglerKnopf{j}{{{links}}}")
    return "<style>" + "".join(teile) + "</style>"


def regler(links, rechts, wert, nr=None):
    """nr gesetzt = Regler bewegt sich als Dauerschleife (startet beim Einblenden der Folie neu)."""
    bewegung = (lambda art: f"animation:regler{art}{nr} {REGLER_DAUER[nr]}s ease-in-out infinite;") if nr is not None else (lambda art: "")
    return (f'<div><div style="display:flex;justify-content:space-between;{MONO}font-size:20px;letter-spacing:.08em;text-transform:uppercase;color:#8C8780">'
            f'<span>{links}</span><span style="color:{MINT}">{rechts}</span></div>'
            f'<div style="height:10px;background:#2A2926;border-radius:5px;margin-top:14px;position:relative">'
            f'<div style="position:absolute;left:0;top:0;height:10px;width:{wert}%;border-radius:5px;background:linear-gradient(90deg,#2E5A45,{MINT});{bewegung("Breite")}"></div>'
            f'<div style="position:absolute;left:{wert}%;top:50%;transform:translate(-50%,-50%);width:24px;height:24px;border-radius:50%;background:{MINT};box-shadow:0 0 14px rgba(125,219,166,.8);{bewegung("Knopf")}"></div></div></div>')


def stimme_profil(bewegt=False):
    quellen = "".join(f'<span style="border:1px solid #34322F;border-radius:999px;padding:8px 18px;font-size:22px;color:#B4AFA6">{q}</span>'
                      for q in ("Beiträge", "Sprachnachrichten", "E-Mails", "Angebote"))
    return (f'<div class="karte karte-mint" style="flex:1.05;background:linear-gradient(160deg,#10241A,#152C20);border:1.5px solid {MINT};border-radius:26px;padding:40px 44px;display:flex;flex-direction:column;gap:30px">'
            f'<div><div style="font-size:40px;font-weight:700">Dein Stimm-Profil</div><div style="{MONO}font-size:20px;color:{MINT};margin-top:6px">gelernt aus deinen Texten</div></div>'
            + (regler_css() if bewegt else "")
            + "".join(regler(*x, nr=j if bewegt else None) for j, x in enumerate(STIMM_REGLER))
            + f'<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:auto">{quellen}</div></div>')


def satz_karte(label, text, art, sichtbar):
    farbe = MINT if art == "mint" else CORAL
    rahmen = (f"background:linear-gradient(160deg,#10241A,#152C20);border:1.5px solid {MINT}" if art == "mint"
              else f"background:linear-gradient(160deg,#241512,#2B1915);border:1.5px solid {CORAL}")
    return (f'<div class="karte karte-{art}" style="{unsichtbar(sichtbar)}flex:1;{rahmen};border-radius:26px;padding:34px 38px;display:flex;flex-direction:column;gap:16px">'
            f'<div style="{MONO}font-size:20px;letter-spacing:.14em;text-transform:uppercase;color:{farbe}">{label}</div>'
            f'<div style="font-size:34px;line-height:1.4;font-weight:500">{text}</div></div>')


stufen("Deine Stimme", "A", "Darum geht es in diesem Kapitel: Deine KI schreibt in deiner Stimme. Dafür lernt sie aus dem, was du schon geschrieben und gesagt hast. Beiträge, Sprachnachrichten, E-Mails, Angebote. Daraus entsteht dein Stimm-Profil: locker oder sachlich, lang oder kurz, nahbar oder distanziert, Floskeln oder Klartext. Dann der Vergleich. Eine KI ohne Profil schreibt den Einheitsbrei. Mit deinem Profil klingt der erste Satz nach dir.", 3,
       lambda k: eyebrow("Meine Stimme") + h2(f"Deine KI schreibt in {m('deiner Stimme.')}", 84)
       + reihe(stimme_profil(bewegt=k == 1),
               '<div style="flex:1;display:flex;flex-direction:column;gap:28px">'
               + satz_karte("KI ohne Profil", "„In der heutigen schnelllebigen Welt ist Sichtbarkeit wichtiger denn je. 🚀“", "coral", k >= 2)
               + satz_karte("KI mit deinem Profil", "„Du nutzt KI für deinen Outreach. Das ist genau dein Problem.“", "mint", k >= 3) + "</div>",
               gap=40, top=44, hoehe=600))

stufen("Gleiche KI", "A", "Gleiche KI, gleiches Thema: zwei völlig verschiedene Beiträge. Links eine KI, die mich nicht kennt. Rechts mein Beitrag vom Juni, mit dem System geschrieben. Keine Live-Demo.", 2,
       lambda k: eyebrow("Gleiche KI, gleiches Thema") + h2(f"Zwei {m('völlig verschiedene')} Beiträge.", 84)
       + reihe(mit_label("Vorher · KI kennt dich nicht", CORAL, beitrag(KI_OHNE_KONTEXT, autor=False)),
               mit_label("Nachher · KI kennt dich", MINT, beitrag(ALEX_OUTREACH), sichtbar=k >= 2), hoehe=600, top=44))

neu("Quiz · Von Hand", "A", "Quiz im Chat: Welcher davon ist von Hand geschrieben? Antworten abwarten. Auflösung: Nur Beitrag 2 ist von Hand. 1 und 3 hat das System geschrieben, mit meiner Stimme. Genau darum geht es heute.",
    eyebrow("Frage in den Chat") + h2(f"Welcher davon ist {m('von Hand geschrieben?')}", 84)
    + reihe(*[mit_label(f"Beitrag {i}", MINT, beitrag(t, size=19)) for i, t in ((1, ALEX_SELBSTBILD), (2, ALEX_MEDITATION), (3, ALEX_OUTREACH))], hoehe=540, top=40)
    + f'<div style="margin-top:26px;font-size:32px;color:#B4AFA6">Tippe die Zahl {hell("1–3")} für deine Antwort in den Chat.</div>')

# Michael 02.12.: je Aufgabe ein Beispiel-Beitrag als LinkedIn-Screenshot, Absender unkenntlich, nur der Anfang (Hook) sichtbar.
# Nachgestellte Beispiele, keine echten Beiträge.
AUFGABEN_BEITRAEGE = [
    ("Reichweite", """Unpopuläre Meinung: Das kostenlose Erstgespräch ist der teuerste Fehler, den Coaches und Berater machen.
Wer seine Zeit verschenkt, zieht genau die Menschen an, die nichts bezahlen wollen.
Und dann wundern wir uns, warum der Kalender voll ist und das Konto leer.
Warum ich das so hart sage:"""),
    ("Vertrauen", """Die meisten Angebote scheitern nicht am Invest. Sie scheitern an einem unklaren Ergebnis.
Wenn dein Kunde nach dem Gespräch nicht in einem Satz sagen kann, was er am Ende hat, kauft er nicht.
So formulierst du dein Ergebnis in drei Schritten:
1. Wo steht dein Kunde heute?"""),
    ("Anfragen", """Ich habe die Vorlage aufgeschrieben, mit der wir jeden Beitrag bauen, der Anfragen bringt.
Kein Theorie-PDF. Genau die Struktur, die wir selbst jede Woche nutzen.
Kommentiere mit „VORLAGE“ und ich schicke sie dir per Nachricht.
Was drinsteht:"""),
]
stufen("Aufgaben als Beitrag", "M", "So sieht jede Aufgabe als Beitrag aus. Je ein nachgestelltes Beispiel, nur der Anfang ist zu sehen, denn es geht um den Hook. "
       "Reichweite: eine Meinung, bei der jeder mitreden will. Vertrauen: ein Experten-Beitrag mit klarem Nutzen. Anfragen: ein Leadmagnet, kommentiere mit VORLAGE.", 4,
       lambda k: eyebrow("Drei Aufgaben, drei Beiträge") + h2(f"So sieht jede Aufgabe {m('als Beitrag')} aus.", 84)
       + reihe(*[mit_label(f"Aufgabe {j + 1} · {t_}", MINT, beitrag(text, autor=False, size=27), sichtbar=k > j + 1)
                 for j, (t_, text) in enumerate(AUFGABEN_BEITRAEGE)], hoehe=640, top=40))

stufen("Nicht im Prompt", "A", "Was macht den Unterschied? Pause. Das, was die KI über dich weiß.", 2,
       lambda k: eyebrow("Der Unterschied") + h2(f"Was macht {c('den Unterschied?')}", 96, 30)
       + f'<div style="{unsichtbar(k >= 2)}">' + h2(f"Das, was die KI {m('über dich weiß.')}", 96, 40) + "</div>", STIL_MITTE)

neu("Wer gewinnt", "A", "Wenn alle KI nutzen, gewinnt der, dessen KI ihn am besten kennt.",
    zitat(f"Wenn alle KI nutzen, gewinnt der, {m('dessen KI ihn am besten kennt.')}", 92), STIL_MITTE)

def screen_oder_offen(name, text, hoehe=BOX_H):
    """Screenshot aus deck/referenzen/screens/ (nur privat), sonst ein Platzhalter."""
    datei = WURZEL / "deck" / "referenzen" / "screens" / f"{name}.png"
    if PRIVAT and datei.exists():
        return (f'<div style="flex:1;min-width:0;display:flex;align-items:center;justify-content:center"><img src="{bild(datei, hoehe * 2)}" alt="" '
                f'style="max-height:{hoehe}px;width:100%;height:auto;object-fit:contain;border-radius:22px;box-shadow:0 30px 60px -25px #000"></div>')
    return offen(text, "1", 24)


def beleg_bild(name, hoehe, text):
    """Kleiner Screenshot als Beleg (nur privat, aus deck/referenzen/screens/), sonst ein gestrichelter Platzhalter."""
    datei = WURZEL / "deck" / "referenzen" / "screens" / f"{name}.png"
    if PRIVAT and datei.exists():
        return (f'<img src="{bild(datei, hoehe * 2)}" alt="" style="height:{hoehe}px;width:auto;display:block;border-radius:20px;'
                f'box-shadow:0 30px 60px -25px #000">')
    return (f'<div style="height:{hoehe}px;width:{round(hoehe * 1.8)}px;border:3px dashed {GELB};border-radius:20px;display:flex;align-items:center;'
            f'justify-content:center;text-align:center;padding:10px;{MONO}font-size:18px;color:{GELB}">{text}</div>')


def kcp(key, feld, platzhalter):
    """Wie kc(), aber mit eigenem Platzhalter für den öffentlichen Bau."""
    return REF[key].get(f"kc_{feld}") or platzhalter


# Michael 02.12.: Rebecca aufgebaut wie Caro & Moritz (Foto, Kernaussage, Hebel, Belege darunter). Texte nur in der privaten Datei.
stufen("Kundenbeispiel · Reaktion", "A", f"Kundenbeispiel {r('rebecca', 'name')}: {kcp('rebecca', 'rolle', '[Rolle]')}. Zeit ist ihre knappste Ressource. "
       f"Sie hatte täglich nicht mehr als {kcp('rebecca', 'zeit', '[Zeit]')} für ihr Business. Der Hebel: {kcp('rebecca', 'hebel', '[Der Hebel]')} "
       "Darunter die Belege: ein LinkedIn-Beitrag mit über 110.000 Impressionen und zwei Reels mit 146.000 und 23.600 Aufrufen.", 2,
       lambda k: f'<div style="margin-top:30px;display:flex;align-items:center;gap:70px;flex:1">{ref_foto("rebecca", 340)}'
       f'<div style="flex:1">' + h2(f'<span style="white-space:nowrap">{r("rebecca", "name")}</span>', 64, 0)
       + f'<div style="margin-top:8px;font-size:28px;color:#8C8780">{kcp("rebecca", "rolle", "[Rolle]")}</div>'
       + f'<div style="margin-top:22px;font-size:120px;font-weight:700;color:{MINT};white-space:nowrap;line-height:1">{kcp("rebecca", "zeit", "[Zeit]")}</div>'
       f'<div style="margin-top:12px;font-size:30px;color:#B4AFA6">{kcp("rebecca", "zeit_text", "[pro Tag für ihr Business]")}</div>'
       + f'<div style="{unsichtbar(k >= 2)}margin-top:24px;padding-top:18px;border-top:1px solid #34322F"><div style="{MONO}font-size:16px;letter-spacing:.14em;color:{MINT}">DER HEBEL</div>'
         f'<div style="margin-top:8px;font-size:30px;color:#E4E0D8">{kcp("rebecca", "hebel", "[Der Hebel]")}</div></div>'
       + f'<div style="{unsichtbar(k >= 2)}margin-top:26px;display:flex;align-items:flex-end;gap:28px">'
       + beleg_bild("rebecca_linkedin_beitrag", 220, "SCREENSHOT LINKEDIN")
       + beleg_bild("rebecca_instagram_reels", 220, "SCREENSHOT INSTAGRAM") + "</div>"
       + "</div></div>")

# ---- Teil 3 · Ganz einfach (Liste Michael 22.11.) --------------------------------------------------------------
neu("Nur der richtige Prompt", "M", "Jetzt denkst du vielleicht: Dann brauche ich also nur den richtigen Prompt.",
    zitat(f"„Dann brauche ich also nur {c('den richtigen Prompt.')}“", 100), STIL_MITTE)

stufen("Freelancer oder Mitarbeiter", "M", "Ein Prompt ist ein Freelancer, den du jeden Morgen neu briefst. Ein System ist ein Mitarbeiter, der dich seit Jahren kennt.", 2,
       lambda k: eyebrow("Prompt oder System")
       + reihe(karte("Ein Prompt ist ein Freelancer, den du jeden Morgen neu briefst.", "", "coral", "Prompt", size=52),
               karte("Ein System ist ein Mitarbeiter, der dich seit Jahren kennt.", "", "mint", "System", sichtbar=k >= 2, size=52),
               gap=40, top=60, hoehe=BOX_H), STIL_MITTE)

neu("Technik und Pflege", "M", "Der nächste Einwand: Klingt nach Technik. Und nach noch einem Tool, das ich pflegen muss.",
    zitat(f"„Klingt nach Technik. Und nach {c('noch einem Tool, das ich pflegen muss.')}“", 92), STIL_MITTE)

stufen("Zoom gefunden", "A", "Du hast heute in dieses Zoom gefunden. Installieren, anmelden, Kamera, Ton. Das war der schwierigere Teil.", 2,
       lambda k: eyebrow("Und die Technik?") + h2("Du hast heute in dieses Zoom gefunden.", 96, 30)
       + f'<div style="{unsichtbar(k >= 2)}">' + h2(m("Das war der schwierigere Teil."), 84, 40) + "</div>", STIL_MITTE)

neu("Du chattest", "A", "Mit dem System arbeitest du so: Du chattest. So wie jeden Tag.",
    eyebrow("Mit dem System arbeitest du so") + h2(f"Du {m('chattest.')}", 200, 30), STIL_MITTE)

# Chat-Animation nach „Du chattest“ (Michael 01.12.): sieben Szenen, Bausteine in chat_demo.py
import chat_demo  # noqa: E402
for _label, _notiz, _inner in chat_demo.folien():
    neu(_label, "M", _notiz, _inner)

stufen("Anfänger im Vorteil", "M", "Den Loop vom Anfang schließen: Warum Anfänger im Vorteil sind. Nichts zu verlernen.", 2,
       lambda k: eyebrow("Versprochen ist versprochen") + h2("Warum Anfänger im Vorteil sind:", 96, 30)
       + f'<div style="{unsichtbar(k >= 2)}">' + h2(m("Nichts zu verlernen."), 120, 40) + "</div>", STIL_MITTE)

def kanal_logo(name):
    """Kanal-Symbol in Weiß, einheitlich als runde Plakette mit Namen (Michael 01.12.)."""
    zeichen = {
        "LinkedIn": '<rect x="3" y="3" width="18" height="18" rx="3.5" fill="#F4F2EC"/><path d="M7.2 10v7M7.2 7.2v.1M11 17v-7m0 3.2c0-1.8 1.2-3.2 2.8-3.2s2.6 1.2 2.6 3.2V17" stroke="#0D0D0D" stroke-width="2" stroke-linecap="round" fill="none"/>',
        "Instagram": '<rect x="3" y="3" width="18" height="18" rx="5.5" stroke="#F4F2EC" stroke-width="2" fill="none"/><circle cx="12" cy="12" r="4.2" stroke="#F4F2EC" stroke-width="2" fill="none"/><circle cx="17.3" cy="6.7" r="1.2" fill="#F4F2EC"/>',
        "Facebook": '<circle cx="12" cy="12" r="9.5" fill="#F4F2EC"/><path d="M13.3 21.4V14h2.4l.4-2.8h-2.8V9.6c0-.8.3-1.4 1.4-1.4h1.5V5.7c-.3 0-1.2-.1-2.2-.1-2.2 0-3.6 1.3-3.6 3.7v1.9H8v2.8h2.4v7.4" fill="#0D0D0D"/>',
        "Newsletter": '<rect x="2.5" y="5" width="19" height="14" rx="2.5" stroke="#F4F2EC" stroke-width="2" fill="none"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5" stroke="#F4F2EC" stroke-width="2" fill="none" stroke-linejoin="round"/>',
        "Podcast": '<rect x="8.5" y="2.5" width="7" height="12" rx="3.5" stroke="#F4F2EC" stroke-width="2" fill="none"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3.5M8.5 21.5h7" stroke="#F4F2EC" stroke-width="2" fill="none" stroke-linecap="round"/>',
        "Blog": '<path d="M6 2.5h8.5L19 7v14.5H6z" stroke="#F4F2EC" stroke-width="2" fill="none" stroke-linejoin="round"/><path d="M9 11h7M9 14.5h7M9 18h4.5" stroke="#F4F2EC" stroke-width="2" stroke-linecap="round"/>',
    }[name]
    return (f'<span style="display:inline-flex;align-items:center;gap:12px;padding:10px 20px 10px 14px;border-radius:999px;'
            f'background:rgba(125,219,166,.1);border:1px solid rgba(125,219,166,.35);font-size:24px;font-weight:500;color:#F4F2EC">'
            f'<svg width="34" height="34" viewBox="0 0 24 24">{zeichen}</svg>{name}</span>')


stufen("Die Rechnung", "M", "Die Rechnung. Vorher: ein bis zwei Stunden jeden Tag, 10 bis 14 Stunden jede Woche. Nachher: 60 Minuten rein, beliebig viele Beiträge raus. Den Rest erledigt das System. Für LinkedIn, Instagram, Facebook, deinen Newsletter, Podcast, Blog und mehr.", 4,
       lambda k: eyebrow("Die Rechnung") + h2(f"60 Minuten rein. {m('Beliebig viele Beiträge raus.')}", 72)
       + reihe(karte("1 bis 2 Stunden jeden Tag.", "10 bis 14 Stunden jede Woche.", "coral", "Vorher · ohne System", sichtbar=k >= 2, size=52, text_size=34),
               karte("Unter 1 Stunde Input.", "Den Rest erledigt das System.", "mint", "Nachher · mit dem System", sichtbar=k >= 3, size=52, text_size=34,
                     fuss=f'<div style="{unsichtbar(k >= 4)}display:flex;flex-wrap:wrap;gap:12px">'
                          + "".join(kanal_logo(n) for n in ("LinkedIn", "Instagram", "Facebook", "Newsletter", "Podcast", "Blog")) + "</div>"),
               hoehe=440))

# Michael 02.12.: Barbara aufgebaut wie Caro & Moritz bzw. Rebecca. Texte nur in der privaten Datei.
stufen("Kundenbeispiel · Technik", "M", f"Kundenbeispiel {r('barbara', 'name')}: {kcp('barbara', 'rolle', '[Start]')}. "
       f"Auf Instagram auf {kcp('barbara', 'zahl', '[Zahl]')} Follower gewachsen. {kcp('barbara', 'technik', '[Technik]')}", 2,
       lambda k: f'<div style="margin-top:30px;display:flex;align-items:center;gap:70px;flex:1">{ref_foto("barbara", 340)}'
       f'<div style="flex:1">' + h2(f'<span style="white-space:nowrap">{r("barbara", "name")}</span>', 64, 0)
       + f'<div style="margin-top:8px;font-size:28px;color:#8C8780">{kcp("barbara", "rolle", "[Start]")}</div>'
       + f'<div style="margin-top:22px;font-size:120px;font-weight:700;color:{MINT};white-space:nowrap;line-height:1">{kcp("barbara", "zahl", "[Zahl]")}</div>'
       f'<div style="margin-top:12px;font-size:30px;color:#B4AFA6">{kcp("barbara", "zahl_text", "[Follower auf Instagram]")}</div>'
       + f'<div style="{unsichtbar(k >= 2)}margin-top:28px;padding-top:20px;border-top:1px solid #34322F"><div style="{MONO}font-size:16px;letter-spacing:.14em;color:{MINT}">UND DIE TECHNIK?</div>'
         f'<div style="margin-top:10px;font-size:36px;line-height:1.35;color:#E4E0D8">{kcp("barbara", "technik", "[Technik]")}</div></div>'
       + "</div></div>")

stufen("Bedienen ist leicht", "M", "Bedienen ist leicht. Und aufbauen musst du es nicht allein. Das machen wir gemeinsam. Überleitung zum Angebot.", 2,
       lambda k: zitat(f"Bedienen ist leicht. <span style=\"{unsichtbar(k >= 2)}\">{m('Aufbauen machen wir gemeinsam.')}</span>", 100), STIL_MITTE)

# ---- Neu 18.11. (Alex, nach Vorlage Krasenbrink): Denkfehler KI-Content und Keine Erfahrung = dein Vorteil ----------
ki_denken = ["Ich muss technisch fit sein.", "Ich brauche erst den perfekten Prompt.", "Ich muss erst alles über KI lernen."]
ki_wirklich = [("Wissen, was du sagen willst", "Deine Erfahrung, deine Gespräche, deine Haltung."),
               ("Mit der KI chatten", "So wie du jeden Tag Nachrichten schreibst."),
               ("Prüfen und posten", "Die KI liefert. Du entscheidest, was rausgeht.")]


def denkfehler_ki(k):
    """Stufen: 1 Überschrift, 2 linke Box, 3–5 rechte Box Punkt für Punkt, 6 Schlusssatz."""
    return vergleich_boxen(k, eyebrow("Bei KI-Content") + h2(f"Der größte {c('Denkfehler')} beim Schreiben mit KI.", 72),
                           "WAS DIE MEISTEN DENKEN", ki_denken, "WIE ES WIRKLICH IST", ki_wirklich,
                           f'<div style="font-size:34px;font-weight:600">Du musst nur wissen, {m("was du sagen willst.")}</div>')


stufen("Denkfehler · KI-Content", "M", "Was die meisten denken: Ich muss technisch fit sein, ich brauche den perfekten Prompt, ich muss erst alles über KI lernen. Wie es wirklich ist: Du weißt, was du sagen willst. Du chattest mit der KI. Du prüfst und postest. Bewusst nicht erklären, was die KI im Hintergrund alles braucht.", 6, denkfehler_ki)

ki_zeitstrahl = [("Vor 5 Jahren", "KI für alle? Gab es nicht.", False), ("Ende 2022", "ChatGPT startet.", True),
                 ("2023", "Erste brauchbare Texte.", True), ("2024", "KI spricht in Echtzeit.", True),
                 ("2025", "Agenten erledigen Aufgaben selbst.", True), ("Heute", "Niemand hat zehn Jahre Erfahrung.", True)]


def zeitstrahl(k):
    n = len(ki_zeitstrahl)
    punkte = ""
    for j, (wann, was, aktiv) in enumerate(ki_zeitstrahl):
        x = 4 + j * (92 / (n - 1))
        oben = j % 2 == 0
        letzter = j == n - 1
        farbe = MINT if aktiv else "#6B665F"
        gross = 46 if letzter else 30
        da = "" if k > j else "visibility:hidden;"
        punkte += (f'<div style="{da}position:absolute;left:{x}%;top:50%;transform:translate(-50%,-50%);width:{gross}px;height:{gross}px;border-radius:50%;'
                   f'background:{farbe};{"box-shadow:0 0 0 12px rgba(125,219,166,.18),0 0 40px rgba(125,219,166,.6);" if letzter else ""}"></div>'
                   f'<div style="{da}position:absolute;left:{x}%;{"bottom:58%" if oben else "top:58%"};transform:translateX(-50%);width:300px;text-align:center">'
                   f'<div style="font-family:Newsreader,serif;font-style:italic;font-size:{46 if letzter else 38}px;color:{farbe}">{wann}</div>'
                   f'<div style="margin-top:6px;font-size:{30 if letzter else 26}px;line-height:1.3;font-weight:{700 if letzter else 500};color:{"#F4F2EC" if aktiv else "#8C8780"}">{was}</div></div>')
    return (eyebrow("Versprochen ist versprochen")
            + h2(f"Keine KI-Erfahrung? {m('Dein Vorteil.')}", 84)
            + sub("Niemand hat zehn Jahre Erfahrung mit KI. Wie auch?", 38, 20)
            + f'<div style="position:relative;flex:1;margin:10px 40px 0">'
              f'<div style="position:absolute;left:4%;right:4%;top:50%;height:4px;transform:translateY(-50%);border-radius:2px;'
              f'background:linear-gradient(90deg,#34322F 0%,{MINT} 22%,{MINT} 100%)"></div>{punkte}</div>'
            + f'<div style="{unsichtbar(k >= n + 1)}">' + pille(f"Du startest mit allen anderen bei null. {w('Und KI ist so einfach wie chatten.')}") + "</div>")


stufen("Keine Erfahrung · Vorteil", "M", "Den Loop vom Anfang schließen. Du hast noch nie mit KI gearbeitet? Das ist dein Vorteil. Vor fünf Jahren gab es KI für alle noch gar nicht. Ende 2022 startet ChatGPT, 2023 kommen die ersten brauchbaren Texte, 2024 spricht KI in Echtzeit, 2025 erledigen Agenten Aufgaben selbst. Niemand hat zehn Jahre Erfahrung. Du startest mit allen anderen bei null. Und KI ist so einfach wie chatten. Die Zeitlinie Jahr für Jahr aufbauen.", 7, zeitstrahl)


# ---- Ablauf: verkaufspsychologisch gestrafft, Stand Skript 23.10.2026 (22.10.2026) -------------------------------------------
# Jede Zeile: Folienname und welche Stufen gezeigt werden. "alle" = jede Aufbaustufe, "letzte" = nur die fertige Folie,
# Liste = genau diese Stufen (1-basiert). Folien, die hier fehlen, werden gebaut, aber nicht gezeigt.
ABLAUF = [
    # 1. Einstieg (Hook gestrichen, Platzhalter; Michael 22.11.)
    ("Titel", "alle"), ("Video · Unternehmensathlet", "alle"), ("Platzhalter Einstieg", "alle"), ("Was du heute mitnimmst", "alle"),
    ("First Mover · Ankündigung", "alle"),   # Michael 01.12.: Ankündigung, später kommt „First Mover · Chance“
    ("Social Proof früh", "alle"), ("Deal", "alle"), ("Code merken", "alle"),
    # 2. Zustand abholen (wie 27.10.; Marktlage und „Kein System“ gestrichen)
    ("Zustand · LinkedIn", "alle"), ("Umfrage 1", "alle"),
    # 3. Content auf LinkedIn, KI als nächstes Schreibwerkzeug
    ("LinkedIn ist tot?", "alle"), ("Frust · Content", "alle"), ("KI macht es schlimmer", "alle"), ("Lohnt sich Content?", "alle"), ("Proof of Concept", "alle"), ("Opportunity LinkedIn", "alle"),
    ("Schreibwerkzeuge", "alle"), ("Von Hand schneller", "alle"), ("Du bist hier", "alle"),
    # 4. KI-Warnung, Agenda, Case, Filter (Wendepunkt, Chancen-Fenster und Chancen-Umfrage gestrichen)
    ("KI ersetzt nichts", "alle"), ("Heute · Drei Dinge", "alle"), ("Case-Teaser", "alle"), ("Für wen das ist", "alle"),
    # 5. Teil 1 · So wirkt Content, Kette am Ende, Überleitung
    ("Kapitel 1", "alle"), ("Likes, keine Kunden", "alle"), ("Drei Aufgaben", "alle"), ("Aufgaben als Beitrag", "alle"),
    ("Content bringt Kunden", "alle"), ("Wer schreibt das?", "alle"), ("Nie LinkedIn", "alle"), ("Halbtagsjob", "alle"), ("Computer zu KI", "alle"),
    # 6. Teil 2 · Klingt das nach mir?
    ("Kapitel 2", "alle"), ("Klingt nach KI", "alle"), ("Bei diesen schon", "alle"), ("Kennt dich nicht", "alle"),
    ("Deine Stimme", "alle"), ("Gleiche KI", "alle"), ("Quiz · Von Hand", "alle"), ("Nicht im Prompt", "alle"), ("Wer gewinnt", "alle"),
    ("Kundenbeispiel · Reaktion", "alle"),   # Alex 02.12.: wieder drin; Michael 02.12.: Aufbau wie Caro & Moritz
    # 7. Teil 3 · Ganz einfach
    ("Kapitel 3", "alle"), ("Nur der richtige Prompt", "alle"), ("Freelancer oder Mitarbeiter", "alle"), ("Technik und Pflege", "alle"),
    ("Denkfehler · KI-Content", "alle"), ("Zoom gefunden", "alle"), ("Keine Erfahrung · Vorteil", "alle"), ("Du chattest", "alle"), ("Chat-Demo · Eingabe", "alle"), ("Chat-Demo · Wissen", "alle"), ("Chat-Demo · Formate", "alle"), ("Chat-Demo · Hooks", "alle"), ("Chat-Demo · LinkedIn", "alle"), ("Chat-Demo · Abschicken", "alle"), ("Chat-Demo · Lernen", "alle"), ("Die Rechnung", "alle"),
    ("Kundenbeispiel · Technik", "alle"), ("Bedienen ist leicht", "alle"),
    # 8. Vertrauensbrücke (wie 27.10.)
    ("Wer wir sind", "alle"), ("Zertifiziert", "alle"), ("First Mover · Chance", "alle"), ("First Mover", "alle"),
    ("Reichweite", "alle"),
    # 9. Pitch (wie 27.10., Angebot noch nicht neu)
    ("Ein weiteres Jahr", "alle"), ("Zwei Optionen", "alle"), ("Woran es scheitert", "alle"), ("Ergebnis zuerst", "alle"),
    ("Der Weg", "alle"), ("Einmal aufbauen", "alle"), ("Stimmen · Umsetzungsbegleitung", "alle"),
    ("Social Proof früh", "alle"), ("Marktanker", "alle"), ("Ja-Kette", "alle"), ("Dein Invest", "alle"), ("Garantie 2027", "alle"), ("Kalender offen", "alle"),
    # Michael 02.12.: Gruppen-Chat und „Referenz nach Invest“ (Barbara) gestrichen
    # 10. Qualifizieren, Kalender, Boni, Code, Schluss (wie 27.10.)
    ("So läuft dein Call ab", "alle"), ("Boni nach Einwand", "alle"), ("Buch dir keinen Call, wenn", "alle"),
    ("Code einlösen", "alle"), ("Live Q&A", "alle"),
]

alle_stufen = {}
for html, wer in FOLGE:
    alle_stufen.setdefault(Deck._label(html), []).append((html, wer))
auswahl = []
for label, modus in ABLAUF:
    if label not in alle_stufen:
        raise SystemExit(f"Folie „{label}“ steht im Ablauf, wird aber nicht gebaut.")
    s = alle_stufen[label]
    auswahl += s if modus == "alle" else [s[-1]] if modus == "letzte" else [s[k - 1] for k in modus]

# Frage-Folien (Eyebrow „Frage in den Chat“ / „Umfrage im Chat“): großes Fragezeichen hinter dem Inhalt
FRAGEZEICHEN = (f'<div class="frage-deko" style="position:absolute;right:-20px;top:50%;transform:translateY(-52%);z-index:-1;'
                f'font-size:1250px;font-weight:700;line-height:1;pointer-events:none;user-select:none;opacity:.2;'
                f'background:linear-gradient(160deg,{MINT} 0%,rgba(125,219,166,0) 78%);-webkit-background-clip:text;'
                f'background-clip:text;color:transparent">?</div>')


def mit_fragezeichen(html):
    frage = re.search(r">(Frage in den Chat|Umfrage im Chat)</div>", html)
    if not (frage or 'class="zitat-deko"' in html):
        return html
    html = re.sub(r'(<section[^>]*?style=")', r"\1position:relative;z-index:0;overflow:hidden;", html, count=1)
    return html.replace("</section>", FRAGEZEICHEN + "</section>", 1) if frage else html


# Einheitlicher Kopf (Review Michael 26.10.): Auf jeder Inhaltsfolie steht die Kopfzeile (Eyebrow) bei 88 px und die
# Überschrift bei 124 px, egal wie viel Inhalt folgt. Inhaltsfolien werden deshalb nie senkrecht zentriert.
# Ausgenommen sind Folien mit eigenem, freigegebenem Aufbau.
KOPF_OBEN, H2_OBEN = 88, 124
# Zweiter Typ „Aussage“: Fragen, Umfragen und große Aussagen mit wenig Inhalt beginnen tiefer, auf der Höhe von
# „Unser Versprechen“ (Garantie 2027), damit sie nicht oben kleben. Auch hier überall dieselbe Höhe.
AUSSAGE_KOPF, AUSSAGE_H2 = 219, 256
AUSSAGE_FOLIEN = {"Hook", "Zustand · Kalender", "Zustand · LinkedIn", "Umfrage 1", "Marktlage · 1 von 2", "Chance · Umfrage",
                  "iPhone", "Opportunity LinkedIn", "Reichweite", "Drei Quellen", "Das meinen wir nicht", "Stell dir mal vor",
                  "Ergebnis zuerst", "Hook · Content", "Lohnt sich Content?", "Du bist hier",
                  "Umfrage · Was hält dich ab", "Riesenvorteil", "Halbtagsjob", "Wer schreibt das?", "Nicht im Prompt", "Zoom gefunden", "Du chattest",
                  "Anfänger im Vorteil"}
KOPF_AUSNAHMEN = {"Titel", "First Mover · Chance", "First Mover · Ankündigung", "Video · Unternehmensathlet", "Deal", "Code merken", "Kein System", "Wendepunkt",
                  "Vertrauen braucht Zeit?", "Von Hand schneller", "KI klingt nach KI", "Likes, keine Kunden", "Nie LinkedIn", "KI macht es schlimmer", "Klingt nach KI", "Kennt dich nicht", "Wer gewinnt",
                  "Nur der richtige Prompt", "Technik und Pflege", "Bedienen ist leicht", "Platzhalter Einstieg", "Case-Teaser", "Kundenbeispiel · Reaktion", "Kundenbeispiel · Technik", "Einmal aufbauen", "Marktanker", "Dein Invest", "Garantie 2027",
                  "Kalender offen", "Proof · Gruppen-Chat", "Referenz nach Invest", "Code einlösen", "Boni nach Einwand", "Live Q&A"}
EYEBROW_ANFANG = re.compile(r"<div style=\"[^\"]*font-size:15px;letter-spacing:\.16em;text-transform:uppercase[^\"]*\">[^<]*</div>")


def einheitlicher_kopf(html):
    m = re.search(r'<section data-label="([^"]*)"[^>]*?style="([^"]*)">', html)
    label, stil = m.group(1).replace("&amp;", "&"), m.group(2)
    if label in KOPF_AUSNAHMEN or label.startswith(("Kapitel", "Case ·")) or "flex-direction:column" not in stil:
        return html
    rest = html[m.end():]
    kopf, h2_oben = (AUSSAGE_KOPF, AUSSAGE_H2) if label in AUSSAGE_FOLIEN else (KOPF_OBEN, H2_OBEN)
    eb = EYEBROW_ANFANG.match(rest)
    if eb:
        oben = kopf
        rest = rest[:eb.end()] + re.sub(r'^<h2 style="margin:\d+px 0 0;', f'<h2 style="margin:{h2_oben - kopf - 18}px 0 0;', rest[eb.end():], count=1)
    elif rest.startswith("<h2 "):
        oben = h2_oben
        rest = re.sub(r'^<h2 style="margin:\d+px 0 0;', '<h2 style="margin:0 0 0;', rest, count=1)
    else:
        return html
    neuer_stil = stil.replace("justify-content:center", "justify-content:flex-start") + f";padding-top:{oben}px"
    return html[:m.start(2)] + neuer_stil + html[m.end(2):m.end()] + rest


auswahl = [(mit_fragezeichen(einheitlicher_kopf(f)), wer) for f, wer in auswahl]
d.folien = [f for f, _ in auswahl]
d.kuerzel([(n, n, wer) for n, (_, wer) in enumerate(auswahl, 1)])
d.speichern(ZIEL, titel="Das KI-Content-System, mit dem wir auf LinkedIn 1 Mio+ verdient haben")


# ---- UA-Design ---------------------------------------------------------------------------------------------------
# Dieses Webinar läuft im UA-Design (Farben und Schriften aus dem Skill ua-design, ua_slides.js). Gebaut wird zuerst
# im Grundgerüst der Kooperation, danach werden Farben und Schriften umgesetzt. Es gibt nur diese eine Fassung.
# Die Farbbedeutung bleibt: Mint „gelöst“ → Türkis, Terracotta „Problem“ → Signalrot, Grautöne → UA-Grün.
# Gelb für OFFEN-Kästen, die Temperatur-Skala und das Claude-Logo bleiben unverändert.
UA_FARBEN = {
    # gelöst, gut, Gewinn → Türkis 2CD99C
    "#7DDBA6": "#2CD99C", "#57C98C": "#1FB585", "#A9E8C5": "#8CEBC9", "#2E8B5A": "#1E9C70", "#2C4A3A": "#1F4A3D",
    # Problem, Dringlichkeit → Signalrot D60748
    "#E8917A": "#D60748", "#B4513A": "#9E0535", "#3A1B12": "#2A0610", "#241512": "#1C050C", "#2B1915": "#22060E",
    "#5A3A30": "#4A0A1E", "#1A1613": "#140508",
    # Bühne und Karten → Schwarz und UA-Karte 141414
    "#0D0D0D": "#000000", "#131312": "#141414", "#1C1B1A": "#1A1A1A", "#34322F": "#24302E",
    # Tiefgrün für Verläufe → in Richtung UA-Grün
    "#10241A": "#0B1F1B", "#152C20": "#102A24", "#1A4231": "#17443A", "#132A1F": "#0F2722", "#3C4A45": "#33504A",
    # Text: Weiß statt Creme, Sekundärtext UA-Grün statt Grau
    "#F4F2EC": "#FFFFFF", "#EDEBE5": "#FFFFFF", "#E4E0D8": "#FFFFFF", "#F0EEE6": "#FFFFFF", "#141413": "#000000",
    "#B4AFA6": "#78A49C", "#8C8780": "#78A49C", "#6B665F": "#4E6E68", "#5A564F": "#3F5A55",
}
UA_RGB = {"125,219,166": "44,217,156", "232,145,122": "214,7,72", "244,242,236": "255,255,255", "13,13,13": "0,0,0"}
UA_SCHRIFTEN = ('<link href="https://fonts.googleapis.com/css2?family=League+Spartan:wght@700;800'
                '&family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">\n'
                # Folie nie stauchen: in Fenstern unter 1920 px schrumpfte #deck mit, der Text brach dann anders um als im PDF
                "<style>#deck{flex-shrink:0!important;width:1920px!important;height:1080px!important}"
                "@keyframes punktBlinken{0%,100%{opacity:1}50%{opacity:.15}}"
                "h1,h2{font-family:'League Spartan',sans-serif!important;text-transform:uppercase;"
                "color:#78A49C;letter-spacing:-0.01em!important}"
                ".frage-deko{font-family:'League Spartan',sans-serif!important}"
                ".bleibt-tuerkis{color:#2CD99C!important}"
                # Sprechblasen komplett pink mit weißer Schrift
                ".blase{background:linear-gradient(160deg,#2A0610,#22060E)!important;border:1.5px solid #D60748!important;color:#FFFFFF!important;"
                "box-shadow:0 0 50px -22px rgba(214,7,72,.75),0 20px 40px -20px #000!important}"
                # Leichter Glanz auf farbigen Karten und Nummern-Kacheln
                ".karte,.nummer,.antwort{position:relative}"
                ".karte-coral::before,.karte-mint::before,.nummer::before,.antwort::before{content:'';position:absolute;inset:0;border-radius:inherit;"
                "background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(255,255,255,0) 45%);pointer-events:none}"
                # In pinken Karten keine grüne Schrift
                ".karte-coral .karte-text{color:#FF8DB4!important}"
                ".nummer-coral{background:linear-gradient(160deg,#2A0610,#22060E)!important;border:1.5px solid #D60748!important}"
                ".nummer-coral .nummer-zahl{background:#D60748!important;color:#FFFFFF!important}"
                ".nummer-mint{background:linear-gradient(160deg,#0B1F1B,#102A24)!important;border:1.5px solid #2CD99C!important}"
                ".nummer-mint .nummer-zahl{background:#2CD99C!important;color:#000000!important}"
                # Live-Pille auf dem Titel: weiße Schrift auf Signalrot
                ".badge-live{color:#FFFFFF!important}.badge-live span{background:#FFFFFF!important}"
                # Antwort-Karten: schwarz, Verlaufsrahmen mit leichtem Glanz, Schrift in der Rahmenfarbe
                ".antwort-problem{background:linear-gradient(160deg,#2A0610,#22060E)!important;border:1.5px solid #D60748!important;"
                "color:#FFFFFF;box-shadow:0 0 50px -22px rgba(214,7,72,.75)}"
                ".antwort-gut{background:linear-gradient(160deg,#0B1F1B,#102A24)!important;border:1.5px solid #2CD99C!important;"
                "color:#FFFFFF;box-shadow:0 0 50px -22px rgba(44,217,156,.7)}"
                "</style>\n")


def ua_fassung(quelle):
    """Setzt die gebaute Datei in die UA-Brandfarben und -Schriften um (überschreibt sie)."""
    t = quelle.read_text(encoding="utf-8")
    t = re.sub(r"#[0-9A-Fa-f]{6}\b", lambda m: UA_FARBEN.get(m.group(0).upper(), m.group(0)), t)
    t = re.sub(r"rgba?\(\s*(\d+\s*,\s*\d+\s*,\s*\d+)",
               lambda m: m.group(0).replace(m.group(1), UA_RGB.get(re.sub(r"\s", "", m.group(1)), m.group(1))), t)
    # Kicker und Labels: Montserrat fett statt Space Mono, Fließtext Montserrat, Überschriften League Spartan
    t = re.sub(r"'Space Mono',\s*monospace;?", "'Montserrat',sans-serif;font-weight:700;", t)
    t = t.replace("'Space Grotesk'", "'Montserrat'")
    t = re.sub(r"'?Newsreader'?,\s*serif", "'League Spartan',sans-serif", t)
    # In Überschriften nie UA-Grün und Türkis im selben Satz: Hervorhebungen werden dort weiß
    t = re.sub(r"<h2\b.*?</h2>", lambda m: m.group(0).replace("color:#2CD99C", "color:#FFFFFF"), t, flags=re.S)
    t = re.sub(r"(\d) (€|%)", "\\1&nbsp;\\2", t)
    # Alle schwarzen Folien bekommen den grünen Verlauf (wie „Code merken“), nur am <section>-Hintergrund
    VERLAUF = "linear-gradient(120deg,#000000 0%,#0B1F1B 100%)"
    t = re.sub(r'(<section\b[^>]*?style="[^"]*?background:)#000000(?=[;"])', lambda m: m.group(1) + VERLAUF, t)
    t = re.sub(r'(<section\b[^>]*?style="[^"]*?transparent 55%\), )#000000(?=[;"])', lambda m: m.group(1) + VERLAUF, t)
    # Sprecher-Kürzel (A, M, A/M) rechts unten ausblenden, auf Wunsch von Michael (26.10.)
    t = re.sub(r'<div style="position:absolute;right:24px;bottom:16px;z-index:9;[^"]*">[^<]*</div>', "", t)
    t = t.replace("</head>", UA_SCHRIFTEN + "</head>", 1)
    quelle.write_text(t, encoding="utf-8")
    print(f"UA-Design angewendet: {quelle}")


ua_fassung(ZIEL)

# Privater Bau mit echten Referenzen, nur wenn die lokale Datei existiert
if not PRIVAT and (REF_DATEI.exists() or KUNDEN_BILD.exists()):
    subprocess.run([sys.executable, __file__], env={**os.environ, "LPS_PRIVAT": "1"}, check=True)
