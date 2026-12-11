# -*- coding: utf-8 -*-
"""Piezas comunes de los motores SEO de SingVoz (solo libreria estandar).
No es un motor: lo usan c16_paginas_genero.py y c16_paginas_tema.py para dibujar las paginas
con el mismo aspecto que las guias (cabecera, estilos, pie, hreflang, datos estructurados)
y lo usan todos los motores c16_* para leer la biblioteca, guardar su metrica y respetar --seco."""
import json
import os
import re
import sys
from datetime import date
from html import escape

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://singvoz.com/"
HOY = date.today().isoformat()
MAX_TITULOS = 30

# Slugs fijos (sin inventar: salen de los nombres de genero y tema de la biblioteca)
GEN_EN = {"balada": "ballad", "rnb": "rnb", "dance": "dance", "urbano": "latin-urban", "pop": "pop", "lofi": "lo-fi"}
GEN_ES = {"balada": "balada", "rnb": "rnb", "dance": "dance", "urbano": "urbano-latino", "pop": "pop", "lofi": "lo-fi"}
TEMA_EN = {"freedom": "freedom", "city night": "city-night", "self-love": "self-love",
           "coming home": "coming-home", "second chance": "second-chance", "summer": "summer"}
# clave = nombre del tema en ingles (como en la biblioteca); valor = slug en español
TEMA_ES = {"freedom": "libertad", "city night": "noche-en-la-ciudad", "self-love": "amor-propio",
           "coming home": "volver-a-casa", "second chance": "segunda-oportunidad", "summer": "verano"}

LICENCIA = {
    "en": "Yes. SingVoz grants a free, worldwide, non-exclusive licence to use the songs in your social media posts "
          "(TikTok, Instagram Reels, YouTube Shorts, Facebook and similar), crediting SingVoz. Sale, registration as your own work "
          "and distribution on music platforms are reserved to Community16 LLC. Your vocal performance is yours.",
    "es": "Sí. SingVoz te concede una licencia gratuita, mundial y no exclusiva para usar las canciones en tus publicaciones de redes "
          "sociales (TikTok, Instagram Reels, YouTube Shorts, Facebook y similares) mencionando a SingVoz. La venta, el registro como "
          "obra propia y la distribución en plataformas de música quedan reservados a Community16 LLC. Tu interpretación vocal es tuya.",
}

LOGO = ('<svg viewBox="0 0 64 64" width="34" height="34" aria-hidden="true"><defs><linearGradient id="sg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#ff2e7e"/><stop offset=".5" stop-color="#a855f7"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs>'
        '<rect width="64" height="64" rx="15" fill="#0b0e14"/><rect x="24" y="11" width="16" height="26" rx="8" fill="url(#sg)"/>'
        '<path d="M17 29c0 9 6.7 15 15 15s15-6 15-15" fill="none" stroke="#e8edf5" stroke-width="3.2" stroke-linecap="round"/>'
        '<path d="M32 44v8M25 53h14" stroke="#e8edf5" stroke-width="3.2" stroke-linecap="round"/>'
        '<path d="M10 24c-2 4-2 8 0 12M54 24c2 4 2 8 0 12" fill="none" stroke="url(#sg)" stroke-width="3" stroke-linecap="round"/></svg>')

