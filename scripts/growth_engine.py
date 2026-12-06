#!/usr/bin/env python3
"""
SingVoz - Motor de mejora y crecimiento diario.

Cada dia, sin ayuda:
  1. Guarda cada cancion nueva en un archivo historico (la web nunca pierde
     contenido aunque el catalogo del dia rote).
  2. Crea una pagina propia para cada cancion (canciones/<id>.html) con su
     letra, ficha y boton para cantarla: mas paginas = mas visitas desde
     Google y Bing.
  3. Crea el indice de canciones (canciones/index.html).
  4. Rehace el mapa del sitio (sitemap.xml) con todas las paginas.
  5. Elige la cancion del dia y el consejo del dia que se ven en portada.
  6. Anota lo mejorado en data/growth.json (lo ves en tu panel).
Solo libreria estandar.
"""

import datetime as dt
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = (os.environ.get("SITE_URL") or "https://singvoz.com/").rstrip("/") + "/"
TODAY = dt.datetime.now(dt.timezone.utc).date()
E = html.escape

TIPS = [
    ("Bebe agua templada antes de cantar: tus cuerdas vocales lo agradecen.", "Drink warm water before singing: your vocal cords will thank you."),
    ("Calienta 5 minutos con escalas suaves antes de grabar.", "Warm up for 5 minutes with gentle scales before recording."),
    ("Respira con el abdomen, no con los hombros: tendrás más aire y control.", "Breathe from your belly, not your shoulders: more air and control."),
    ("Graba con auriculares para que la base no se cuele en tu voz.", "Record with headphones so the beat doesn't leak into your voice."),
    ("Ponte a un palmo del micrófono: ni muy cerca ni muy lejos.", "Stay a hand's width from the mic: not too close, not too far."),
    ("Busca una habitación con cortinas o ropa: suena más limpio que el baño.", "Pick a room with curtains or clothes: it sounds cleaner than a bathroom."),
    ("Usa el escáner cada semana y mira cómo sube tu puntuación.", "Use the scanner every week and watch your score grow."),
    ("Si una canción te queda alta, usa el control de tono del estudio.", "If a song is too high, use the studio key control."),
    ("Canta sonriendo en las partes alegres: se nota en la voz.", "Smile while singing the happy parts: you can hear it."),
    ("Haz tres tomas y quédate con la mejor: así trabajan los profesionales.", "Do three takes and keep the best: that's how pros work."),
    ("Sube tu vídeo vertical a TikTok, Reels y Shorts el mismo día.", "Post your vertical video to TikTok, Reels and Shorts on the same day."),
    ("Descansa la voz un día a la semana: crece más fuerte.", "Rest your voice one day a week: it grows stronger."),
    ("Articula bien las consonantes: la letra se entiende mejor.", "Articulate consonants clearly: lyrics come through better."),
    ("Escucha la canción dos veces antes de cantarla.", "Listen to the song twice before singing it."),
    ("Evita lácteos justo antes de grabar: dejan la voz pastosa.", "Avoid dairy right before recording: it makes your voice thick."),
    ("Mantén la espalda recta y los pies firmes al cantar.", "Keep your back straight and feet planted when you sing."),
    ("El autoafinado suave suena más natural que el fuerte.", "Gentle autotune sounds more natural than strong autotune."),
    ("Marca las canciones que te gustan con el corazón ♡ y tenlas siempre a mano.", "Mark the songs you love with the heart ♡ and keep them close."),
    ("Practica las notas largas: sostener 8 segundos sin temblar es una meta genial.", "Practise long notes: holding 8 seconds steady is a great goal."),
    ("Comparte tu tarjeta ADN vocal: tus amigos querrán saber la suya.", "Share your vocal DNA card: your friends will want theirs too."),
    ("Canta un poco más suave en los graves y abre la boca en los agudos.", "Sing a bit softer on low notes and open your mouth on high ones."),
    ("Un humidificador en tu cuarto cuida tu voz en invierno.", "A humidifier in your room protects your voice in winter."),
    ("Graba por la mañana o a media tarde: la voz está despierta y fresca.", "Record mid-morning or afternoon: your voice is awake and fresh."),
    ("Prueba géneros distintos: descubrirás registros nuevos de tu voz.", "Try different genres: you'll discover new sides of your voice."),
    ("Con PRO descargas sin marca de agua y guardas hasta 50 creaciones.", "With PRO you download without watermark and keep up to 50 creations."),
    ("Escucha tu grabación al día siguiente: oirás detalles nuevos.", "Listen to your recording the next day: you'll hear new details."),
    ("Vocaliza con la «u» y la «i» para calentar los agudos.", "Vocalise on 'oo' and 'ee' to warm up high notes."),
    ("Menciona a SingVoz al publicar: así más gente descubre tu voz.", "Tag SingVoz when you post: more people discover your voice."),
    ("No fuerces si te duele la garganta: hoy toca escuchar y aprender.", "Don't push if your throat hurts: today is for listening and learning."),
    ("Canta con emoción: la técnica se aprende, la emoción engancha.", "Sing with feeling: technique is learned, emotion hooks people."),
]

