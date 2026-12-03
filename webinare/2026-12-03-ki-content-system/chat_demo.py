"""Chat-Animation „So arbeitest du mit dem System“ (Michael 01.12.2026), sieben Folien nach „Du chattest“.

Jede Folie spielt ihre Animation ab, sobald sie aufgerufen wird. Alles läuft mit CSS: Wenn die Folie sichtbar wird,
startet die Animation neu. Der Grundzustand jedes Elements ist das Endbild. Im PDF sind Animationen abgeschaltet
(deck/pdf.py), deshalb zeigt das PDF automatisch das fertige Bild jeder Folie.

Die Texte in den Fenstern sind ein Vorführ-Beispiel, keine echte Kundengeschichte.
"""
import html as _html

from folien_lib import MINT, MONO, csvg, eyebrow, m

TEXT, GRAU, DUNKEL = "#F4F2EC", "#B4AFA6", "#8A857C"
FENSTER = "#1A1A18"
LINIE = "rgba(244,242,236,.12)"
BUEHNE_H = 720          # Höhe der Bühne unter der Überschrift
BUEHNE_B = 1728         # volle Inhaltsbreite (1920 - 2 × 96)

CSS = ("<style>"
       "@keyframes cdIn{from{opacity:0;transform:translateY(18px)}}"
       "@keyframes cdFade{from{opacity:0}}"
       "@keyframes cdZeichen{from{opacity:0}}"
       "@keyframes cdLinie{from{stroke-dashoffset:1}}"
       "@keyframes cdDruck{0%,100%{transform:scale(1)}45%{transform:scale(.84)}}"
       "@keyframes cdRing{0%{transform:translate(-50%,-50%) scale(.2);opacity:.9}100%{transform:translate(-50%,-50%) scale(2.6);opacity:0}}"
       "@keyframes cdBlinken{50%{opacity:0}}"
       "@keyframes cdPunkte{0%,80%,100%{opacity:.25}40%{opacity:1}}"
       "@keyframes cdBalken{from{width:0}}"
       "@keyframes cdNurWaehrend{0%,100%{opacity:1}}"
       "@keyframes cdFluss{0%{offset-distance:0%;opacity:0}12%{opacity:1}88%{opacity:1}100%{offset-distance:100%;opacity:0}}"
       "@keyframes cdWahl{from{border-color:rgba(244,242,236,.14);background:#22221F;box-shadow:none}}"
       "@keyframes cdZeiger{from{opacity:0;transform:translate(var(--dx),var(--dy))}30%{opacity:1}}"
       "@keyframes cdEinfuegen{0%{opacity:0;background:rgba(125,219,166,.0)}8%{opacity:1;background:rgba(125,219,166,.28)}100%{background:rgba(125,219,166,0)}}"
       "@keyframes cdLetzter{0%,100%{box-shadow:4px 0 0 #7DDBA6}}"
       "@keyframes cdAufklappen{from{max-width:0}}"
       "@keyframes cdMarkieren{0%,55%{max-width:8em;background:transparent}56%,99.9%{max-width:8em;background:rgba(125,219,166,.38)}100%{max-width:0}}"
       "</style>")


# ---- kleine Bausteine -------------------------------------------------------------------------------------
def rein(t, dauer=.5):
    """Element blendet nach t Sekunden ein (und ist im PDF sofort sichtbar)."""
    return f"animation:cdIn {dauer}s cubic-bezier(.2,.9,.3,1) {t:.2f}s both;"


def nur_bis(t):
    """Element ist nur bis t Sekunden sichtbar (Grundzustand unsichtbar, also auch im PDF weg)."""
    return f"opacity:0;animation:cdNurWaehrend {t:.2f}s linear 0s;"


