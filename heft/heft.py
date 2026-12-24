"""Baut das Heft (HTML für den PDF-Druck) aus den geprüften Karten.

Aufruf: python3 heft.py <cards_out.json> <template.html> <ausgabe.html>
cards_out.json ist cards.json plus geprüfte Seitenzahlen (page, pdfpage).
"""
import html, json, math, re, sys

cards_path, tpl_path, out_path = sys.argv[1:4]
CARDS = json.load(open(cards_path))
tpl = open(tpl_path).read()
ICONS = json.loads(re.search(r"const ICONS = (\{.*?\});\n", tpl).group(1))
CATS = {k: (n, bg) for k, n, bg in re.findall(r'(\w+):\s*\{name:"([^"]+)",\s*bg:"(#[0-9a-f]+)"\}', tpl)}

PDF = "https://www.afd.de/wp-content/uploads/2025/02/AfD_Bundestagswahlprogramm2025_web.pdf"
SITE = "die-alternative-erklaert.de"
esc = lambda s: html.escape(s, quote=False)


PB = '<span class="pb"></span>'
PP = "</p><p>"
srcs = lambda d: ('<span class="nsrc">Quelle: ' + ' · '.join(esc(s[0]) + ': ' + esc(s[1].split('://',1)[1].split('#')[0].rstrip('/')).replace('/','/<wbr>') for s in d['sources']) + '</span>') if d.get('sources') else ''
def icon(n, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">{ICONS[n]}</svg>'


def marked(d, q):
    h = esc(q)
    for m in d.get("marks", []):
        em = esc(m)
        i = h.find(em)
        if i > -1:
            h = h[:i] + "<mark>" + em + "</mark>" + h[i + len(em):]
    return h


FLIP = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 12a8 8 0 1 1-2.3-5.6"/><path d="M20 4v5h-5"/></svg>'


def foot(n):
    return f'<div class="foot"><a href="https://{SITE}">{SITE}</a><span>{n}</span></div>'


# ---------- Titelseite: Plakat mit umgeknickter Ecke ----------
W, H = 210.0, 297.0
A, B = (W, 118.0), (52.0, H)          # Knickpunkte rechts und unten
C = (W, H)                             # Ecke, die umgeknickt wird
dx, dy = B[0] - A[0], B[1] - A[1]
t = ((C[0] - A[0]) * dx + (C[1] - A[1]) * dy) / (dx * dx + dy * dy)
P = (A[0] + t * dx, A[1] + t * dy)
C2 = (2 * P[0] - C[0], 2 * P[1] - C[1])  # gespiegelte Ecke
pts = lambda *ps: " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)

cover = f'''
<section class="pg cover">
  <div class="under">
    <small>Was wirklich drinsteht:</small>
    <span><mark>„Remigration“</mark></span>
    <span>Strafen <mark>ab 12 Jahren</mark></span>
    <span>Zurück zur <mark>eigenen Währung</mark></span>
    <span>Raus aus dem <mark>Klimaabkommen</mark></span>
    <span><mark>Kinderrechte</mark> nicht ins Grundgesetz</span>
  </div>
  <svg class="paper" viewBox="0 0 {W:.0f} {H:.0f}" preserveAspectRatio="none">
    <defs>
      <linearGradient id="fl" x1="{C2[0]:.1f}" y1="{C2[1]:.1f}" x2="{P[0]:.1f}" y2="{P[1]:.1f}" gradientUnits="userSpaceOnUse">
        <stop offset="0" stop-color="#e9f6fd"/><stop offset=".55" stop-color="#bfe3f6"/><stop offset="1" stop-color="#8fcdee"/>
      </linearGradient>
      <filter id="sh" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="2" dy="-2" stdDeviation="3" flood-opacity=".28"/></filter>
    </defs>
    <polygon points="{pts((0,0),(W,0),A,B,(0,H))}" fill="#009ee0"/>
    <polygon points="{pts(A,B,C2)}" fill="url(#fl)" filter="url(#sh)"/>
  </svg>
  <div class="cv">
    <span class="tag">Bundestagswahl 2025 · Heft zum Nachlesen</span>
    <h1>Was will<br>die AfD<br>wirklich?</h1>
    <p class="sub">Das Wahlprogramm einfach erklärt.<br>{len(CARDS)} Forderungen – und daneben<br>der Originaltext, Wort für Wort.</p>
  </div>
</section>'''

# ---------- Seite 2: So liest du dieses Heft ----------
how = f'''
<section class="pg how">
  <span class="kicker">So liest du dieses Heft</span>
  <h2 class="big">Eine Seite,<br>eine Forderung.</h2>
  <p class="lead">Die AfD hat ihre Pläne auf 177 Seiten in schwieriger Sprache aufgeschrieben. Wir haben sie in eigenen Worten erklärt: Was will die Partei, und was hieße das für dich? Damit niemand sagt, das sei erfunden, steht auf jeder Seite auch das Original – mit Seitenzahl.</p>
  <div class="steps">
    <div class="step"><b>1</b><div class="demo d1"><h5>Was will die AfD?</h5><p>Die Forderung in einfachen Worten.</p></div><p>Erst lesen, worum es geht.</p></div>
    <div class="step"><b>2</b><div class="demo d2"><h5>Was heißt das für dich? <span class="tag">Unsere Einschätzung</span></h5><p>Was sich für dich, deine Familie oder Freunde ändern würde.</p></div><p>Dann überlegen, wen es trifft.</p></div>
    <div class="step"><b>3</b><div class="demo d3"><h5>So steht’s im Programm · S. 101</h5><p>„… heißt <mark>Remigration</mark> …“</p></div><p>Zum Schluss selbst prüfen: Das steht wirklich so drin.</p></div>
  </div>
  <div class="legend"><h5>Zeichenerklärung</h5>
    <div class="lg"><span class="sym"><span class="mk">Wort</span></span><span class="eq">=</span><p>Die wichtigsten Wörter im Originaltext haben wir <b>gelb markiert</b>.</p></div>
    <div class="lg"><span class="sym"><span class="gp">[…]</span></span><span class="eq">=</span><p>Hier haben wir das Zitat <b>gekürzt</b>.</p></div>
  </div>
  {foot(2)}
</section>'''

# ---------- Inhalt ----------
order = list(dict.fromkeys(d["cat"] for d in CARDS))  # Reihenfolge der Kartenseiten
first_card_page = 4
groups = []
for k in order:
    items = [(i, d) for i, d in enumerate(CARDS) if d["cat"] == k]
    if items:
        groups.append((k, items))
toc_groups = []
for k, items in groups:
    name, bg = CATS[k]
    rows = "".join(
        f'<a class="row" href="#k{i}"><span>{esc(d["title"])}</span><i>{first_card_page + i}</i></a>' for i, d in items)
    toc_groups.append(f'<div class="tg"><h6><span class="dot" style="background:{bg}"></span>{esc(name)}</h6>{rows}</div>')
half = math.ceil(len(toc_groups) / 2)
# Spalten nach Anzahl Zeilen ausbalancieren
sizes = [len(items) + 1.6 for _, items in groups]
best, acc = 0, 0
for j, s in enumerate(sizes):
    acc += s
    if acc >= sum(sizes) / 2:
        best = j + 1
        break
toc = f'''
<section class="pg toc">
  <span class="kicker">Inhalt</span>
  <h2 class="big toc-h">{len(CARDS)} Forderungen in {len(groups)} Themen.</h2>
  <div class="cols"><div>{"".join(toc_groups[:best])}</div><div>{"".join(toc_groups[best:])}</div></div>
  {foot(3)}
</section>'''

# ---------- Kartenseiten ----------
pages = []
for i, d in enumerate(CARDS):
    name, bg = CATS[d["cat"]]
    sp = "S. " + ", ".join(map(str, d["page"]))
    quote = "".join(f'<p>„{marked(d, q)}“ <span class="qp">S. {s}</span></p>' for q, s in zip(d["quote"], d["qpage"]))
    note = f'<div class="note"><b>Hintergrund:</b> {esc(d["note"]).replace(chr(10)*2, PB)}{srcs(d)}</div>' if d.get("note") else ""
    n = first_card_page + i
    size = len(d["simple"]) + len(d["you"]) + len(" ".join(d["quote"])) + len(d.get("note", ""))
    size += int(0.6 * sum(len(s[0]) + len(s[1]) for s in d.get("sources", [])))
    long = " long xlong xxlong" if size > 1650 else " long xlong" if size > 1400 else " long" if size > 1050 else ""
    pages.append(f'''
<section class="pg card{long}" id="k{i}" style="--bg:{bg}">
  <div class="panel">
    <div class="ptop"><span class="pill">{esc(name)}</span><span class="num">{i + 1:02d} / {len(CARDS)}</span></div>
    {icon(d["icon"])}
    <h2>{esc(d["title"])}</h2>
  </div>
  <div class="two">
    <div class="box simple"><h5>Was will die AfD? <span class="tag">In unseren Worten</span></h5><p>{esc(d["simple"]).replace(chr(10)*2, PP)}</p></div>
    <div class="box you"><h5>Was heißt das für dich? <span class="tag">Unsere Einschätzung</span></h5><p>{esc(d["you"]).replace(chr(10)*2, PP)}</p></div>
  </div>
  <div class="back">
    <div class="btop"><span class="flip">So steht’s im Programm</span><span class="pill grey">{sp}</span></div>
    <div class="quote">{quote}</div>
    {note}
    <div class="src"><span>Wörtlich zitiert, Hervorhebungen von uns. Quelle: Alternative für Deutschland (AfD), Programm für die Wahl zum 21. Deutschen Bundestag, beschlossen am 11./12.01.2025 in Riesa, Herausgeber: AfD-Bundesverband. <a href="{PDF}#page={d["pdfpage"]}">Zum Original auf afd.de</a></span></div>
  </div>
  {foot(n)}
</section>''')

# ---------- Schlussseite ----------
last_n = first_card_page + len(CARDS)
BPB = "https://www.bpb.de/themen/parteien/wer-steht-zur-wahl/bundestagswahl-2025/558919/alternative-fuer-deutschland/"
url = lambda u: esc(u.split("://", 1)[1].rstrip("/")).replace("/", "/<wbr>")
info = f'''
<section class="pg info">
  <span class="kicker">Über dieses Heft</span>
  <h2 class="big">Woher kommt<br>das alles?</h2>
  <div class="ibox"><h4>Steht das wirklich so drin?</h4><p>Ja. Jedes Zitat ist <b>wörtlich</b> aus dem „Programm der Alternative für Deutschland für die Wahl zum 21. Deutschen Bundestag“. Die AfD hat es am 11. und 12. Januar 2025 in Riesa beschlossen. Bei jedem Zitat steht die Seitenzahl im Original.</p></div>
  <div class="ibox"><h4>Was ist von uns?</h4><p>Die einfache Erklärung und „Was heißt das für dich?“ sind unsere Zusammenfassung und Einordnung. Sie zeigen, was die Forderungen für einzelne Menschen in Deutschland bedeuten würden, wenn sie umgesetzt werden. Jede zitierte Stelle steht einzeln in Anführungszeichen, mit eigener Seitenzahl. Wo wir eine Stelle gekürzt haben, steht […].</p></div>
  <div class="ibox"><h4>Selbst nachlesen</h4>
    <div class="lnk"><span>Das ganze Wahlprogramm (PDF, afd.de)</span><a href="{PDF}">{url(PDF)}</a></div>
    <div class="lnk"><span>Die AfD erklärt von der Bundeszentrale für politische Bildung</span><a href="{BPB}">{url(BPB)}</a></div>
    <div class="lnk"><span>Alle Karten online</span><a href="https://{SITE}">{esc(SITE)}</a></div>
  </div>
  <div class="ibox legal"><h4>Rechtlicher Hinweis</h4><p>Dieses Heft ist ein unabhängiges, politisch-kritisches Informationsangebot und steht in keiner Verbindung zur Alternative für Deutschland (AfD).</p><p>Die Originalzitate dienen als Beleg und der inhaltlichen Auseinandersetzung mit dem Bundestagswahlprogramm 2025 im Sinne des § 51 UrhG. Auslassungen sind mit […] gekennzeichnet. Hervorhebungen stammen von uns.</p><p>Die vereinfachten Erklärungen und Einschätzungen sind unsere eigenen Darstellungen und Bewertungen. Prognosen beschreiben mögliche Folgen, wenn eine Forderung umgesetzt würde. Sie sagen nicht, dass etwas sicher eintritt.</p><p>Zum Nachprüfen steht bei jedem Zitat die Fundstelle im Originalprogramm. Stand der Texte: Dezember 2026.</p></div>
  <p class="small">Dieses Heft ist eine kritische Einordnung und kein Angebot der AfD. Weitergeben und Ausdrucken ausdrücklich erwünscht.</p>
  <p class="small">Verantwortlich: Marie-Lilien Carla Helen Funk, c/o Online-Impressum 14457, Europaring 90, 53757 Sankt Augustin · <a href="mailto:die-alternative-erklaert@mail.online-impressum.de" style="color:inherit">die-alternative-erklaert@mail.online-impressum.de</a></p>
  {foot(last_n)}
</section>'''

end = f'''
<section class="pg end">
  <span class="kicker ex">Optional · Übung mit Kindern und Jugendlichen</span>
  <h2 class="big">Und jetzt?</h2>
  <p class="intro">Du möchtest das Heft mit Kindern oder Jugendlichen besprechen – in der Familie, im Jugendtreff oder in der Schule? Diese vier Fragen eignen sich als Einstieg ins Gespräch.</p>
  <div class="qs">
    <div class="q"><b>1</b><p>Welche Forderung hat dich am meisten überrascht? Warum?</p></div>
    <div class="q"><b>2</b><p>Sucht euch eine Seite aus: Wen in eurer Klasse, Familie oder Nachbarschaft würde diese Forderung betreffen?</p></div>
    <div class="q"><b>3</b><p>Lest das Zitat laut vor. Hättet ihr es ohne die Erklärung genauso verstanden?</p></div>
    <div class="q"><b>4</b><p>Vergleicht eine Forderung mit dem, was eine andere Partei zum selben Thema schreibt.</p></div>
  </div>
  {foot(last_n + 1)}
</section>'''

CSS = r'''
@page{size:A4;margin:0}
*{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}
:root{--ink:#111;--muted:#7a7a7a;--soft:#f3f3f3;--afd:#009ee0;--marker:#ffe94a;
  --sans:"Helvetica Neue","Inter",Helvetica,Arial,sans-serif}
html,body{margin:0;background:#888}
body{font-family:var(--sans);color:var(--ink);-webkit-font-smoothing:antialiased}
a{color:inherit}
mark{background:var(--marker);color:#111;padding:0 .12em;border-radius:1mm;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.pg{width:210mm;height:297mm;position:relative;overflow:hidden;background:#fff;break-after:page;page-break-after:always;padding:16mm 16mm 0}
@media screen{.pg{margin:0 auto 8mm}}
.foot{position:absolute;left:16mm;right:16mm;bottom:9mm;display:flex;justify-content:space-between;font-size:8pt;color:var(--muted);font-weight:500}
.foot a{text-decoration:none}
.kicker{display:inline-block;font-size:9pt;font-weight:500;background:#e4e4e4;border-radius:99px;padding:1.2mm 3.4mm}
h2.big{font-size:40pt;line-height:.98;letter-spacing:-.05em;font-weight:600;margin:6mm 0 7mm}
.pill{font-size:8.5pt;font-weight:500;border-radius:99px;padding:1mm 3mm;white-space:nowrap;background:rgba(255,255,255,.55)}
.pill.grey{background:#e4e4e4}

/* Titel */
.cover{padding:0;background:#111}
.cover .paper{position:absolute;inset:0;width:100%;height:100%}
.cover .under{position:absolute;right:14mm;bottom:15mm;color:#fff;display:flex;flex-direction:column;align-items:flex-end;gap:3mm;text-align:right}
.cover .under small{font-size:10.5pt;color:#9a9a9a;margin-bottom:1mm}
.cover .under span{font-size:19pt;font-weight:600;letter-spacing:-.03em;line-height:1.05;white-space:nowrap}
.cover .under mark{padding:0 .18em}
.cover .cv{position:absolute;left:16mm;top:16mm;right:16mm;color:#fff}
.cover .tag{display:inline-block;font-size:10pt;font-weight:500;background:rgba(255,255,255,.22);border-radius:99px;padding:1.4mm 4mm}
.cover h1{font-size:68pt;line-height:.93;letter-spacing:-.055em;font-weight:600;margin:12mm 0 8mm}
.cover .sub{font-size:13pt;line-height:1.4;max-width:120mm;margin:0;font-weight:500}

/* So liest du */
.lead{font-size:12pt;line-height:1.5;color:#333;max-width:150mm;margin:0 0 10mm}
.steps{display:grid;gap:4.5mm;margin-bottom:9mm}
.step{display:grid;grid-template-columns:9mm 100mm 1fr;gap:6mm;align-items:center}
.step>b{display:grid;place-items:center;width:9mm;height:9mm;border-radius:50%;background:var(--ink);color:#fff;font-size:11pt}
.step>p{font-size:11pt;line-height:1.4;color:#333;margin:0;font-weight:500}
.demo{border-radius:5mm;padding:4.5mm;min-height:27mm}
.demo h5{font-size:10.5pt;margin:0 0 2mm;letter-spacing:-.01em}
.demo p{font-size:10.5pt;line-height:1.4;margin:0}
.d1{background:var(--soft)}
.d2{background:#ffe38a}
.d3{background:#fff;box-shadow:inset 0 0 0 .7mm var(--afd)}
.hint{font-size:10.5pt;line-height:1.5;background:var(--soft);border-radius:5mm;padding:5mm 6mm;margin-bottom:4mm}
.hint.blue{background:#e3f4fc}
.legend{border:.35mm solid #d6d6d6;border-radius:5mm;padding:5mm 6mm 2mm;margin-bottom:4mm}
.legend h5{font-size:9pt;font-weight:600;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;margin:0 0 3.5mm}
.lg{display:grid;grid-template-columns:22mm 6mm 1fr;align-items:center;padding:2.6mm 0;border-top:.25mm solid #ececec}
.lg .sym{font-size:11pt;font-weight:600}
.lg .eq{font-size:13pt;color:var(--muted);font-weight:500}
.lg p{margin:0;font-size:10.5pt;line-height:1.4}
.legend .mk{background:var(--marker);border-radius:1mm;padding:.3mm 1.8mm}
.legend .gp{color:var(--muted);background:var(--soft);border-radius:99px;padding:.3mm 2.5mm;font-weight:500}
.hint .mk{background:var(--marker);border-radius:1mm;padding:0 1.5mm;font-weight:600}
.hint .gp{color:var(--muted);background:#fff;border-radius:99px;padding:0 2mm}

/* Inhalt */
.toc-h{font-size:26pt!important;margin:5mm 0 7mm!important}
.toc .cols{display:grid;grid-template-columns:1fr 1fr;gap:9mm}
.tg{margin-bottom:3.5mm;break-inside:avoid}
.tg h6{display:flex;align-items:center;gap:2.2mm;font-size:10.5pt;margin:0 0 1.6mm;letter-spacing:-.01em}
.dot{width:3.4mm;height:3.4mm;border-radius:50%;flex:none}
.row{display:flex;justify-content:space-between;gap:4mm;font-size:8.3pt;line-height:1.25;padding:.75mm 0;border-top:.25mm solid #e6e6e6;text-decoration:none;color:#333}
.row i{font-style:normal;font-weight:600;color:#111}

/* Kartenseite */
.card .panel{background:var(--bg);border-radius:7mm;padding:7mm 8mm 8mm;height:80mm;position:relative;display:flex;flex-direction:column;justify-content:flex-end}
.ptop{position:absolute;top:7mm;left:8mm;right:8mm;display:flex;justify-content:space-between;align-items:center}
.num{font-size:9pt;font-weight:600;letter-spacing:.02em}
.panel .ico{position:absolute;right:10mm;top:18mm;width:26mm;height:26mm}
.card h2{font-size:28pt;line-height:1.02;letter-spacing:-.045em;font-weight:600;margin:0;max-width:132mm}
.card.long .panel{height:64mm}
.card.long h2{font-size:25pt}
.card.xlong .panel{height:52mm}
.card.xlong h2{font-size:23pt}
.card.xxlong .panel{height:42mm}
.card.xxlong h2{font-size:22pt}
.card.xxlong .box p{font-size:9.8pt}
.card.xxlong .quote p{font-size:10pt}
.two{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-top:4mm}
.box{border-radius:6mm;padding:5.5mm 6mm}
.box p+p{margin-top:2mm}
.note .pb{display:block;height:1.5mm}
.note .nsrc{display:block;margin-top:2mm;font-size:7.5pt;line-height:1.4;color:#555;word-break:break-word}
.box h5{font-size:10.5pt;margin:0 0 2.2mm;letter-spacing:-.01em}
.box h5 .tag,.demo h5 .tag{display:inline-block;vertical-align:1pt;margin-left:1.5mm;font-size:7pt;font-weight:500;letter-spacing:0;background:rgba(255,255,255,.65);border-radius:99px;padding:.5mm 2.2mm}
.box p{margin:0;font-size:10.5pt;line-height:1.5}
.simple{background:var(--soft);color:#333}
.you{background:var(--bg)}
.you p{font-weight:400;color:#111}
.back{margin-top:4mm;border-radius:6mm;box-shadow:inset 0 0 0 .7mm var(--afd);padding:6mm 7mm}
.btop{display:flex;justify-content:space-between;align-items:center;margin-bottom:3.5mm}
.flip{display:inline-flex;align-items:center;gap:2mm;font-size:9.5pt;font-weight:600;color:var(--afd)}
.flip svg{width:4mm;height:4mm}
.quote{font-size:10.5pt;line-height:1.5;font-weight:400}
.quote p{margin:0 0 .5em}
.quote p+p{padding-top:.5em;border-top:.25mm solid #e6e6e6}
.quote .qp{display:inline-block;color:#555;font-size:8pt;background:var(--soft);border-radius:99px;padding:.2mm 2.2mm;white-space:nowrap}
.note{margin-top:3mm;font-size:9.5pt;line-height:1.45;background:#e3f4fc;border-radius:4mm;padding:3.5mm 4.5mm}
.src{margin-top:3mm;font-size:7pt;color:var(--muted);font-weight:400;letter-spacing:.01em}
.src a{color:inherit;text-decoration:underline}
.info .ibox{padding:5mm 7mm;margin-bottom:3mm}
.info .small{margin:4mm 0 0}
.info .ibox.legal{padding:4.5mm 7mm}
.ibox.legal p{font-size:8.5pt;line-height:1.4;margin:0 0 1.2mm}
.ibox.legal h4{font-size:11pt;margin:0 0 1.5mm}

/* Schluss */
.qs{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-bottom:8mm}
.q{background:var(--soft);border-radius:6mm;padding:5.5mm 6mm;display:flex;gap:4mm;align-items:flex-start}
.q b{flex:none;display:grid;place-items:center;width:8mm;height:8mm;border-radius:50%;background:var(--marker);font-size:10pt}
.q p{margin:0;font-size:11pt;line-height:1.45;font-weight:500}
.cols3{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}
.kicker.ex{background:var(--marker)}
.intro{font-size:12pt;line-height:1.5;max-width:150mm;margin:0 0 8mm;color:#333}
.ibox{border-radius:6mm;box-shadow:inset 0 0 0 .3mm #ddd;padding:6mm 7mm;margin-bottom:4mm}
.ibox h4{font-size:15pt;letter-spacing:-.03em;margin:0 0 2.5mm;line-height:1.1}
.ibox p{font-size:10.5pt;line-height:1.5;color:#333;margin:0}
.lnk{margin-top:3.5mm}
.lnk span{display:block;font-size:10.5pt;font-weight:600}
.lnk a{display:block;font-size:9.5pt;color:#444;text-decoration:none;margin-top:.6mm;word-break:break-word}
.end .box{background:#fff;box-shadow:inset 0 0 0 .3mm #ddd}
.end h4{font-size:13pt;letter-spacing:-.03em;margin:0 0 2.5mm;line-height:1.1}
.end .box p{font-size:9pt;line-height:1.45;color:#444;margin:0 0 2mm}
.end .box a{font-weight:600;color:#111}
.small{font-size:8.5pt;color:var(--muted);margin:7mm 0 0}
'''

doc = f'''<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<title>Was will die AfD wirklich? – Das Wahlprogramm einfach erklärt</title>
<style>{CSS}</style></head><body>
{cover}{how}{toc}{"".join(pages)}{info}{end}
</body></html>'''
open(out_path, "w").write(doc)
print("pages:", last_n + 1)