LOGO_SVG = ('<svg viewBox="0 0 64 64" width="34" height="34" aria-hidden="true">'
            '<defs><linearGradient id="sg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff2e7e"/><stop offset=".5" stop-color="#a855f7"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs><rect width="64" height="64" rx="15" fill="#0b0e14"/><rect x="24" y="11" width="16" height="26" rx="8" fill="url(#sg)"/><g stroke="#0b0e14" stroke-width="2" stroke-linecap="round" opacity=".55"><path d="M27 19h10M27 24h10M27 29h10"/></g><path d="M17 29c0 9 6.7 15 15 15s15-6 15-15" fill="none" stroke="#e8edf5" stroke-width="3.2" stroke-linecap="round"/><path d="M32 44v8M25 53h14" stroke="#e8edf5" stroke-width="3.2" stroke-linecap="round"/><path d="M10 24c-2 4-2 8 0 12M54 24c2 4 2 8 0 12" fill="none" stroke="url(#sg)" stroke-width="3" stroke-linecap="round"/><path d="M5 20c-3.5 6-3.5 14 0 20M59 20c3.5 6 3.5 14 0 20" fill="none" stroke="url(#sg)" stroke-width="2.4" stroke-linecap="round" opacity=".55"/></svg>')

CSS = """*{box-sizing:border-box;margin:0;padding:0}body{background:#07080b;color:#e8edf5;font:16px/1.6 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
a{color:#22d3ee;text-decoration:none}header{position:sticky;top:0;z-index:5;background:rgba(7,8,11,.92);backdrop-filter:blur(10px);border-bottom:1px solid #222a36}
.bar{padding:0 4vw;height:64px;display:flex;align-items:center;gap:12px}.brand{display:flex;align-items:center;gap:10px;font-weight:800;color:#fff;font-size:18px}
.bar .sp{flex:1}.btn{display:inline-flex;align-items:center;gap:8px;padding:12px 20px;border-radius:999px;font-weight:700;border:1px solid #2d3746;color:#fff}
.btn.p{background:linear-gradient(135deg,#ff2e7e,#a855f7 50%,#22d3ee);border:0}main{padding:48px 4vw 80px}
.grid{display:grid;grid-template-columns:1.2fr .8fr;gap:28px}@media(max-width:860px){.grid{grid-template-columns:1fr}}
.card{background:#0e1117;border:1px solid #222a36;border-radius:20px;padding:28px}h1{font-size:clamp(32px,5vw,56px);line-height:1.1;margin:8px 0 14px}
.grad{background:linear-gradient(135deg,#ff2e7e,#a855f7 50%,#22d3ee);-webkit-background-clip:text;background-clip:text;color:transparent}
.tag{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#ff2e7e}.muted{color:#9aa4b2}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:12px;margin:22px 0}.facts div{background:#141922;border:1px solid #222a36;border-radius:14px;padding:14px}
.facts small{display:block;color:#9aa4b2;font-size:12px}.facts b{font-size:20px}.lyr p{font-size:18px;margin:4px 0}.lyr .pt{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#22d3ee;margin:18px 0 6px}.cta{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0}
h2{font-size:22px;margin:0 0 12px}.list{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.list a{display:block;background:#0e1117;border:1px solid #222a36;border-radius:16px;padding:18px;color:#e8edf5}.list a:hover{border-color:#ff2e7e}
.list small{color:#9aa4b2}footer{border-top:1px solid #222a36;padding:28px 4vw;color:#9aa4b2;font-size:14px;display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between}"""


def page(title, desc, canon, body, ld=None):
    ld_tag = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    return f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}og-image.png"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../favicon.svg"><link rel="apple-touch-icon" href="../logo.png"><meta name="theme-color" content="#07080b">