def tippen(text, start, tempo=.035, farbe=TEXT):
    """Text erscheint Buchstabe für Buchstabe; der Schreibstrich sitzt immer hinter dem letzten Buchstaben.
    Gibt (html, endzeit) zurück."""
    teile, t = [], start
    for j, z in enumerate(text):
        schritt = tempo * (4 if z in ".,:?" else 1)
        dauer = schritt if j < len(text) - 1 else 1.2          # am Ende blinkt der Strich noch kurz
        teile.append(f'<span style="animation:cdZeichen .01s linear {t:.2f}s both,cdLetzter {dauer:.2f}s step-end {t:.2f}s">'
                     f'{_html.escape(z)}</span>')
        t += schritt
    return f'<span style="color:{farbe}">{"".join(teile)}</span>', t


def zeiger(x, y, ankunft, klick, dx=260, dy=220):
    """Mauszeiger fährt nach (x, y) und klickt. Endbild: Zeiger steht auf dem gewählten Feld."""
    pfeil = ('<svg width="40" height="40" viewBox="0 0 24 24"><path d="M4 2.5 19.5 14l-7 1.2 4.2 7.3-2.9 1.6-4.2-7.4L4 21.5Z" '
             'fill="#F4F2EC" stroke="#0D0D0D" stroke-width="1.3" stroke-linejoin="round"/></svg>')
    return (f'<div style="position:absolute;left:{x}px;top:{y}px;width:0;height:0;z-index:20">'
            f'<div style="position:absolute;left:0;top:0;width:70px;height:70px;border-radius:50%;border:3px solid {MINT};'
            f'opacity:0;animation:cdRing .7s ease-out {klick:.2f}s"></div>'
            f'<div style="position:absolute;left:-6px;top:-4px;--dx:{dx}px;--dy:{dy}px;'
            f'animation:cdZeiger {klick - ankunft:.2f}s cubic-bezier(.3,.8,.3,1) {ankunft:.2f}s both,cdDruck .25s ease {klick:.2f}s">{pfeil}</div></div>')


def fenster(inner, breite, hoehe, titel="Claude", links=None, oben=0, extra=""):
    """Chatfenster mit Titelleiste. links=None zentriert das Fenster auf der Bühne."""
    links = (BUEHNE_B - breite) // 2 if links is None else links
    kopf = (f'<div style="height:62px;flex:0 0 auto;display:flex;align-items:center;gap:14px;padding:0 26px;border-bottom:1px solid {LINIE}">'
            + "".join(f'<span style="width:13px;height:13px;border-radius:50%;background:{f}"></span>' for f in ("#5A5650", "#5A5650", "#5A5650"))
            + f'<span style="margin-left:18px;display:flex;align-items:center;gap:12px;font-size:22px;font-weight:600;color:{GRAU}">'
            f'{csvg(26, 9)}{titel}</span></div>')
    return (f'<div style="position:absolute;left:{links}px;top:{oben}px;width:{breite}px;height:{hoehe}px;background:{FENSTER};'
            f'border:1px solid {LINIE};border-radius:26px;box-shadow:0 40px 90px -30px rgba(0,0,0,.9);overflow:hidden;'
            f'display:flex;flex-direction:column;{extra}">{kopf}{inner}</div>')


def browser(inner, breite, hoehe, links=None, oben=0, extra=""):
    """Browserfenster mit LinkedIn in der Adresszeile."""
    links = (BUEHNE_B - breite) // 2 if links is None else links
    kopf = (f'<div style="height:62px;flex:0 0 auto;display:flex;align-items:center;gap:14px;padding:0 26px;border-bottom:1px solid {LINIE};background:#141413">'
            + "".join(f'<span style="width:13px;height:13px;border-radius:50%;background:{f}"></span>' for f in ("#5A5650", "#5A5650", "#5A5650"))
            + f'<span style="margin-left:24px;flex:1;max-width:520px;height:36px;border-radius:18px;background:#262624;display:flex;align-items:center;'
            f'padding:0 18px;font-size:19px;color:{GRAU};{MONO}">linkedin.com/feed</span></div>')
    return (f'<div style="position:absolute;left:{links}px;top:{oben}px;width:{breite}px;height:{hoehe}px;background:#1B1F23;'
            f'border:1px solid {LINIE};border-radius:22px;box-shadow:0 40px 90px -30px rgba(0,0,0,.9);overflow:hidden;'
            f'display:flex;flex-direction:column;{extra}">{kopf}{inner}</div>')