CSS = ('*{box-sizing:border-box;margin:0;padding:0}body{background:#07080b;color:#e8edf5;font:17px/1.7 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}'
       'a{color:#22d3ee;text-decoration:none}header{position:sticky;top:0;z-index:5;background:rgba(7,8,11,.92);backdrop-filter:blur(10px);border-bottom:1px solid #222a36}'
       '.bar{padding:0 4vw;height:64px;display:flex;align-items:center;gap:12px}.brand{display:flex;align-items:center;gap:10px;font-weight:800;color:#fff;font-size:19px}.sp{flex:1}'
       '.btn{display:inline-flex;align-items:center;gap:8px;padding:12px 20px;border-radius:999px;font-weight:700;border:1px solid #2d3746;color:#fff}.btn.p{background:linear-gradient(135deg,#ff2e7e,#a855f7 50%,#22d3ee);border:0}'
       'main{width:100%;padding:48px 4vw 80px;display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:36px}@media(max-width:960px){main{grid-template-columns:1fr}}'
       'h1{font-size:clamp(32px,4.6vw,56px);line-height:1.08;margin:8px 0 16px;letter-spacing:-.02em}h2{font-size:26px;margin:34px 0 10px}'
       '.grad{background:linear-gradient(135deg,#ff2e7e,#a855f7 50%,#22d3ee);-webkit-background-clip:text;background-clip:text;color:transparent}'
       '.tag{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#ff2e7e}.lead{font-size:20px;color:#c9d1dc}p{margin:10px 0}ul,ol{margin:10px 0 10px 22px}li{margin:4px 0}'
       'table{width:100%;border-collapse:collapse;margin:14px 0;font-size:16px}th,td{text-align:left;padding:10px 12px;border-bottom:1px solid #222a36;vertical-align:top}th{color:#9aa4b2;font-weight:700}'
       'aside .box{position:sticky;top:88px;background:#0e1117;border:1px solid #2d3746;border-radius:20px;padding:24px}aside ul{margin-left:18px;color:#c9d1dc;font-size:15px}'
       '.cta{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0}details{background:#0e1117;border:1px solid #222a36;border-radius:14px;padding:14px 18px;margin:10px 0}summary{cursor:pointer;font-weight:700}'
       '.muted{color:#9aa4b2;font-size:14px}footer{border-top:1px solid #222a36;padding:28px 4vw;color:#9aa4b2;font-size:14px;display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between}'
       '.more{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;margin-top:14px}@media(max-width:560px){.bar{gap:8px}.bar .btn{padding:8px 12px;font-size:14px}.bar .sp+.btn{display:none}.brand span{font-size:17px}}'
       '.more a{display:block;background:#0e1117;border:1px solid #222a36;border-radius:14px;padding:14px;color:#e8edf5}')

TXT = {
    "en": {"lang": "en", "guides": "Guides", "otro": "ES", "pro": "⭐ Go PRO", "scan": "🎙️ Scan your voice free", "sing_all": "⭐ Sing all {n} with PRO",
           "box_tag": "SingVoz in your browser", "box": ["Free voice scanner and vocal range test", "Free karaoke with full lyrics",
           "Auto-tune and mix, audio or vertical video", "PRO: 1000+ original songs, full-length songs, clean downloads"],
           "legal": "Legal & privacy", "pie": "© 2026 Community16 LLC · Albuquerque, New Mexico, USA", "cols": ("Title", "First line", "BPM · Key"),
           "faq": "Frequently asked questions", "mas": "More to explore", "tema_h": "By theme", "gen_h": "By genre"},
    "es": {"lang": "es", "guides": "Guías", "otro": "EN", "pro": "⭐ Hazte PRO", "scan": "🎙️ Escanea tu voz gratis", "sing_all": "⭐ Canta las {n} con PRO",
           "box_tag": "SingVoz en tu navegador", "box": ["Escáner de voz y prueba de rango vocal gratis", "Karaoke gratis con letra completa",
           "Autoafinado y mezcla, en audio o vídeo vertical", "PRO: 1000+ canciones originales, canción entera y descargas sin marca"],
           "legal": "Aviso legal y privacidad", "pie": "© 2026 Community16 LLC · Albuquerque, Nuevo México, EE. UU.", "cols": ("Título", "Primer verso", "BPM · Tono"),
           "faq": "Preguntas frecuentes", "mas": "Sigue explorando", "tema_h": "Por tema", "gen_h": "Por género"},
}

# ---------------------------------------------------------------- utilidades

def seco():
    return "--seco" in sys.argv[1:]


def E(s):
    return escape(str(s), quote=True)


def cargar_biblioteca():
    with open(os.path.join(RAIZ, "data", "library", "index.json"), encoding="utf-8") as f:
        d = json.load(f)
    return d["songs"] if isinstance(d, dict) else d