<style>{CSS}</style>{ld_tag}</head><body>
<header><div class="bar"><a class="brand" href="../">{LOGO_SVG}<span>Talento <span class="grad">Vocal</span></span></a><span class="sp"></span>
<a class="btn" href="./">Canciones</a><a class="btn p" href="../#scanner">🎙️ Escanear mi voz</a></div></header>
<main>{body}</main>
<footer><span>© {TODAY.year} Community16 LLC · SingVoz</span><span><a href="../legal.html">Aviso legal y privacidad</a> · <a href="../#planes">Planes</a></span></footer>
</body></html>
"""


PARTS = {"es": {"v1": "Estrofa 1", "ch": "Estribillo", "v2": "Estrofa 2", "br": "Puente"},
         "en": {"v1": "Verse 1", "ch": "Chorus", "v2": "Verse 2", "br": "Bridge"}}
ORDER = ["v1", "ch", "v2", "ch", "br", "ch"]


def sheet_html(s, lang):
    sh = {x["p"]: x for x in s.get("sheet", [])}
    if not sh:
        return "".join(f"<p>{E(x)}</p>" for x in s["lyrics"][lang])
    out = []
    for p in ORDER:
        out.append(f'<h3 class="pt">{PARTS[lang][p]}</h3>' + "".join(f"<p>{E(x)}</p>" for x in sh[p][lang]))
    return "".join(out)


def song_page(s, live_ids, others):
    t_es, t_en = s["title"]["es"], s["title"]["en"]
    g_es = s.get("genre_name", {}).get("es", "")
    mode = "menor" if s.get("mode") == "minor" else "mayor"
    can = s["id"] in live_ids
    sing = (f'<a class="btn p" href="../?song={E(s["id"])}#studio">🎤 Cantar esta canción gratis</a>' if can
            else '<a class="btn p" href="../#songs">🎤 Canta las canciones de hoy</a>')
    lyr_es, lyr_en = sheet_html(s, "es"), sheet_html(s, "en")
    more = "".join(f'<a href="{E(o["id"])}.html"><b>{E(o["title"]["es"])}</b><br><small>{E(o.get("genre_name", {}).get("es", ""))} · {o["bpm"]} BPM</small></a>' for o in others)
    canon = f"{SITE}canciones/{s['id']}.html"
    desc = f"«{t_es}» ({t_en}): canción original con letra completa de {g_es.lower()} a {s['bpm']} BPM en {s.get('key', '')} {mode}. Canta sobre ella gratis, afina tu voz y descarga tu vídeo para TikTok, Reels y Shorts."
    body = f"""<div class="grid"><div class="card"><span class="tag">Canción original · {E(g_es)}</span>