def buehne(inner):
    return f'<div style="position:relative;margin-top:34px;width:{BUEHNE_B}px;height:{BUEHNE_H}px">{CSS}{inner}</div>'


def kopf(schritt, ueberschrift):
    return (eyebrow(f"So arbeitest du mit dem System · Schritt {schritt} von 7")
            + f'<h2 style="margin:18px 0 0;font-weight:700;letter-spacing:-0.025em;line-height:1.05;font-size:68px">{ueberschrift}</h2>')


def claude_zeile(inner, oben=0):
    return (f'<div style="display:flex;gap:20px;align-items:flex-start;margin-top:{oben}px">'
            f'<div style="flex:0 0 auto;margin-top:2px">{csvg(40, 8)}</div><div style="flex:1;font-size:30px;line-height:1.4">{inner}</div></div>')


def nutzer_blase(text, size=24, style=""):
    return (f'<div style="align-self:flex-end;max-width:860px;background:#2C2C29;border-radius:22px 22px 6px 22px;padding:18px 26px;'
            f'font-size:{size}px;line-height:1.45;color:{TEXT};{style}">{text}</div>')


PROMPT = ("Hatte heute ein Kundengespräch. Sie hat sich nie getraut zu posten, "
          "weil sie dachte, sie hat nichts zu sagen. Mach mir daraus einen Beitrag.")

FORMATE = [("Kundenstory", "Ihr Weg vom Zögern zum ersten Beitrag."),
           ("Fokus-Pain", "Die Situation: „Ich habe nichts zu sagen.“"),
           ("Umfrage", "Was hält dich vom Posten ab?")]

HOOKS = ["„Ich habe nichts zu sagen.“ Diesen Satz höre ich jede Woche.",
         "Zwei Jahre hat sie nichts gepostet. Nicht aus Zeitmangel.",
         "Die größte Hürde auf LinkedIn ist kein Algorithmus."]

BEITRAG = ["„Ich habe nichts zu sagen.“", "Diesen Satz höre ich jede Woche.",
           "Letzte Woche wieder. Von einer Kundin, die seit Jahren richtig gute Arbeit macht.",
           "Wir haben kurz {WORT}. Danach hatte sie mehr Themen als Zeit.",
           "Du hast genug zu sagen. Du hast es nur noch nie aufgeschrieben."]


def beitrag_html(wort="gesprochen", size=26):
    zeilen = [z.replace("{WORT}", wort) for z in BEITRAG]
    return "".join(f'<p style="margin:0 0 {14 if j else 18}px;font-size:{size}px;line-height:1.42;'
                   f'{"font-weight:700;" if j == 0 else ""}color:{TEXT}">{z}</p>' for j, z in enumerate(zeilen))


# ---- die sieben Szenen ------------------------------------------------------------------------------------
def szene_eingabe():
    getippt, ende = tippen(PROMPT, 1.2, .034)
    senden = ende + .5
    knopf = (f'<div style="position:absolute;right:28px;bottom:26px;width:62px;height:62px;border-radius:50%;background:{MINT};'
             f'display:flex;align-items:center;justify-content:center;animation:cdDruck .35s ease {senden:.2f}s">'
             '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#0D0D0D" stroke-width="2.6" stroke-linecap="round" '
             'stroke-linejoin="round"><path d="M12 19V5M5 12l7-7 7 7"/></svg></div>')
    body = (f'<div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;{rein(.2)}">'
            f'{csvg(70, 8)}<div style="font-size:46px;font-weight:600;color:{TEXT}">Woran arbeiten wir heute?</div></div>'
            f'<div style="position:relative;margin:0 34px 34px;min-height:236px;border:1px solid rgba(244,242,236,.2);border-radius:22px;'
            f'background:#22221F;padding:28px 120px 28px 32px;font-size:34px;line-height:1.45">{getippt}{knopf}</div>')
    return buehne(fenster(body, 1320, BUEHNE_H))


