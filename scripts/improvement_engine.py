#!/usr/bin/env python3
"""
Motor de MEJORA diaria (aparte del motor de mantenimiento).

Cada dia, sin ayuda, hace crecer la web y su promocion:
  1. Kit de redes del dia: imagenes profesionales con el logo
     (Instagram 1080x1350, historia 1080x1920 y pin de Pinterest 1000x1500)
     y textos listos en espanol e ingles con hashtags.
  2. Un pin de Pinterest para cada cancion nueva.
  3. Canal de novedades (feed.xml): Pinterest y otras plataformas lo leen
     para publicar solas cada cancion nueva.
  4. Reto de la semana para que los usuarios vuelvan.
  5. Diario de mejoras (lo ves en tu panel) y resumen semanal por correo
     los lunes.
Solo libreria estandar (convierte las imagenes con rsvg-convert si existe).
"""

import datetime as dt
import html
import json
import os
import shutil
import subprocess
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = (os.environ.get("SITE_URL") or "https://singvoz.com/").rstrip("/") + "/"
BRAND = os.environ.get("BRAND_NAME", "").strip() or "SingVoz"
OWNER = os.environ.get("OWNER_EMAIL", "").strip() or "community16jalda@gmail.com"
TODAY = dt.datetime.now(dt.timezone.utc).date()
E = html.escape
FONT = "DejaVu Sans, Liberation Sans, Arial, sans-serif"
SOCIAL = os.path.join(ROOT, "social")
KEEP_PINS = 40
INDEXNOW_KEY = "739b5d4f72ab91de8b4077b37389ebce"  # avisa a Bing (y otros buscadores) de cada pagina nueva

CHALLENGES = [
    ("Canta el estribillo de la canción de la semana y súbelo con #Reto{tag}.", "Sing the chorus of this week's song and post it with #Challenge{tag}."),
    ("Graba la canción de la semana en inglés aunque no sea tu idioma.", "Record this week's song in Spanish, even if it's not your language."),
    ("Haz el calentamiento guiado y después graba tu mejor toma.", "Do the guided warm-up and then record your best take."),
    ("Canta la canción de la semana un poco más grave que la melodía guía.", "Sing this week's song a little lower than the guide melody."),
    ("Escanea tu voz el lunes y el domingo: ¿cuánto ha subido tu puntuación?", "Scan your voice on Monday and Sunday: how much did your score grow?"),
    ("Graba la canción de la semana con el autoafinado al mínimo: voz natural.", "Record this week's song with autotune at minimum: natural voice."),
    ("Haz un dúo: graba tú la estrofa y que un amigo grabe el estribillo.", "Make a duet: you record the verse and a friend records the chorus."),
    ("Comparte tu vídeo vertical con la letra en tus historias.", "Share your vertical lyric video in your stories."),
]

LOGO = ('<defs><linearGradient id="sg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff2e7e"/><stop offset=".5" stop-color="#a855f7"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs><rect width="64" height="64" rx="15" fill="#0b0e14"/><rect x="24" y="11" width="16" height="26" rx="8" fill="url(#sg)"/><g stroke="#0b0e14" stroke-width="2" stroke-linecap="round" opacity=".55"><path d="M27 19h10M27 24h10M27 29h10"/></g><path d="M17 29c0 9 6.7 15 15 15s15-6 15-15" fill="none" stroke="#e8edf5" stroke-width="3.2" stroke-linecap="round"/><path d="M32 44v8M25 53h14" stroke="#e8edf5" stroke-width="3.2" stroke-linecap="round"/><path d="M10 24c-2 4-2 8 0 12M54 24c2 4 2 8 0 12" fill="none" stroke="url(#sg)" stroke-width="3" stroke-linecap="round"/><path d="M5 20c-3.5 6-3.5 14 0 20M59 20c3.5 6 3.5 14 0 20" fill="none" stroke="url(#sg)" stroke-width="2.4" stroke-linecap="round" opacity=".55"/>')


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:  # noqa: BLE001
        return default


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def wrap(text, n):
    out, cur = [], ""
    for w in text.split():
        if len(cur) + len(w) + 1 > n and cur:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        out.append(cur)
    return out


def chorus(s, lang):
    for part in s.get("sheet", []):
        if part.get("p") == "ch":
            return part.get(lang) or part.get("es")
    return s["lyrics"][lang]