<h1>{E(t_es)} <span class="grad">· {E(t_en)}</span></h1><p class="muted">{E(desc)}</p>
<div class="facts"><div><small>Género</small><b>{E(g_es)}</b></div><div><small>Tempo</small><b>{s['bpm']} BPM</b></div>
<div><small>Tonalidad</small><b>{E(s.get('key', ''))} {mode}</b></div><div><small>Publicada</small><b>{E(s['date'])}</b></div></div>
<div class="cta">{sing}<a class="btn" href="../#scanner">Descubre tu tipo de voz</a></div>
<p class="muted" style="font-size:14px">{E(s['license']['es'])}</p></div>
<div class="card lyr"><h2>Letra</h2>{lyr_es}<h2 style="margin-top:22px">Lyrics (English)</h2>{lyr_en}</div></div>
<h2 style="margin:40px 0 14px">Más canciones originales</h2><div class="list">{more}</div>"""
    ld = {"@context": "https://schema.org", "@type": "MusicComposition", "name": t_es, "alternateName": t_en,
          "genre": g_es, "datePublished": s["date"], "inLanguage": ["es", "en"], "url": canon,
          "composer": {"@type": "Organization", "name": "Community16 LLC", "logo": SITE + "logo.png"},
          "lyrics": {"@type": "CreativeWork", "text": " / ".join(l for x in s.get("sheet", [{"es": s["lyrics"]["es"]}]) for l in x["es"])}}
    return page(f"{t_es} · Canción original para cantar | SingVoz", desc, canon, body, ld)


def main():
    dpath = os.path.join(ROOT, "data")
    with open(os.path.join(dpath, "generated_songs.json"), encoding="utf-8") as f:
        live = json.load(f).get("songs", [])
    live_ids = {s["id"] for s in live}

    ap = os.path.join(dpath, "song_archive.json")
    try:
        with open(ap, encoding="utf-8") as f:
            archive = json.load(f)
    except Exception:  # noqa: BLE001
        archive = {"songs": []}
    keep = ("id", "date", "title", "genre", "genre_name", "bpm", "key", "mode", "theme", "lyrics", "sheet", "license")
    known = {s["id"] for s in archive["songs"]}
    added = [{k: s[k] for k in keep if k in s} for s in live if s["id"] not in known]
    fresh = {s["id"]: {k: s[k] for k in keep if k in s} for s in live}
    archive["songs"] = [fresh.get(s["id"], s) for s in archive["songs"]]  # al dia (letra completa)
    archive["songs"] = sorted(archive["songs"] + added, key=lambda s: (s["date"], s["id"]), reverse=True)
    archive["total"] = len(archive["songs"])
    with open(ap, "w", encoding="utf-8") as f:
        json.dump(archive, f, ensure_ascii=False, indent=1)

    out = os.path.join(ROOT, "canciones")
    os.makedirs(out, exist_ok=True)
    lib = []
    libdir = os.path.join(dpath, "library")
    if os.path.isdir(libdir):
        for fn in sorted(os.listdir(libdir)):
            if fn.startswith("page-"):
                with open(os.path.join(libdir, fn), encoding="utf-8") as f:
                    lib += json.load(f).get("songs", [])
    live_ids |= {s["id"] for s in lib}  # la biblioteca tambien se puede cantar
    allsongs = archive["songs"] + lib
    for i, s in enumerate(allsongs):
        others = [o for o in (allsongs[max(0, i - 3):i] + allsongs[i + 1:i + 4]) if o["id"] != s["id"]][:6]
        with open(os.path.join(out, f"{s['id']}.html"), "w", encoding="utf-8") as f:
            f.write(song_page(s, live_ids, others))

    cards = "".join(f'<a href="{E(s["id"])}.html"><b>{E(s["title"]["es"])}</b> · <span class="muted">{E(s["title"]["en"])}</span><br>'
                    f'<small>{E(s.get("genre_name", {}).get("es", ""))} · {s["bpm"]} BPM · {E(s["date"])}</small></a>' for s in allsongs)
    body = (f'<span class="tag">Catálogo</span><h1>Canciones originales <span class="grad">para cantar</span></h1>'
            f'<p class="muted" style="max-width:820px">{len(allsongs)} canciones originales con letra completa, nuevas cada día. '
            f'Elige una, canta sobre ella gratis, afina tu voz y descarga tu vídeo para redes.</p>'
            f'<div class="cta"><a class="btn p" href="../#songs">🎤 Cantar las de hoy</a></div><div class="list">{cards}</div>')
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page("Canciones originales para cantar gratis | SingVoz",
                     f"Catálogo de {len(allsongs)} canciones originales para cantar, afinar tu voz y crear vídeos para TikTok, Reels y Shorts.",
                     SITE + "canciones/", body))

    urls = [(SITE, "daily", "1.0", TODAY.isoformat()), (SITE + "canciones/", "daily", "0.9", TODAY.isoformat()),
            (SITE + "legal.html", "monthly", "0.3", None)]
    urls += [(f"{SITE}canciones/{s['id']}.html", "weekly", "0.7", s["date"]) for s in allsongs]
    try:
        with open(os.path.join(dpath, "guides.json"), encoding="utf-8") as f:
            urls += [(SITE + g, "monthly", "0.8", None) for g in json.load(f).get("pages", [])]
    except Exception:  # noqa: BLE001
        pass
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, cf, pr, lm in urls:
        sm.append(f"  <url><loc>{u}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + f"<changefreq>{cf}</changefreq><priority>{pr}</priority></url>")
    sm.append("</urlset>")
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm) + "\n")

    gp = os.path.join(dpath, "growth.json")
    try:
        with open(gp, encoding="utf-8") as f:
            growth = json.load(f)
    except Exception:  # noqa: BLE001
        growth = {}
    tip = TIPS[TODAY.toordinal() % len(TIPS)]
    featured = live[0] if live else None
    log = growth.get("log", [])
    if not log or log[0].get("date") != TODAY.isoformat():
        log.insert(0, {"date": TODAY.isoformat(), "new_pages": len(added), "pages": len(allsongs) + 1, "sitemap": len(urls)})
    else:
        log[0].update({"new_pages": log[0].get("new_pages", 0) + len(added), "pages": len(allsongs) + 1, "sitemap": len(urls)})
    growth = {"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "tip": {"es": tip[0], "en": tip[1]},
              "featured": {"id": featured["id"], "title": featured["title"]} if featured else None,
              "pages": len(allsongs) + 1, "sitemap_urls": len(urls), "log": log[:60]}
    with open(gp, "w", encoding="utf-8") as f:
        json.dump(growth, f, ensure_ascii=False, indent=1)
    print(f"Canciones en archivo: {len(allsongs)} (+{len(added)}) · páginas: {len(allsongs) + 1} · sitemap: {len(urls)}")


if __name__ == "__main__":
    main()