QUELLEN = [  # (Art, Titel, x, y) – Mittelpunkt der Karte auf der Bühne
    ("Skill", "Deine Stimme", 205, 95), ("Wissen", "Positionierung & Angebot", 205, 360), ("Wissen", "Fakten & Zahlen", 205, 625),
    ("Konnektor", "Fotos aus deiner Mediathek", 1523, 95), ("Konnektor", "Notizen & Gespräche", 1523, 360),
    ("Daten", "Deine Beiträge & Engagement", 1523, 625)]


def szene_wissen():
    cx, cy = BUEHNE_B // 2, BUEHNE_H // 2
    kw, kh = 370, 132
    linien, karten, punkte = "", "", ""
    for j, (art, titel, x, y) in enumerate(QUELLEN):
        t = .8 + j * .45
        ex = x + kw // 2 if x < cx else x - kw // 2          # Linie endet an der Innenkante der Karte
        linien += (f'<line x1="{cx}" y1="{cy}" x2="{ex}" y2="{y}" pathLength="1" stroke="{MINT}" stroke-opacity=".55" stroke-width="3" '
                   f'stroke-dasharray="1" style="animation:cdLinie .6s ease-out {t:.2f}s both"/>')
        karten += (f'<div style="position:absolute;left:{x - kw // 2}px;top:{y - kh // 2}px;width:{kw}px;height:{kh}px;box-sizing:border-box;'
                   f'border:1px solid rgba(125,219,166,.4);border-radius:20px;background:#151B17;padding:20px 24px;display:flex;'
                   f'flex-direction:column;justify-content:center;gap:8px;{rein(t + .45)}">'
                   f'<div style="{MONO}font-size:15px;letter-spacing:.16em;text-transform:uppercase;color:{MINT}">{art}</div>'
                   f'<div style="font-size:29px;font-weight:600;line-height:1.15">{titel}</div></div>')
        for n in range(2):                                    # Infos fließen zur Mitte, immer wieder
            punkte += (f'<div style="position:absolute;left:0;top:0;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;'
                       f'background:{MINT};box-shadow:0 0 14px {MINT};offset-path:path(\'M {ex} {y} L {cx} {cy}\');offset-rotate:0deg;'
                       f'opacity:0;animation:cdFluss 1.6s ease-in {4.0 + j * .25 + n * .8:.2f}s infinite"></div>')
    mitte = (f'<div style="position:absolute;left:{cx - 170}px;top:{cy - 170}px;width:340px;height:340px;border-radius:50%;'
             f'background:radial-gradient(circle at 50% 40%,#1E2A22,#121512);border:2px solid {MINT};box-shadow:0 0 80px -10px rgba(125,219,166,.45);'
             f'display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;text-align:center;{rein(.2)}">'
             f'{csvg(84, 7)}<div style="font-size:30px;font-weight:700;line-height:1.15">Dein<br>Content-System</div></div>')
    auftrag = (f'<div style="position:absolute;left:{cx - 300}px;top:-8px;width:600px;text-align:center;font-size:21px;color:{GRAU};{rein(.2)}">'
               f'„… Mach mir daraus einen Beitrag.“</div>')
    svg = f'<svg width="{BUEHNE_B}" height="{BUEHNE_H}" style="position:absolute;left:0;top:0">{linien}</svg>'
    return buehne(svg + auftrag + karten + punkte + mitte)


def chat_fenster_oben(inner):
    return fenster(f'<div style="flex:1;display:flex;flex-direction:column;padding:30px 40px;gap:22px">{inner}</div>', 1500, BUEHNE_H)