def card_svg(s, w, h, kind):
    """Imagen de marca para redes. kind: post | story | pin."""
    title_es, title_en = s["title"]["es"], s["title"]["en"]
    lines = chorus(s, "es")[:2]
    cx = w // 2
    big = int(w * 0.085)
    y = int(h * 0.20)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
             '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1d0815"/><stop offset=".55" stop-color="#07080b"/><stop offset="1" stop-color="#03181d"/></linearGradient>'
             '<linearGradient id="tx" x1="0" x2="1"><stop offset="0" stop-color="#ff2e7e"/><stop offset=".5" stop-color="#a855f7"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs>',
             f'<rect width="{w}" height="{h}" fill="url(#bg)"/>',
             f'<circle cx="{int(w*.9)}" cy="{int(h*.08)}" r="{int(w*.35)}" fill="#ff2e7e" opacity=".08"/><circle cx="{int(w*.1)}" cy="{int(h*.92)}" r="{int(w*.33)}" fill="#22d3ee" opacity=".07"/>',
             f'<svg x="{cx - 60}" y="{int(h*.06)}" width="120" height="120" viewBox="0 0 64 64">{LOGO}</svg>',
             f'<text x="{cx}" y="{int(h*.06)+168}" text-anchor="middle" font-family="{FONT}" font-weight="bold" font-size="44" fill="url(#tx)">{E(BRAND)}</text>']
    y = int(h * 0.06) + 260
    parts.append(f'<text x="{cx}" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="bold" font-size="28" letter-spacing="6" fill="#ff2e7e">CANCIÓN DEL DÍA · SONG OF THE DAY</text>')
    y += int(big * 1.6)
    for ln in wrap(title_es, 16):
        parts.append(f'<text x="{cx}" y="{y}" text-anchor="middle" font-family="{FONT}" font-weight="bold" font-size="{big}" fill="#ffffff">{E(ln)}</text>')
        y += int(big * 1.1)
    parts.append(f'<text x="{cx}" y="{y}" text-anchor="middle" font-family="{FONT}" font-size="{int(big*.45)}" fill="#9aa4b2">{E(title_en)} · {E(s.get("genre_name", {}).get("es", ""))} · {s["bpm"]} BPM</text>')
    y += int(h * 0.09)
    for ln in lines:
        for sub in wrap(ln, 30):
            parts.append(f'<text x="{cx}" y="{y}" text-anchor="middle" font-family="{FONT}" font-style="italic" font-size="{int(big*.5)}" fill="#e8edf5">{E(sub)}</text>')
            y += int(big * 0.7)
    by = int(h * (0.84 if kind != "story" else 0.86))
    bw, bh = int(w * 0.74), 96
    parts.append(f'<rect x="{cx - bw//2}" y="{by - 66}" width="{bw}" height="{bh}" rx="48" fill="url(#tx)"/>')
    parts.append(f'<text x="{cx}" y="{by - 6}" text-anchor="middle" font-family="{FONT}" font-weight="bold" font-size="34" fill="#ffffff">Canta gratis · Sing for free</text>')
    host = SITE.split("//")[1].rstrip("/")
    parts.append(f'<text x="{cx}" y="{by + 80}" text-anchor="middle" font-family="{FONT}" font-size="28" fill="#9aa4b2">{E(host)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def render(svg_text, png_path):
    svg_path = png_path[:-4] + ".svg"
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_text)
    tool = shutil.which("rsvg-convert")
    if tool and subprocess.run([tool, svg_path, "-o", png_path], capture_output=True).returncode == 0:
        os.unlink(svg_path)
        return os.path.basename(png_path)
    return os.path.basename(svg_path)


def caption(s, lang):
    t = s["title"][lang]
    url = f"{SITE}canciones/{s['id']}.html"
    tag = BRAND.replace(" ", "")
    if lang == "es":
        return (f"🎤 Canción del día: «{t}»\n\n“{chorus(s, 'es')[0]}”\n\n"
                f"Canción original con letra completa. Cántala gratis, afina tu voz y crea tu vídeo para TikTok y Reels 👉 {url}\n\n"
                f"#{tag} #cantar #karaoke #canciones #cantante #vozenvivo #aprenderacantar #reels #tiktokmusica")
    return (f"🎤 Song of the day: “{t}”\n\n“{chorus(s, 'en')[0]}”\n\n"
            f"Original song with full lyrics. Sing it for free, tune your voice and make your TikTok & Reels video 👉 {url}\n\n"
            f"#{tag} #singing #karaoke #singer #vocals #learntosing #originalsong #reels #tiktokmusic")