def escribir(ruta_rel, contenido, es_seco):
    """Escribe solo si cambia. Devuelve 'nuevo', 'cambiado' o 'igual'."""
    ruta = os.path.join(RAIZ, ruta_rel)
    viejo = None
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            viejo = f.read()
    if viejo == contenido:
        return "igual"
    if not es_seco:
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        with open(ruta, "w", encoding="utf-8", newline="\n") as f:
            f.write(contenido)
    return "nuevo" if viejo is None else "cambiado"


def guardar_metrica(nombre, metrica, es_seco, extra=None):
    doc = {"fecha": HOY, "motor": nombre, "metrica": metrica}
    if extra:
        doc.update(extra)
    if not es_seco:
        carpeta = os.path.join(RAIZ, "data", "motores")
        os.makedirs(carpeta, exist_ok=True)
        with open(os.path.join(carpeta, nombre + ".json"), "w", encoding="utf-8") as f:
            json.dump(doc, f, ensure_ascii=False, indent=1)
            f.write("\n")
    return doc


# ---------------------------------------------------------------- rutas

def ruta_en(clave, tipo):
    return "songs/" + (GEN_EN[clave] if tipo == "genero" else "theme-" + TEMA_EN[clave]) + "/"


def ruta_es(clave, tipo):
    return "canciones-genero/" + (GEN_ES[clave] if tipo == "genero" else "tema-" + TEMA_ES[clave]) + "/"


def rel(lang, destino=""):
    """Prefijo relativo para paginas en /songs/x/ o /canciones-genero/x/ (dos niveles)."""
    return "../../" + destino


# ---------------------------------------------------------------- paginas

def pagina(lang, titulo, desc, canonical, alterna_en, alterna_es, cuerpo, faq, n_total, nivel=2, h1_extra_ld=None):
    """Devuelve el HTML completo. canonical/alterna_* son URLs absolutas."""
    t = TXT[lang]
    up = "../" * nivel
    ld = [{"@type": "CollectionPage", "name": titulo, "description": desc, "inLanguage": lang, "url": canonical,
           "publisher": {"@type": "Organization", "name": "SingVoz", "logo": SITE + "logo.png"}}]
    if faq:
        ld.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": ld}, ensure_ascii=False)
    otro_url = alterna_es if lang == "en" else alterna_en
    otro_rel = otro_url.replace(SITE, up)
    guias = up + ("guides/" if lang == "en" else "guias/")
    box = "".join("<li>%s</li>" % E(x) for x in t["box"])
    casa = up + ("en/" if lang == "en" else "")
    casa_abs = SITE + ("en/" if lang == "en" else "")
    return (
        '<!DOCTYPE html>\n<html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n' % lang
        + "<title>%s | SingVoz</title><meta name=\"description\" content=\"%s\"><link rel=\"canonical\" href=\"%s\">" % (E(titulo), E(desc), canonical)
        + '<link rel="alternate" hreflang="en" href="%s"><link rel="alternate" hreflang="es" href="%s"><link rel="alternate" hreflang="x-default" href="%s">\n' % (alterna_en, alterna_es, alterna_en)
        + '<meta property="og:type" content="website"><meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">\n' % (E(titulo), E(desc), canonical)
        + '<meta property="og:image" content="%sog-image.png"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="%sfavicon.svg"><link rel="apple-touch-icon" href="%slogo.png">\n' % (SITE, up, up)
        + '<meta name="theme-color" content="#07080b"><style>%s</style><script type="application/ld+json">%s</script></head><body>\n' % (CSS, jsonld)
        + '<header><div class="bar"><a class="brand" href="%s">%s<span>Sing<span class="grad">Voz</span></span></a><span class="sp"></span>\n' % (casa, LOGO)
        + '<a class="btn" href="%s">%s</a><a class="btn" href="%s">%s</a><a class="btn p" href="%s#planes">%s</a></div></header>\n' % (guias, t["guides"], otro_rel, t["otro"], casa, t["pro"])
        + '<main><article>%s</article><aside><div class="box"><span class="tag">%s</span><ul>%s</ul><div class="cta"><a class="btn p" href="%s#planes">%s</a><a class="btn" href="%s#scanner">%s</a></div></div></aside></main>\n'
        % (cuerpo, t["box_tag"], box, casa_abs, t["sing_all"].format(n=n_total), casa_abs, t["scan"])
        + '<footer><span>%s</span><span><a href="%slegal.html">%s</a> · <a href="mailto:hola@singvoz.com">hola@singvoz.com</a></span></footer>\n<script src="/asistente/asistente.js" defer></script>\n</body></html>\n' % (t["pie"], up, t["legal"])
    )