def szene_formate():
    antwort, ende = tippen("Daraus kann ich drei Formate machen. Welches nehmen wir?", .6, .03)
    links0 = (BUEHNE_B - 1500) // 2
    kw, gap = 452, 22
    karten = ""
    for j, (t_, txt) in enumerate(FORMATE):
        wahl = (f'animation:cdIn .5s ease {ende + .3 + j * .35:.2f}s both,cdWahl .3s ease {ende + 3.0:.2f}s both;'
                if j == 0 else rein(ende + .3 + j * .35))
        rahmen = f"border:2px solid {MINT};background:#16231B;box-shadow:0 0 40px -8px rgba(125,219,166,.5);" if j == 0 \
            else "border:2px solid rgba(244,242,236,.14);background:#22221F;"
        karten += (f'<div style="width:{kw}px;height:220px;box-sizing:border-box;border-radius:22px;{rahmen}padding:26px 28px;'
                   f'display:flex;flex-direction:column;gap:12px;{wahl}">'
                   f'<div style="{MONO}font-size:15px;letter-spacing:.16em;text-transform:uppercase;color:{MINT}">Format {j + 1}</div>'
                   f'<div style="font-size:38px;font-weight:700">{t_}</div>'
                   f'<div style="font-size:25px;line-height:1.35;color:{GRAU}">{txt}</div></div>')
    inner = (nutzer_blase(PROMPT)
             + claude_zeile(antwort)
             + f'<div style="display:flex;gap:{gap}px;margin:6px 0 0 60px">{karten}</div>')
    # Mitte der ersten Karte: links0 + 40 (Innenabstand) + 60 (Einzug) + kw/2; Höhe ungefähr aus dem Fensteraufbau
    return buehne(chat_fenster_oben(inner) + zeiger(links0 + 100 + kw // 2, 520, ende + 2.2, ende + 3.0))


def szene_hooks():
    antwort, ende = tippen("Drei Einstiege für deine Kundenstory:", .6, .03)
    links0 = (BUEHNE_B - 1500) // 2
    wahl_t = ende + 3.2
    zeilen = ""
    for j, h in enumerate(HOOKS):
        an = ende + .3 + j * .35
        stil = (f'border:2px solid {MINT};background:#16231B;box-shadow:0 0 40px -8px rgba(125,219,166,.5);'
                f'animation:cdIn .5s ease {an:.2f}s both,cdWahl .3s ease {wahl_t:.2f}s both;') if j == 0 \
            else f'border:2px solid rgba(244,242,236,.14);background:#22221F;{rein(an)}'
        zeilen += (f'<div style="height:84px;box-sizing:border-box;border-radius:18px;{stil}padding:0 28px;display:flex;align-items:center;gap:22px">'
                   f'<span style="{MONO}font-size:18px;color:{MINT}">Hook {j + 1}</span>'
                   f'<span style="font-size:28px">{h}</span></div>')
    fertig = wahl_t + 3.2
    status = (f'<div style="margin:4px 0 0 60px;display:flex;align-items:center;gap:22px;{rein(wahl_t + .5)}">'
              f'<div style="position:relative;width:520px;height:12px;border-radius:6px;background:#2C2C29;overflow:hidden">'
              f'<div style="position:absolute;inset:0;background:{MINT};border-radius:6px;animation:cdBalken {fertig - wahl_t - .6:.2f}s linear {wahl_t + .6:.2f}s both"></div></div>'
              f'<span style="display:grid;font-size:27px">'
              f'<span style="grid-area:1/1;color:{GRAU};{nur_bis(fertig)}">Beitrag wird geschrieben'
              + "".join(f'<span style="animation:cdPunkte 1.2s {i * .2:.1f}s infinite">.</span>' for i in range(3)) + "</span>"
              f'<span style="grid-area:1/1;color:{MINT};font-weight:600;animation:cdFade .4s ease {fertig:.2f}s both">✓ Beitrag fertig</span></span></div>')
    chip = (f'<div style="display:inline-flex;align-self:flex-start;align-items:center;gap:12px;margin-left:60px;padding:10px 20px;border-radius:999px;'
            f'border:1px solid rgba(125,219,166,.45);background:rgba(125,219,166,.08);font-size:22px;color:{MINT}">✓ Format: Kundenstory</div>')
    inner = (chip + claude_zeile(antwort)
             + f'<div style="display:flex;flex-direction:column;gap:16px;margin-left:60px">{zeilen}</div>' + status)
    return buehne(chat_fenster_oben(inner) + zeiger(links0 + 1260, 254, wahl_t - .8, wahl_t))


def szene_linkedin():
    kopiert = 2.0
    einfuegen = 3.6
    knopf = (f'<span style="display:grid;align-self:flex-start;margin-top:18px">'
             f'<span style="grid-area:1/1;padding:12px 24px;border-radius:12px;background:#2C2C29;font-size:22px;{nur_bis(kopiert + .1)}">⧉ Kopieren</span>'
             f'<span style="grid-area:1/1;padding:12px 24px;border-radius:12px;background:rgba(125,219,166,.14);color:{MINT};font-size:22px;font-weight:600;'
             f'animation:cdFade .3s ease {kopiert + .1:.2f}s both">✓ Kopiert</span></span>')
    chat = fenster(f'<div style="flex:1;display:flex;flex-direction:column;padding:28px 30px">'
                   f'<div style="display:flex;align-items:center;gap:14px;font-size:22px;color:{GRAU}">{csvg(30, 8)}Dein Beitrag</div>'
                   f'<div style="margin-top:18px;padding:22px 24px;border-radius:18px;background:#22221F;border:1px solid {LINIE}">{beitrag_html(size=20)}</div>'
                   f'{knopf}</div>', 620, BUEHNE_H, links=0)
    komponist = (f'<div style="flex:1;display:flex;flex-direction:column;padding:30px 36px">'
                 f'<div style="display:flex;align-items:center;gap:18px"><div style="width:64px;height:64px;border-radius:50%;background:#3A4A42;'
                 f'display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:700">Du</div>'
                 f'<div><div style="font-size:26px;font-weight:600">Beitrag erstellen</div><div style="font-size:19px;color:{GRAU}">Für: Alle</div></div></div>'
                 f'<div style="position:relative;flex:1;margin-top:24px">'
                 f'<div style="position:absolute;inset:0;font-size:28px;color:{DUNKEL};{nur_bis(einfuegen)}">Worüber möchtest du sprechen?</div>'
                 f'<div style="border-radius:10px;padding:6px 8px;margin:-6px -8px;animation:cdEinfuegen 1.6s ease-out {einfuegen:.2f}s both">{beitrag_html(size=26)}</div></div>'
                 f'<div style="display:flex;justify-content:flex-end;border-top:1px solid {LINIE};padding-top:20px">'
                 f'<span style="padding:12px 34px;border-radius:999px;background:#0A66C2;font-size:23px;font-weight:600">Posten</span></div></div>')
    rechts = browser(komponist, 1060, BUEHNE_H, links=BUEHNE_B - 1060)
    tasten = (f'<div style="position:absolute;left:{BUEHNE_B - 1060 + 700}px;top:150px;padding:10px 20px;border-radius:12px;background:#2C2C29;'
              f'border:1px solid rgba(244,242,236,.25);{MONO}font-size:24px;opacity:0;'
              f'animation:cdNurWaehrend 1.1s linear {einfuegen - .7:.2f}s">⌘ V</div>')
    pfeil = (f'<div style="position:absolute;left:628px;top:{BUEHNE_H // 2 - 30}px;width:40px;font-size:44px;color:{MINT};text-align:center;'
             f'{rein(einfuegen - .6)}">→</div>')
    return buehne(chat + pfeil + rechts + tasten + zeiger(115, 528, kopiert - .9, kopiert))


def szene_abschicken():
    markieren, ersetzen = 1.4, 2.6
    ende = ersetzen + .9
    # altes Wort: wird markiert und klappt dann weg; neues Wort klappt beim Tippen auf (keine Lücke, kein Überlappen)
    wort = (f'<span style="display:inline-block;vertical-align:bottom;white-space:nowrap;overflow:hidden;max-width:0;border-radius:6px;'
            f'animation:cdMarkieren {ersetzen:.2f}s linear 0s">gesprochen</span>'
            f'<span style="display:inline-block;vertical-align:bottom;white-space:nowrap;overflow:hidden;max-width:8em;color:{MINT};'
            f'border-bottom:3px dotted {MINT};animation:cdAufklappen .9s steps(11) {ersetzen:.2f}s both">telefoniert</span>')
    posten = ende + 1.4
    komponist = (f'<div style="flex:1;display:flex;flex-direction:column;padding:30px 40px">'
                 f'<div style="display:flex;align-items:center;gap:18px"><div style="width:64px;height:64px;border-radius:50%;background:#3A4A42;'
                 f'display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:700">Du</div>'
                 f'<div><div style="font-size:26px;font-weight:600">Beitrag erstellen</div><div style="font-size:19px;color:{GRAU}">Für: Alle</div></div></div>'
                 f'<div style="flex:1;margin-top:26px">{beitrag_html(wort, 31)}</div>'
                 f'<div style="display:flex;justify-content:flex-end;border-top:1px solid {LINIE};padding-top:20px">'
                 f'<span style="padding:14px 40px;border-radius:999px;background:#0A66C2;font-size:25px;font-weight:600;'
                 f'animation:cdDruck .3s ease {posten:.2f}s">Posten</span></div></div>')
    breite = 1300
    links0 = (BUEHNE_B - breite) // 2
    hinweis = (f'<div style="position:absolute;left:{links0 + breite + 24}px;top:330px;width:{BUEHNE_B - links0 - breite - 24}px;'
               f'font-size:22px;line-height:1.35;color:{MINT};{rein(ende)}">← deine<br>Anpassung</div>')
    fertig = (f'<div style="position:absolute;left:{BUEHNE_B // 2 - 240}px;top:92px;width:480px;padding:18px 0;border-radius:999px;'
              f'background:#16231B;border:2px solid {MINT};text-align:center;font-size:27px;font-weight:600;color:{MINT};'
              f'box-shadow:0 20px 60px -10px rgba(0,0,0,.8);z-index:25;{rein(posten + .5)}">✓ Beitrag veröffentlicht</div>')
    return buehne(browser(komponist, breite, BUEHNE_H) + hinweis
                  + zeiger(links0 + breite - 110, BUEHNE_H - 52, posten - 1.0, posten) + fertig)


def szene_lernen():
    cx, cy = BUEHNE_B // 2, BUEHNE_H // 2
    rx, ry = 560, 280
    ring = f"M {cx - rx} {cy} A {rx} {ry} 0 1 1 {cx + rx} {cy} A {rx} {ry} 0 1 1 {cx - rx} {cy}"
    schritte = [("01", "Beitrag ist live", "Du hast abgeschickt.", cx, cy - ry),
                ("02", "Daten neu einlesen", "Dein System holt sich den Stand.", cx + rx, cy),
                ("03", "Anpassungen erkennen", "„gesprochen“ → „telefoniert“", cx, cy + ry),
                ("04", "Engagement auswerten", "Was hat in den letzten Tagen gewirkt?", cx - rx, cy)]
    kw, kh = 490, 150
    karten = ""
    for j, (nr, titel, txt, x, y) in enumerate(schritte):
        karten += (f'<div style="position:absolute;left:{x - kw // 2}px;top:{y - kh // 2}px;width:{kw}px;height:{kh}px;box-sizing:border-box;'
                   f'border:1px solid rgba(125,219,166,.45);border-radius:22px;background:#151B17;padding:20px 26px;display:flex;'
                   f'flex-direction:column;justify-content:center;gap:6px;{rein(.5 + j * 1.0)}">'
                   f'<div style="{MONO}font-size:15px;letter-spacing:.16em;color:{MINT}">{nr}</div>'
                   f'<div style="font-size:31px;font-weight:700;white-space:nowrap">{titel}</div>'
                   f'<div style="font-size:22px;color:{GRAU};white-space:nowrap">{txt}</div></div>')
    svg = (f'<svg width="{BUEHNE_B}" height="{BUEHNE_H}" style="position:absolute;left:0;top:0">'
           f'<path d="{ring}" fill="none" stroke="{MINT}" stroke-opacity=".5" stroke-width="3" pathLength="1" stroke-dasharray="1" '
           f'style="animation:cdLinie 4s linear .3s both"/></svg>')
    lauf = (f'<div style="position:absolute;left:0;top:0;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;background:{MINT};'
            f'box-shadow:0 0 18px {MINT};offset-path:path(\'{ring}\');offset-rotate:0deg;opacity:0;animation:cdFluss 4s linear 4.6s infinite"></div>')
    mitte = (f'<div style="position:absolute;left:{cx - 260}px;top:{cy - 90}px;width:520px;height:180px;display:flex;flex-direction:column;'
             f'align-items:center;justify-content:center;gap:12px;text-align:center;{rein(4.4)}">'
             f'{csvg(56, 8)}<div style="font-size:36px;font-weight:700;line-height:1.15">Lernt <span style="color:{MINT}">Beitrag für Beitrag.</span></div></div>')
    return buehne(svg + lauf + karten + mitte)


SZENEN = [
    ("Chat-Demo · Eingabe", 1, f"Du gibst {m('deinen Gedanken')} ein.", szene_eingabe,
     "Du chattest. Du gibst deinen Gedanken ein, so wie du eine Nachricht schreibst. Zum Beispiel: ein Kundengespräch von heute."),
    ("Chat-Demo · Wissen", 2, f"Das System holt sich, {m('was es braucht.')}", szene_wissen,
     "Jetzt verbindet sich die KI anhand deines Prompts mit allem, was sie braucht: Fakten, Fotos, Informationen. "
     "Dazu kommen die Skills, zum Beispiel deine Stimme, und die Konnektoren zu deinen Daten. Alles fließt zusammen."),
    ("Chat-Demo · Formate", 3, f"Es schlägt dir {m('drei Formate')} vor.", szene_formate,
     "Dann schlägt dir das System drei passende Formate vor. Noch nicht geschrieben, nur zur Auswahl: "
     "eine Kundenstory, eine Fokus-Pain-Situation oder eine Umfrage. Du klickst auf eins."),
    ("Chat-Demo · Hooks", 4, f"Dann {m('drei Hooks.')} Du wählst.", szene_hooks,
     "Als Nächstes kommen drei passende Hooks. Wieder ein Klick auf den passenden Hook, und der Beitrag wird geschrieben."),
    ("Chat-Demo · LinkedIn", 5, f"Ein Klick. {m('Der Beitrag steht.')}", szene_linkedin,
     "Dann öffnest du LinkedIn, und der Text kommt eins zu eins hinein. Kopieren, einfügen, fertig."),
    ("Chat-Demo · Abschicken", 6, f"Du schaust drüber. {m('Und schickst ab.')}", szene_abschicken,
     "Du schaust drüber, machst ein, zwei Anpassungen und schickst das Ganze ab. Du entscheidest, du schickst ab."),
    ("Chat-Demo · Lernen", 7, f"Dein System {m('lernt mit.')}", szene_lernen,
     "Danach lädt dein Content-System die Daten neu ein, erkennt deine Anpassungen, holt sich das Engagement der letzten Tage "
     "und lernt so Beitrag für Beitrag."),
]


def folien():
    """Liefert (label, notiz, inner) für alle sieben Szenen."""
    return [(label, notiz, kopf(nr, ueberschrift) + bau()) for label, nr, ueberschrift, bau, notiz in SZENEN]