def rss(items):
    now = dt.datetime.now(dt.timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>',
           f"<title>{E(BRAND)} · Canciones originales para cantar</title><link>{SITE}</link>",
           f"<description>Canciones originales nuevas cada día con letra completa para cantar, afinar tu voz y crear vídeos.</description>",
           f"<language>es</language><lastBuildDate>{now}</lastBuildDate>",
           f"<image><url>{SITE}logo.png</url><title>{E(BRAND)}</title><link>{SITE}</link></image>"]
    for s, img in items:
        url = f"{SITE}canciones/{s['id']}.html"
        d = dt.datetime.fromisoformat(s["date"]).strftime("%a, %d %b %Y 08:00:00 +0000")
        desc = f"{s['title']['en']} · {s.get('genre_name', {}).get('es', '')} · {s['bpm']} BPM. " + " / ".join(chorus(s, "es"))
        out.append(f"<item><title>{E(s['title']['es'])} · Canción original para cantar</title><link>{url}</link><guid>{url}</guid><pubDate>{d}</pubDate>"
                   f"<description>{E(desc)}</description><enclosure url=\"{SITE}social/{img}\" type=\"image/png\" length=\"0\"/>"
                   f"<media:content url=\"{SITE}social/{img}\" medium=\"image\"/></item>")
    out.append("</channel></rss>")
    return "\n".join(out) + "\n"


def indexnow(urls):
    """Avisa al instante a Bing, Yandex y otros buscadores de las paginas nuevas."""
    if not urls:
        return 0
    host = SITE.split("//")[1].split("/")[0]
    body = {"host": host, "key": INDEXNOW_KEY, "keyLocation": f"{SITE}{INDEXNOW_KEY}.txt", "urlList": urls[:10000]}
    try:
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(body).encode(),
                                     headers={"content-type": "application/json; charset=utf-8"})
        urllib.request.urlopen(req, timeout=30).read()
        return len(urls)
    except Exception as e:  # noqa: BLE001
        print("IndexNow:", e)
        return 0


def weekly_mail(done, growth):
    key = os.environ.get("BREVO_API_KEY", "").strip()
    if not key or TODAY.weekday() != 0 or growth.get("last_weekly_mail") == TODAY.isoformat():
        return False
    health = load(os.path.join(ROOT, "data", "health.json"), {})
    log = growth.get("improvements", [])[:7]
    items = "".join(f"<li><b>{E(x['date'])}</b>: {E('; '.join(x['done']))}</li>" for x in log)
    html_body = (f"<div style='font-family:Arial,sans-serif;max-width:620px'><img src='{SITE}logo.png' width='64' alt='{E(BRAND)}'>"
                 f"<h2>Resumen semanal de {E(BRAND)}</h2>"
                 f"<p>Páginas de canciones publicadas: <b>{growth.get('pages', 0)}</b> · Páginas en el mapa de Google: <b>{growth.get('sitemap_urls', 0)}</b></p>"
                 f"<p>Arreglos automáticos hechos hasta hoy: <b>{health.get('total_fixes', 0)}</b></p>"
                 f"<h3>Mejoras de los últimos 7 días</h3><ul>{items}</ul>"
                 f"<p>Todo el detalle en tu panel: <a href='{SITE}#espacio'>Mi espacio</a>.</p><p style='color:#888'>Community16 · {E(BRAND)}</p></div>")
    body = {"sender": {"name": BRAND, "email": os.environ.get("SENDER_EMAIL", "").strip() or "community16jalda@gmail.com"},
            "to": [{"email": OWNER}], "subject": f"{BRAND}: resumen semanal de mejoras", "htmlContent": html_body}
    try:
        req = urllib.request.Request("https://api.brevo.com/v3/smtp/email", data=json.dumps(body).encode(),
                                     headers={"api-key": key, "content-type": "application/json", "accept": "application/json"})
        urllib.request.urlopen(req, timeout=30).read()
        return True
    except Exception as e:  # noqa: BLE001
        print("Correo:", e)
        return False