def tabla(lang, canciones):
    t = TXT[lang]
    # Cada titulo enlaza a la ficha de la cancion (letra, estudio para cantarla y PRO) en el idioma de la pagina.
    filas = "".join("<tr><td><a href=\"%s\">%s</a></td><td>%s</td><td>%s BPM · %s %s</td></tr>" % (
        E(rel(lang, "canciones/%s.html?lang=%s" % (c["id"], lang))), E(c["title"][lang]), E(c["first"][lang]), E(c["bpm"]), E(c["key"]), E(c["mode"]))
        for c in canciones[:MAX_TITULOS])
    return "<table><tr><th>%s</th><th>%s</th><th>%s</th></tr>%s</table>" % (t["cols"][0], t["cols"][1], t["cols"][2], filas)


def pagina_coleccion(lang, tipo, clave, canciones, todas, ref_es, ref_en, nombre, nombre_otro, n_total):
    """Pagina de un genero o tema. nombre = nombre en el idioma de la pagina."""
    t = TXT[lang]
    n = len(canciones)
    bpms = [c["bpm"] for c in canciones]
    canonical = SITE + (ruta_en(clave, tipo) if lang == "en" else ruta_es(clave, tipo))
    alt_en, alt_es = SITE + ruta_en(clave, tipo), SITE + ruta_es(clave, tipo)
    if lang == "en":
        if tipo == "genero":
            titulo = "Original %s songs to sing — lyrics & karaoke" % nombre
            h1 = 'Original <span class="grad">%s</span> songs to sing' % E(nombre)
            lead = "SingVoz has %d original %s songs with full lyrics, from %d to %d BPM. Scan your voice free, then pick a song that fits it." % (n, nombre, min(bpms), max(bpms))
            q_n = ("How many %s songs does SingVoz have?" % nombre, "SingVoz has %d original %s songs in its library, out of %d original songs in total." % (n, nombre, len(todas)))
        else:
            titulo = "Original songs about %s to sing — lyrics & karaoke" % nombre
            h1 = 'Original songs about <span class="grad">%s</span> to sing' % E(nombre)
            lead = "SingVoz has %d original songs about %s with full lyrics, from %d to %d BPM. Scan your voice free, then pick a song that fits it." % (n, nombre, min(bpms), max(bpms))
            q_n = ("How many songs about %s does SingVoz have?" % nombre, "SingVoz has %d original songs about %s in its library, out of %d original songs in total." % (n, nombre, len(todas)))
        desc = "%d original %s songs for singers: titles, first lines, BPM and key. Scan your voice free and sing them with PRO." % (n, nombre) if tipo == "genero" else \
               "%d original songs about %s for singers: titles, first lines, BPM and key. Scan your voice free and sing them with PRO." % (n, nombre)
        faq = [q_n,
               ("Can I use these songs on TikTok?", LICENCIA["en"]),
               ("Is it free to sing these songs?", "Scanning your voice, the vocal range test and free karaoke cost nothing. Singing the full library of original songs is part of SingVoz PRO.")]
        h_list = "First %d of %d songs" % (min(MAX_TITULOS, n), n)
        nota = "Songs in the library are original works by SingVoz. Titles and first lines are shown here; full lyrics and full-length songs are for PRO members."
        otros_h = t["gen_h"] if tipo == "genero" else t["tema_h"]
        otros_etq = "Other genres" if tipo == "genero" else "Other themes"
        volver = ("All songs", SITE + "songs/")
    else:
        if tipo == "genero":
            titulo = "Canciones originales de %s para cantar — letra y karaoke" % nombre
            h1 = 'Canciones originales de <span class="grad">%s</span> para cantar' % E(nombre)
            lead = "SingVoz tiene %d canciones originales de %s con letra completa, de %d a %d BPM. Escanea tu voz gratis y elige la que mejor te encaje." % (n, nombre, min(bpms), max(bpms))
            q_n = ("¿Cuántas canciones de %s tiene SingVoz?" % nombre, "SingVoz tiene %d canciones originales de %s en su biblioteca, de un total de %d canciones originales." % (n, nombre, len(todas)))
            desc = "%d canciones originales de %s para cantar: títulos, primer verso, BPM y tono. Escanea tu voz gratis y cántalas con PRO." % (n, nombre)
        else:
            titulo = "Canciones originales sobre %s para cantar — letra y karaoke" % nombre
            h1 = 'Canciones originales sobre <span class="grad">%s</span> para cantar' % E(nombre)
            lead = "SingVoz tiene %d canciones originales sobre %s con letra completa, de %d a %d BPM. Escanea tu voz gratis y elige la que mejor te encaje." % (n, nombre, min(bpms), max(bpms))
            q_n = ("¿Cuántas canciones sobre %s tiene SingVoz?" % nombre, "SingVoz tiene %d canciones originales sobre %s en su biblioteca, de un total de %d canciones originales." % (n, nombre, len(todas)))
            desc = "%d canciones originales sobre %s para cantar: títulos, primer verso, BPM y tono. Escanea tu voz gratis y cántalas con PRO." % (n, nombre)
        faq = [q_n,
               ("¿Puedo usar estas canciones en TikTok?", LICENCIA["es"]),
               ("¿Es gratis cantar estas canciones?", "Escanear tu voz, la prueba de rango vocal y el karaoke gratis no cuestan nada. Cantar toda la biblioteca de canciones originales forma parte de SingVoz PRO.")]
        h_list = "Las primeras %d de %d canciones" % (min(MAX_TITULOS, n), n)
        nota = "Las canciones de la biblioteca son obras originales de SingVoz. Aquí ves títulos y primer verso; la letra completa y la canción entera son para miembros PRO."
        otros_h = t["gen_h"] if tipo == "genero" else t["tema_h"]
        otros_etq = "Otros géneros" if tipo == "genero" else "Otros temas"
        volver = ("Todas las canciones", SITE + "canciones-genero/")
    # enlaces cruzados: otros del mismo tipo + el otro tipo
    otros = otros_enlaces(lang, tipo, clave, todas)
    cuerpo = ("<span class='tag'>%s</span><h1>%s</h1><p class='lead'>%s</p>" % ("SingVoz", h1, E(lead))
              + "<div class='cta'><a class='btn p' href='%s#scanner'>%s</a><a class='btn' href='%s#planes'>%s</a></div>" % (SITE + ("en/" if lang == "en" else ""), t["scan"], SITE + ("en/" if lang == "en" else ""), t["sing_all"].format(n=n))
              + "<h2>%s</h2>%s<p class='muted'>%s</p>" % (E(h_list), tabla(lang, canciones), E(nota))
              + "<h2>%s</h2>%s" % (t["faq"], "".join("<details><summary>%s</summary><p>%s</p></details>" % (E(q), E(a)) for q, a in faq))
              + "<h2>%s</h2><div class='more'><a href='%s'><b>%s</b></a>%s</div>" % (t["mas"], volver[1], E(volver[0]), otros))
    return pagina(lang, titulo, desc, canonical, alt_en, alt_es, cuerpo, faq, n_total)


def otros_enlaces(lang, tipo, clave, todas):
    """Tarjetas hacia los demas generos y temas (nombre y numero real de canciones)."""
    out = []
    for tp in ("genero", "tema"):
        for k, nombre, n in coleccion_lista(lang, tp, todas):
            if tp == tipo and k == clave:
                continue
            ruta = ruta_en(k, tp) if lang == "en" else ruta_es(k, tp)
            out.append("<a href='%s%s'><b>%s</b><br><span class='muted'>%d</span></a>" % (SITE, ruta, E(nombre), n))
    return "".join(out)


def coleccion_lista(lang, tipo, todas):
    """[(clave, nombre_en_idioma, n_canciones)] ordenado por clave, a partir de la biblioteca."""
    res = {}
    for c in todas:
        if tipo == "genero":
            k, nom = c["genre"], c["genre_name"][lang]
        else:
            k, nom = c["theme"]["en"], c["theme"][lang]
        if k not in res:
            res[k] = [nom, 0]
        res[k][1] += 1
    return [(k, v[0], v[1]) for k, v in sorted(res.items())]


def seleccionar(todas, tipo, clave):
    if tipo == "genero":
        return [c for c in todas if c["genre"] == clave]
    return [c for c in todas if c["theme"]["en"] == clave]


def pagina_indice(lang, todas):
    """Indice /songs/ o /canciones-genero/ con todos los generos y temas."""
    t = TXT[lang]
    canonical = SITE + ("songs/" if lang == "en" else "canciones-genero/")
    alt_en, alt_es = SITE + "songs/", SITE + "canciones-genero/"
    n = len(todas)
    if lang == "en":
        titulo = "Original songs to sing by genre and theme — lyrics & karaoke"
        h1 = 'Original songs to sing, <span class="grad">by genre and theme</span>'
        lead = "Browse SingVoz's %d original songs by genre and by theme. Scan your voice free, then pick songs that fit it." % n
        desc = "Browse %d original songs to sing by genre and theme: pop, R&B, dance, ballad, lo-fi and Latin urban. Scan your voice free." % n
        faq = [("How many original songs does SingVoz have?", "SingVoz has %d original songs in its library, in %d genres and %d themes." % (n, len(coleccion_lista(lang, "genero", todas)), len(coleccion_lista(lang, "tema", todas)))),
               ("Can I use these songs on TikTok?", LICENCIA["en"])]
        hg, ht = "Songs by genre", "Songs by theme"
    else:
        titulo = "Canciones originales para cantar por género y tema — letra y karaoke"
        h1 = 'Canciones originales para cantar, <span class="grad">por género y tema</span>'
        lead = "Explora las %d canciones originales de SingVoz por género y por tema. Escanea tu voz gratis y elige las que mejor te encajen." % n
        desc = "Explora %d canciones originales para cantar por género y tema: pop, R&B, dance, balada, lo-fi y urbano latino. Escanea tu voz gratis." % n
        faq = [("¿Cuántas canciones originales tiene SingVoz?", "SingVoz tiene %d canciones originales en su biblioteca, en %d géneros y %d temas." % (n, len(coleccion_lista(lang, "genero", todas)), len(coleccion_lista(lang, "tema", todas)))),
               ("¿Puedo usar estas canciones en TikTok?", LICENCIA["es"])]
        hg, ht = "Canciones por género", "Canciones por tema"

    def tarjetas(tp):
        out = []
        for k, nombre, cnt in coleccion_lista(lang, tp, todas):
            ruta = ruta_en(k, tp) if lang == "en" else ruta_es(k, tp)
            out.append("<a href='%s%s'><b>%s</b><br><span class='muted'>%d</span></a>" % (SITE, ruta, E(nombre), cnt))
        return "".join(out)
    cuerpo = ("<span class='tag'>SingVoz</span><h1>%s</h1><p class='lead'>%s</p>" % (h1, E(lead))
              + "<div class='cta'><a class='btn p' href='%s#scanner'>%s</a><a class='btn' href='%s#planes'>%s</a></div>" % (SITE + ("en/" if lang == "en" else ""), t["scan"], SITE + ("en/" if lang == "en" else ""), t["sing_all"].format(n=n))
              + "<h2>%s</h2><div class='more'>%s</div><h2>%s</h2><div class='more'>%s</div>" % (hg, tarjetas("genero"), ht, tarjetas("tema"))
              + "<h2>%s</h2>%s" % (t["faq"], "".join("<details><summary>%s</summary><p>%s</p></details>" % (E(q), E(a)) for q, a in faq)))
    return pagina(lang, titulo, desc, canonical, alt_en, alt_es, cuerpo, faq, n, nivel=1)