def main():
    os.makedirs(SOCIAL, exist_ok=True)
    data = os.path.join(ROOT, "data")
    live = load(os.path.join(data, "generated_songs.json"), {}).get("songs", [])
    archive = load(os.path.join(data, "song_archive.json"), {}).get("songs", []) or live
    gp = os.path.join(data, "growth.json")
    growth = load(gp, {})
    done = []

    # 1) kit de redes del dia
    feat = live[0] if live else None
    kit = load(os.path.join(data, "social.json"), {"days": []})
    if feat and not any(d.get("date") == TODAY.isoformat() for d in kit["days"]):
        imgs = {k: render(card_svg(feat, w, h, k), os.path.join(SOCIAL, f"{TODAY.isoformat()}-{k}.png"))
                for k, w, h in (("post", 1080, 1350), ("story", 1080, 1920), ("pin", 1000, 1500))}
        kit["days"].insert(0, {"date": TODAY.isoformat(), "song": feat["id"], "url": f"{SITE}canciones/{feat['id']}.html",
                               "images": {k: SITE + "social/" + v for k, v in imgs.items()},
                               "caption": {"es": caption(feat, "es"), "en": caption(feat, "en")}})
        done.append(f"kit de redes del día creado («{feat['title']['es']}»: post, historia y pin)")
    # borrar kits antiguos (30 dias)
    for d in kit["days"][30:]:
        for u in d.get("images", {}).values():
            p = os.path.join(SOCIAL, u.rsplit("/", 1)[-1])
            if os.path.exists(p):
                os.unlink(p)
    kit["days"] = kit["days"][:30]
    save(os.path.join(data, "social.json"), kit)

    # 2) un pin por cancion nueva
    made = 0
    pins = []
    for s in archive[:KEEP_PINS]:
        name = f"pin-{s['id']}.png"
        if not (os.path.exists(os.path.join(SOCIAL, name)) or os.path.exists(os.path.join(SOCIAL, name[:-4] + ".svg"))):
            name = render(card_svg(s, 1000, 1500, "pin"), os.path.join(SOCIAL, name))
            made += 1
        elif not os.path.exists(os.path.join(SOCIAL, name)):
            name = name[:-4] + ".svg"
        pins.append((s, name))
    keep = {n for _, n in pins} | {u.rsplit("/", 1)[-1] for d in kit["days"] for u in d.get("images", {}).values()}
    for f in os.listdir(SOCIAL):
        if f.startswith("pin-") and f not in keep:
            os.unlink(os.path.join(SOCIAL, f))
    if made:
        done.append(f"{made} pines nuevos para Pinterest")

    # 3) canal de novedades
    with open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8") as f:
        f.write(rss(pins[:40]))
    done.append(f"canal de novedades actualizado ({min(40, len(pins))} canciones)")

    # 3b) avisar a Bing y otros buscadores de las paginas nuevas
    sent = set(load(os.path.join(data, "indexnow.json"), {}).get("sent", []))
    lib = load(os.path.join(data, "library", "index.json"), {}).get("songs", [])
    guides = load(os.path.join(data, "guides.json"), {}).get("pages", [])
    all_urls = [SITE, SITE + "canciones/"] + [SITE + g for g in guides] + [f"{SITE}canciones/{s['id']}.html" for s in archive] + [f"{SITE}canciones/{s['id']}.html" for s in lib]
    new_urls = [u for u in all_urls if u not in sent]
    n = indexnow(new_urls)
    if n:
        sent |= set(new_urls)
        save(os.path.join(data, "indexnow.json"), {"sent": sorted(sent)})
        done.append(f"{n} páginas avisadas a Bing y otros buscadores")

    # 4) reto de la semana
    week = TODAY.isocalendar()
    ch = CHALLENGES[(week[0] * 53 + week[1]) % len(CHALLENGES)]
    monday = (TODAY - dt.timedelta(days=TODAY.weekday())).isoformat()
    wk_song = next((s for s in live if s["date"] <= monday), live[-1] if live else None) or feat
    tag = BRAND.replace(" ", "")
    challenge = {"week": f"{week[0]}-W{week[1]:02d}", "song": wk_song["id"] if wk_song else None,
                 "title": wk_song["title"] if wk_song else None,
                 "es": ch[0].format(tag=tag), "en": ch[1].format(tag=tag)}
    if growth.get("challenge", {}).get("week") != challenge["week"]:
        done.append("nuevo reto de la semana")
    growth["challenge"] = challenge

    # 5) diario de mejoras + resumen semanal
    imp = growth.get("improvements", [])
    if imp and imp[0].get("date") == TODAY.isoformat():
        imp[0]["done"] = list(dict.fromkeys(imp[0]["done"] + done))
    else:
        imp.insert(0, {"date": TODAY.isoformat(), "done": done})
    growth["improvements"] = imp[:60]
    growth["social"] = kit["days"][0] if kit["days"] else None
    if weekly_mail(done, growth):
        growth["last_weekly_mail"] = TODAY.isoformat()
    save(gp, growth)
    print("Mejoras de hoy:")
    for x in done:
        print(" -", x)


if __name__ == "__main__":
    main()
