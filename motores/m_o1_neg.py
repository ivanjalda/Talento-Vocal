# -*- coding: utf-8 -*-
"""Ola 150 · motores propios de SingVoz (equipo Diapason). Trabajan sobre el catalogo de canciones ORIGINALES de la marca
(propiedad de Community16 LLC): nunca reproducen letras ni obras de terceros y nunca se mezclan con otros negocios."""
import csv
import datetime
import hashlib
import io
import json
import os
import re
import threading
from collections import Counter, defaultdict

from base import *
from m_o1_seo import adulta, cta_url, indexables, semillas, seguras, slug, tabla, tokens
from m_ventas import frase_titulo

_C = threading.Lock()
GEN_SLUG = {"balada": "balada", "dance": "dance", "lofi": "lo-fi", "pop": "pop", "rnb": "rnb", "urbano": "urbano-latino"}
LOGO = "foto o captura real con el logo de SingVoz; nada de renders planos ni recortes con borde feo"


def catalogo(ctx):
    """Todas las canciones propias con datos completos: biblioteca (data/library/page-*.json) + lote reciente (data/generated_songs.json)."""
    with _C:
        c = getattr(ctx, "_voz_cat", None)
        if c is not None:
            return c
        por = {}
        for f in ctx.sitio.archivos():
            if re.match(r"^data/library/page-\d+\.json$", f):
                for s in (leer_json(f, {}) or {}).get("songs", []):
                    por[s["id"]] = s
        for s in (leer_json("data/generated_songs.json", {}) or {}).get("songs", []):
            por[s["id"]] = s
        for s in (leer_json("data/library/index.json", {}) or {}).get("songs", []):
            por.setdefault(s["id"], s)
        ctx._voz_cat = list(por.values())
        return ctx._voz_cat


def completa(s):
    return bool(s.get("melody"))


def rango(s):
    m = [n["n"] for n in s.get("melody", []) if "n" in n]
    return (min(m), max(m)) if m else None


def nota(n):
    nombres = ["Do", "Do#", "Re", "Re#", "Mi", "Fa", "Fa#", "Sol", "Sol#", "La", "La#", "Si"]
    return "%s%d" % (nombres[n % 12], n // 12 - 1)


VOCES = [("bajo", 40, 64), ("baritono", 45, 69), ("tenor", 48, 72), ("contralto", 53, 77), ("mezzosoprano", 57, 81), ("soprano", 60, 84)]
VOCES_EN = {"bajo": "bass", "baritono": "baritone", "tenor": "tenor", "contralto": "alto", "mezzosoprano": "mezzo-soprano", "soprano": "soprano"}


def dificultad(s):
    """0-100: amplitud, saltos grandes, densidad de notas y tempo."""
    mel = s.get("melody") or []
    r = rango(s)
    if not r or len(mel) < 4:
        return None
    amp = (r[1] - r[0])
    saltos = [abs(a["n"] - b["n"]) for a, b in zip(mel, mel[1:])]
    grandes = sum(1 for x in saltos if x >= 5) / max(1, len(saltos))
    bars = max(1, s.get("bars", 8))
    dens = len(mel) / bars
    bpm = s.get("bpm", 100)
    return round(min(100, amp * 2.2 + grandes * 60 + dens * 3 + max(0, bpm - 100) * 0.3), 1)


def nivel(d):
    return "facil" if d < 40 else ("media" if d < 62 else "dificil")


# ------------------------------------------------------------------ cumplimiento y derechos
LETRAS_SITIOS = r"genius\.com|azlyrics|letras\.com|musixmatch|lyrics\.com|songtexte|letras\.mus|lyricsfreak|metrolyrics|cancioneros"
TERCEROS = r"\bcover de\b|\bversi[oó]n de\b|al estilo de|in the style of|\bsounds? like\b|karaoke (?:de|of) [A-ZÁÉÍÓÚ]|\btribute to\b|homenaje a [A-ZÁÉÍÓÚ]"


@motor("voz_letras_originales_guardia", "cumplimiento", "Garantia de derechos: las canciones son originales de la marca. Busca enlaces a webs de letras, marcas de versiones o homenajes de terceros y primeras lineas repetidas en el catalogo.")
def voz_letras_originales_guardia(ctx):
    ps = [p for p in indexables(ctx) if p.ruta.startswith(("canciones/", "songs/", "canciones-genero/"))]
    ext, ter, sin_lic = [], [], []
    for p in ps:
        h = leer_texto(p.ruta)
        if re.search(LETRAS_SITIOS, h, re.I):
            ext.append(p.ruta)
        t = limpia(h)
        if re.search(TERCEROS, t):
            ter.append(p.ruta)
    cat = catalogo(ctx)
    primeras = Counter()
    for s in cat:
        l = ((s.get("lyrics") or {}).get("es") or [None])[0] or (s.get("first") or {}).get("es")
        if l:
            primeras[re.sub(r"\W+", " ", l.lower()).strip()] += 1
    rep = [(k, v) for k, v in primeras.items() if v > 1]
    sin_lic = [s["id"] for s in cat if completa(s) and not (s.get("license") or {}).get("owner")]
    cuerpo = ("Paginas de cancion revisadas: %d. Catalogo con datos: %d canciones.\n\n- Enlaces a webs de letras de terceros: %d\n- Marcas de version/homenaje/estilo de otro artista: %d\n- Primeras lineas repetidas entre canciones: %d\n- Canciones completas sin propietario en su licencia: %d\n\n"
              "Regla: solo letra y musica propias; nunca se copian letras ni melodias de terceros. Si aparece algo en esta lista, se retira la pagina o se reescribe antes de publicar.\n") % (len(ps), len(cat), len(ext), len(ter), len(rep), len(sin_lic))
    cuerpo += tabla(["Primera linea repetida", "Canciones"], rep[:20])
    ctx.propuesta("voz_letras_originales_guardia", "Guardia de originalidad de letras", cuerpo, "informe")
    ctx.estado("voz_letras_originales_guardia", {"paginas": len(ps), "enlaces_letras_terceros": ext[:20], "marcas_de_terceros": ter[:20], "primeras_lineas_repetidas": len(rep), "sin_propietario": sin_lic[:20]})
    mal = len(ext) + len(ter) + len(sin_lic)
    return R("%d canciones y %d paginas revisadas; alertas de derechos: %d; primeras lineas repetidas: %d" % (len(cat), len(ps), mal, len(rep)), mal + len(rep), 1 if mal else 0,
             top=("Revisar posibles contenidos de terceros en %d paginas" % mal) if mal else None)


def _lineas_propias(ctx):
    out = set()
    for s in catalogo(ctx):
        for l in ("es", "en"):
            for x in (s.get("lyrics") or {}).get(l, []):
                out.add(re.sub(r"\W+", " ", x.lower()).strip())
            f = (s.get("first") or {}).get(l)
            if f:
                out.add(re.sub(r"\W+", " ", f.lower()).strip())
        for sec in s.get("sheet") or []:
            for l in ("es", "en"):
                for x in sec.get(l, []):
                    out.add(re.sub(r"\W+", " ", x.lower()).strip())
    return out


@motor("voz_citas_en_redes", "cumplimiento", "Revisa los textos de redes ya preparados: toda frase de letra entre comillas debe ser de una cancion propia y no puede pasar de una linea.")
def voz_citas_en_redes(ctx):
    propias = _lineas_propias(ctx)
    textos = []
    for d in (leer_json("data/social.json", {}) or {}).get("days", []):
        for l in ("es", "en"):
            t = (d.get("caption") or {}).get(l)
            if t:
                textos.append(("social.json %s %s" % (d.get("date"), l), t))
    for it in (leer_json("data/cola_publicaciones.json", []) or []):
        for l in ("es", "en"):
            if it.get(l):
                textos.append(("cola %s %s" % (it.get("id"), l), it[l]))
    ajenas, largas = [], []
    for origen, t in textos:
        for q in re.findall(r"[“\"«]([^”\"»\n]{12,200})[”\"»]", t):
            norm = re.sub(r"\W+", " ", q.lower()).strip()
            if not norm:
                continue
            if "\n" in q or len(q) > 120:
                largas.append((origen, q[:60]))
            if not any(norm in x or x in norm for x in propias):
                if len(norm.split()) >= 5 and not re.search(r"canci[oó]n del d[ií]a|song of the day", q, re.I):
                    ajenas.append((origen, q[:70]))
    cuerpo = "Textos de redes revisados: %d.\n\n- Frases entre comillas que NO estan en el catalogo propio: %d\n- Citas demasiado largas: %d\n\n" % (len(textos), len(ajenas), len(largas)) + tabla(["Origen", "Frase"], (ajenas + largas)[:30])
    cuerpo += "\n\nRegla: en redes solo se cita una linea de una cancion propia; jamas versos de otros artistas."
    ctx.propuesta("voz_citas_en_redes", "Citas de letras en redes", cuerpo, "informe")
    ctx.estado("voz_citas_en_redes", {"textos": len(textos), "citas_no_propias": ajenas[:20], "citas_largas": largas[:20]})
    return R("%d textos de redes; %d citas no propias y %d demasiado largas" % (len(textos), len(ajenas), len(largas)), len(ajenas) + len(largas), 1 if (ajenas or largas) else 0,
             top=("Retirar cita no propia de un texto de redes: %s" % ajenas[0][0]) if ajenas else None)


@motor("voz_registro_obras", "cumplimiento", "Libro de obras: huella digital (SHA-256) y fecha de primera aparicion de cada cancion, como prueba de autoria, mas la lista lista para registrarlas.")
def voz_registro_obras(ctx):
    ruta = "estado/registro_obras.json"
    reg = leer_json(ruta, {"obras": {}}) or {"obras": {}}
    obras = reg["obras"]
    nuevas = 0
    for s in catalogo(ctx):
        base = {k: s.get(k) for k in ("id", "title", "genre", "bpm", "key", "mode", "lyrics", "first", "chords", "melody", "progression")}
        h = hashlib.sha256(json.dumps(base, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        if s["id"] not in obras:
            obras[s["id"]] = {"huella": h[:32], "primera_vez": hoy(), "titulo": (s.get("title") or {}).get("es"), "completa": completa(s)}
            nuevas += 1
        elif obras[s["id"]]["huella"] != h[:32] and completa(s) and not obras[s["id"]].get("completa"):
            obras[s["id"]].update({"huella": h[:32], "completa": True})
    reg["propietario"] = "Community16 LLC"
    reg["nota"] = "Huellas SHA-256 de los datos de cada obra (letra, acordes y melodia) con la fecha en que el sistema las vio por primera vez; el historial de git completa la prueba de fecha."
    guardar_json(ruta, reg)
    ctx.propuesta("voz_registro_obras", "Libro de obras originales", "Obras registradas: %d (nuevas hoy: %d). Titular: Community16 LLC.\n\nSiguiente paso opcional (decision del dueno, puede tener coste): registrar el catalogo en el registro de copyright de su pais y en una sociedad de gestion; esta lista y las huellas sirven de anexo.\n" % (len(obras), nuevas), "informe")
    return R("%d obras con huella y fecha (%d nuevas)" % (len(obras), nuevas), nuevas, 1 if nuevas else 0)


@motor("voz_licencias_creadores", "cumplimiento", "Compara lo que dicen las paginas («sin copyright», «libre de derechos») con la licencia real de cada cancion y señala las que no explican las condiciones de uso.", ventas=True)
def voz_licencias_creadores(ctx):
    claim = re.compile(r"sin copyright|libre[s]? de derechos|copyright[- ]free|royalty[- ]free|sin derechos de autor", re.I)
    cond = re.compile(r"mencion|credit|atribuci|attribution|prohibid|not allowed|resale|reventa|licen[cs]e|licencia", re.I)
    sin_cond, claims = [], 0
    for p in indexables(ctx):
        t = p.texto + " " + " ".join(p.h2)
        h = limpia(leer_texto(p.ruta))
        if claim.search(h):
            claims += 1
            if not cond.search(h):
                sin_cond.append(p.ruta)
    lic = next((s.get("license") for s in catalogo(ctx) if s.get("license")), {})
    cuerpo = "Licencia real de las canciones (campo license): %s\n\nPaginas que dicen «sin copyright / libre de derechos»: %d; sin explicar condiciones cerca: %d.\n\n" % (json.dumps(lic, ensure_ascii=False), claims, len(sin_cond))
    cuerpo += "Las canciones SI tienen derechos de autor (son de Community16 LLC); lo que se ofrece es una **licencia gratuita de uso**. Texto propuesto para las paginas y la FAQ:\n\n- ES: «Cancion original de SingVoz con licencia gratuita para tus videos de TikTok, Reels y Shorts: menciona a SingVoz. No se puede vender ni registrar como tuya.»\n- EN: «Original SingVoz song with a free licence for your TikTok, Reels and Shorts videos: credit SingVoz. It cannot be resold or registered as yours.»\n\nPaginas a revisar:\n" + "\n".join("- " + r for r in sin_cond[:40])
    ctx.propuesta("voz_licencias_creadores", "Licencia de uso para creadores: claridad", cuerpo)
    ctx.estado("voz_licencias_creadores", {"paginas_con_claim": claims, "sin_condiciones": len(sin_cond), "ejemplos": sin_cond[:20]})
    return R("%d paginas prometen uso libre; %d sin explicar las condiciones" % (claims, len(sin_cond)), len(sin_cond), 1 if sin_cond else 0, top=("Explicar la licencia en %d paginas que dicen «sin copyright»" % len(sin_cond)) if sin_cond else None)


# ------------------------------------------------------------------ calidad del catalogo
@motor("voz_calidad_musical", "calidad", "Valida cada cancion generada: melodia dentro de lo cantable (1,5 octavas), tempo, compases, patron de bateria, acordes y letras ES/EN con el mismo numero de lineas.")
def voz_calidad_musical(ctx):
    mal = defaultdict(list)
    n = 0
    for s in catalogo(ctx):
        if not completa(s):
            continue
        n += 1
        r = rango(s)
        if r[1] - r[0] > 19:
            mal["melodia_demasiado_ancha"].append(s["id"])
        if r[0] < 40 or r[1] > 88:
            mal["melodia_fuera_de_rango_humano"].append(s["id"])
        if not 55 <= s.get("bpm", 0) <= 180:
            mal["tempo_raro"].append(s["id"])
        if not s.get("chords") or len(s["chords"]) < 3:
            mal["pocos_acordes"].append(s["id"])
        d = s.get("drums") or {}
        if any(len(v) != 16 for v in d.values()):
            mal["bateria_no_16_pasos"].append(s["id"])
        ly = s.get("lyrics") or {}
        if len(ly.get("es", [])) != len(ly.get("en", [])) or not ly.get("es"):
            mal["letras_desiguales"].append(s["id"])
        if any(not x.strip() for l in ("es", "en") for x in ly.get(l, [])):
            mal["lineas_vacias"].append(s["id"])
        if not s.get("title", {}).get("en") or not s.get("title", {}).get("es"):
            mal["sin_titulo_en_un_idioma"].append(s["id"])
    pags = {p.ruta for p in ctx.sitio.paginas()}
    sin_pag = [s["id"] for s in catalogo(ctx) if "canciones/%s.html" % s["id"] not in pags]
    total = sum(len(v) for v in mal.values())
    cuerpo = "Canciones con datos completos revisadas: %d.\n\n" % n + tabla(["Problema", "Canciones", "Ejemplos"], [(k, len(v), ", ".join(v[:4])) for k, v in mal.items()] + [("sin pagina publicada", len(sin_pag), ", ".join(sin_pag[:4]))])
    cuerpo += "\n\nLas canciones con problema no se deberian promocionar en redes hasta corregirlas."
    ctx.propuesta("voz_calidad_musical", "Calidad musical del catalogo", cuerpo, "informe")
    ctx.estado("voz_calidad_musical", {"revisadas": n, "problemas": {k: len(v) for k, v in mal.items()}, "sin_pagina": len(sin_pag), "ejemplos": {k: v[:5] for k, v in mal.items()}})
    return R("%d canciones revisadas; %d problemas (%s)" % (n, total, ", ".join("%s %d" % (k, len(v)) for k, v in list(mal.items())[:3]) or "ninguno"), total + len(sin_pag), 1 if total else 0,
             top=("Corregir %d canciones con problemas de calidad musical" % total) if total > 10 else None)


@motor("voz_repeticion_progresiones", "calidad", "Mide la variedad del catalogo (progresion de acordes, tonalidad, tempo, tema por genero) y avisa cuando una formula se repite demasiado.")
def voz_repeticion_progresiones(ctx):
    cat = [s for s in catalogo(ctx) if completa(s)]
    if not cat:
        return R("sin canciones completas", 0, 0)
    prog = Counter("-".join(s.get("progression", [])) for s in cat)
    claves = Counter("%s %s" % (s.get("key"), s.get("mode")) for s in cat)
    por_gen = defaultdict(Counter)
    for s in cat:
        por_gen[s["genre"]]["-".join(s.get("progression", []))] += 1
    top, n_top = prog.most_common(1)[0]
    share = n_top / len(cat)
    temas_ = Counter((s.get("theme") or {}).get("es") for s in cat)
    bpm = Counter(s.get("bpm", 0) // 10 * 10 for s in cat)
    cuerpo = "Canciones completas: %d. Progresiones distintas: %d. La mas repetida: `%s` (%d %%).\n\n" % (len(cat), len(prog), top, int(share * 100))
    cuerpo += tabla(["Progresion", "Canciones"], prog.most_common(8)) + "\n\n" + tabla(["Tonalidad", "Canciones"], claves.most_common(8)) + "\n\n" + tabla(["Tempo (bloque de 10)", "Canciones"], sorted(bpm.items()))
    cuerpo += "\n\nSi una formula supera el 35 %%, ajustar el generador (nuevas progresiones por genero, mas tonalidades poco usadas: %s)." % ", ".join(k for k in ["C major", "G major", "D minor", "A minor", "F major", "E minor"] if claves[k] == 0)
    ctx.propuesta("voz_repeticion_progresiones", "Variedad musical del catalogo", cuerpo, "informe")
    ctx.estado("voz_repeticion_progresiones", {"canciones": len(cat), "progresiones": len(prog), "mas_repetida": top, "porcentaje": round(share, 2), "temas": dict(temas_)})
    return R("%d progresiones distintas; la mas repetida pesa %d %%" % (len(prog), int(share * 100)), 1 if share > 0.35 else 0, 1 if share > 0.35 else 0, top=("Variar el generador: una progresion supone el %d %% del catalogo" % int(share * 100)) if share > 0.35 else None)


@motor("voz_catalogo_salud", "datos", "Cuadra el catalogo: ids unicos, pagina publicada, entrada en el mapa del sitio y en el RSS (fechas validas), titulos repetidos y contadores de crecimiento.")
def voz_catalogo_salud(ctx):
    cat = catalogo(ctx)
    ids = Counter(s["id"] for s in cat)
    dup = [i for i, c in ids.items() if c > 1]
    pags = {p.ruta for p in ctx.sitio.paginas()}
    sin_pag = [i for i in ids if "canciones/%s.html" % i not in pags]
    sm = leer_texto("sitemap.xml") + leer_texto("sitemap-motores.xml")
    sin_sm = [i for i in ids if ("canciones/%s.html" % i) not in sm]
    rss = leer_texto("feed.xml")
    items = re.findall(r"<item>(.*?)</item>", rss, re.S)
    fechas_mal = [x for x in re.findall(r"<pubDate>([^<]+)</pubDate>", rss) if not re.match(r"^[A-Z][a-z]{2}, \d{2} [A-Z][a-z]{2} \d{4} \d{2}:\d{2}:\d{2} [+-]\d{4}$", x)]
    enl_rss_rotos = [l for l in re.findall(r"<link>https://[^/]+/(canciones/[^<]+)</link>", rss) if l not in pags]
    titulos = Counter((s.get("title") or {}).get("es") for s in cat)
    rep_t = [(t, c) for t, c in titulos.items() if t and c > 1]
    gr = leer_json("data/growth.json", {}) or {}
    cont = gr.get("pages")
    reales = len([p for p in pags if p.startswith("canciones/") and not p.endswith("index.html")])
    desfase = abs((cont or reales) - reales)
    cuerpo = tabla(["Control", "Resultado"], [("canciones en el catalogo", len(ids)), ("ids repetidos", len(dup)), ("sin pagina", len(sin_pag)), ("sin entrada en el mapa del sitio", len(sin_sm)), ("elementos en el RSS", len(items)),
                                              ("fechas del RSS con formato incorrecto", len(fechas_mal)), ("enlaces del RSS a paginas que no existen", len(enl_rss_rotos)), ("titulos en espanol repetidos", len(rep_t)), ("contador de crecimiento vs paginas reales", "%s vs %d" % (cont, reales))])
    ctx.propuesta("voz_catalogo_salud", "Salud del catalogo de canciones", cuerpo, "informe")
    ctx.estado("voz_catalogo_salud", {"canciones": len(ids), "ids_repetidos": dup[:10], "sin_pagina": sin_pag[:10], "sin_mapa": len(sin_sm), "rss_items": len(items), "rss_fechas_mal": len(fechas_mal), "titulos_repetidos": len(rep_t), "desfase_contador": desfase})
    mal = len(dup) + len(sin_pag) + len(fechas_mal) + len(enl_rss_rotos) + (1 if desfase > 5 else 0)
    return R("%d canciones; %d inconsistencias (sin pagina %d, fuera del mapa %d, RSS %d, titulos repetidos %d)" % (len(ids), mal, len(sin_pag), len(sin_sm), len(fechas_mal) + len(enl_rss_rotos), len(rep_t)), mal + len(rep_t), 1 if mal else 0)


# ------------------------------------------------------------------ ventas: SEO por voz, tempo y creadores
@motor("voz_rango_canciones", "negocio", "Calcula el rango real de cada cancion (nota mas grave y mas aguda) y que tipos de voz pueden cantarla comodamente; deja la base para paginas «canciones para voz de tenor».", ventas=True)
def voz_rango_canciones(ctx):
    por = defaultdict(list)
    detalle = {}
    for s in catalogo(ctx):
        if not completa(s):
            continue
        r = rango(s)
        detalle[s["id"]] = {"min": nota(r[0]), "max": nota(r[1]), "span": r[1] - r[0]}
        for v, lo, hi in VOCES:
            if r[0] >= lo and r[1] <= hi:
                por[v].append(s["id"])
    guardar_json("estado/voz_rangos.json", {"fecha": hoy(), "canciones": detalle})
    filas = [(v, VOCES_EN[v], nota(lo) + "-" + nota(hi), len(por[v])) for v, lo, hi in VOCES]
    pags = " ".join(p.titulo.lower() for p in ctx.sitio.paginas())
    cuerpo = tabla(["Voz", "En ingles", "Rango comodo", "Canciones que caben"], filas)
    cuerpo += "\n\nPaginas propuestas (solo las que tienen al menos 15 canciones): " + (", ".join("«Canciones para voz de %s» / «Songs for a %s voice»%s" % (v, VOCES_EN[v], " (ya existe algo parecido)" if v in pags else "") for v, lo, hi in VOCES if len(por[v]) >= 15) or "ninguna todavia") + "\n"
    cuerpo += "Enlace natural: desde la guia «¿Que tipo de voz tengo?» a cada pagina, y del escaner de voz a las canciones de su tipo.\n"
    ctx.propuesta("voz_rango_canciones", "Canciones por tipo de voz", cuerpo)
    ctx.estado("voz_rango_canciones", {"canciones_con_rango": len(detalle), "por_voz": {v: len(x) for v, x in por.items()}})
    mejores = [v for v, lo, hi in VOCES if len(por[v]) >= 15]
    return R("rango de %d canciones; %d tipos de voz con 15+ canciones" % (len(detalle), len(mejores)), len(mejores), len(mejores), top=("Crear paginas «Canciones para voz de %s»" % mejores[0]) if mejores else None)


@motor("voz_dificultad_canciones", "negocio", "Puntua la dificultad de cantar cada cancion (amplitud, saltos, densidad, tempo) y prepara la lista «canciones faciles para empezar» con enlaces reales.", ventas=True)
def voz_dificultad_canciones(ctx):
    pun = []
    for s in catalogo(ctx):
        d = dificultad(s)
        if d is not None:
            pun.append((d, s))
    pun.sort(key=lambda x: x[0])
    niv = Counter(nivel(d) for d, _ in pun)
    faciles = pun[:12]
    guardar_json("estado/voz_dificultad.json", {"fecha": hoy(), "niveles": dict(niv), "faciles": [(s["id"], d) for d, s in faciles]})
    cuerpo = "Canciones puntuadas: %d (faciles %d, medias %d, dificiles %d).\n\n## Candidatas a «Canciones faciles para empezar a cantar»\n" % (len(pun), niv["facil"], niv["media"], niv["dificil"])
    cuerpo += "\n".join("- [%s](%s) · %s · %d BPM · dificultad %s" % ((s.get("title") or {}).get("es"), ctx.sitio.url_de("canciones/%s.html" % s["id"]), s.get("genre_name", {}).get("es"), s.get("bpm"), d) for d, s in faciles)
    cuerpo += "\n\nPagina propuesta: «Canciones faciles para cantar si empiezas» / «Easy songs to sing for beginners». Es una busqueda con intencion clara y sirve de puerta al escaner de voz.\n"
    ctx.propuesta("voz_dificultad_canciones", "Canciones faciles para empezar", cuerpo)
    return R("%d canciones puntuadas; %d faciles para la lista de principiantes" % (len(pun), niv["facil"]), niv["facil"], 1 if niv["facil"] >= 10 else 0, top="Crear la pagina «canciones faciles para empezar a cantar»" if niv["facil"] >= 10 else None)


@motor("voz_bpm_paginas", "negocio", "Agrupa el catalogo por tempo y modo (creadores buscan «base a 120 BPM») y propone paginas por bloque de BPM con el numero real de canciones de cada uno.", ventas=True)
def voz_bpm_paginas(ctx):
    cat = catalogo(ctx)
    bloques = [(60, 80), (80, 100), (100, 120), (120, 140), (140, 181)]
    filas, prop = [], []
    titulos = " ".join(p.titulo.lower() for p in ctx.sitio.paginas())
    for a, b in bloques:
        for modo in ("major", "minor"):
            sel = [s for s in cat if a <= s.get("bpm", 0) < b and s.get("mode") == modo]
            if sel:
                filas.append(("%d-%d BPM" % (a, b - 1), "mayor" if modo == "major" else "menor", len(sel), ", ".join(sorted(Counter(s["genre"] for s in sel), key=lambda g: -sum(1 for s in sel if s["genre"] == g))[:3])))
        tot = sum(1 for s in cat if a <= s.get("bpm", 0) < b)
        if tot >= 20 and ("%d bpm" % a) not in titulos:
            prop.append((a, b - 1, tot))
    cuerpo = tabla(["Tempo", "Modo", "Canciones", "Generos principales"], filas) + "\n\n## Paginas por crear (≥20 canciones y sin pagina)\n"
    cuerpo += "\n".join("- «Bases y canciones originales a %d-%d BPM para cantar» / «Original songs at %d-%d BPM to sing over» (%d canciones)" % (a, b, a, b, t) for a, b, t in prop)
    ctx.propuesta("voz_bpm_paginas", "Paginas por tempo", cuerpo)
    ctx.estado("voz_bpm_paginas", {"bloques": len(filas), "paginas_propuestas": [(a, b, t) for a, b, t in prop]})
    return R("%d paginas por tempo propuestas" % len(prop), len(prop), len(prop), top=("Crear pagina de canciones a %d-%d BPM" % (prop[0][0], prop[0][1])) if prop else None)


@motor("voz_paginas_en_huecos", "negocio", "El publico de TikTok en ingles es el mas grande y las canciones solo tienen pagina en espanol: lista cada cancion sin pagina propia en ingles, con titulo y direccion ya preparados.", ventas=True)
def voz_paginas_en_huecos(ctx):
    cat = catalogo(ctx)
    pags = {p.ruta for p in ctx.sitio.paginas()}
    en_existentes = {p.ruta for p in ctx.sitio.paginas() if p.ruta.startswith("songs/")}
    filas = []
    usados = set()
    for s in sorted(cat, key=lambda s: s.get("date", "") or "", reverse=True):
        te = (s.get("title") or {}).get("en")
        if not te:
            continue
        sl = slug(te)
        base = sl
        i = 2
        while sl in usados:
            sl = "%s-%d" % (base, i)
            i += 1
        usados.add(sl)
        ruta = "songs/%s.html" % sl
        if ruta not in en_existentes:
            filas.append((s["id"], te, (s.get("genre_name") or {}).get("en", ""), s.get("bpm", ""), "songs/%s.html" % sl, "canciones/%s.html" % s["id"]))
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "titulo_en", "genero_en", "bpm", "pagina_en_propuesta", "pagina_es_actual"])
    w.writerows(filas)
    escribir_texto("propuestas/voz_paginas_en_huecos/lista.csv", buf.getvalue())
    ctx.propuesta("voz_paginas_en_huecos", "Canciones sin pagina propia en ingles", "Canciones del catalogo: %d. Paginas en ingles de cancion existentes: %d. Pendientes: %d.\n\nLista completa en `propuestas/voz_paginas_en_huecos/lista.csv` (id, titulo en ingles, genero, bpm, direccion propuesta).\n\nPlantilla de cada pagina: title «{Titulo EN} · Original song to sing | SingVoz» (≤60), h1 con el titulo, letra en ingles ya existente en los datos, hreflang con la pagina en espanol y enlace al escaner de voz. Prioridad: las mas recientes y las 40 con mas enlaces.\n\n%s" % (len(cat), len(en_existentes), len(filas), tabla(["Id", "Titulo EN", "Genero", "BPM", "Pagina EN propuesta"], [f[:5] for f in filas[:30]])))
    ctx.estado("voz_paginas_en_huecos", {"canciones": len(cat), "sin_pagina_en": len(filas), "primeras": [f[4] for f in filas[:10]]})
    return R("%d canciones sin pagina propia en ingles (lista en propuestas/voz_paginas_en_huecos/lista.csv)" % len(filas), len(filas), 1 if filas else 0, top=("Generar paginas de cancion en ingles (%d pendientes)" % len(filas)) if filas else None)


@motor("voz_reto_semanal", "negocio", "Reto semanal de canto para 4 semanas: elige canciones faciles de generos distintos, escribe el texto ES/EN con una sola linea de letra propia y el enlace con UTM.", ventas=True)
def voz_reto_semanal(ctx):
    d = (leer_json("estado/voz_dificultad.json", {}) or {}).get("faciles", [])
    cat = {s["id"]: s for s in catalogo(ctx)}
    elegidas, gens = [], set()
    for i, _ in d:
        s = cat.get(i)
        if s and s["genre"] not in gens and 85 <= s.get("bpm", 0) <= 125 and completa(s):
            elegidas.append(s)
            gens.add(s["genre"])
        if len(elegidas) == 4:
            break
    if len(elegidas) < 4:
        for s in sorted([x for x in cat.values() if completa(x) and 85 <= x.get("bpm", 0) <= 125], key=lambda x: x.get("bpm", 0)):
            if s["genre"] not in gens:
                elegidas.append(s)
                gens.add(s["genre"])
            if len(elegidas) == 4:
                break
    out = []
    lunes = datetime.date.today() + datetime.timedelta(days=(7 - datetime.date.today().weekday()) % 7 or 7)
    for k, s in enumerate(elegidas):
        f = lunes + datetime.timedelta(days=7 * k)
        t = s.get("title") or {}
        linea = ((s.get("lyrics") or {}).get("es") or [""])[0]
        linea_en = ((s.get("lyrics") or {}).get("en") or [""])[0]
        url = utm(ctx.sitio.url_de("canciones/%s.html" % s["id"]), "reto", "reto_semanal")
        out.append("### Semana %d (empieza %s): «%s» / «%s»\n- Reto: canta el estribillo en 15 segundos y sube tu video con la etiqueta #RetoSingVoz\n- ES: «%s» · Canta «%s» gratis y menciona a SingVoz 👉 %s\n- EN: «%s» · Sing \"%s\" free and credit SingVoz 👉 %s\n- Condiciones de uso: licencia gratuita mencionando a SingVoz; sin venta ni registro por terceros\n- Imagen: %s"
                   % (k + 1, f, t.get("es"), t.get("en"), linea, t.get("es"), url, linea_en, t.get("en"), url, LOGO))
    ctx.propuesta("voz_reto_semanal", "Reto semanal de canto (4 semanas)", "\n\n".join(out) if out else "Faltan canciones faciles de generos distintos.")
    ctx.estado("voz_reto_semanal", {"semanas": len(out), "canciones": [s["id"] for s in elegidas]})
    return R("%d semanas de reto preparadas (canciones %s)" % (len(out), ", ".join(s["id"] for s in elegidas)), 0, len(out), top="Revisar el reto semanal antes de publicarlo" if out else None)


@motor("voz_marketplaces_metadatos", "negocio", "Prepara la hoja de metadatos de todo el catalogo (titulo, genero, tempo, tonalidad, animo, duracion estimada, licencia) para tiendas de musica y bancos de sonido.", ventas=True)
def voz_marketplaces_metadatos(ctx):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "titulo_es", "titulo_en", "genero", "bpm", "tonalidad", "modo", "animo_tema", "duracion_estimada_s", "propietario", "licencia_resumen", "pagina"])
    n = 0
    for s in catalogo(ctx):
        bars = s.get("bars")
        dur = round(bars * 4 * 60 / s["bpm"]) if bars and s.get("bpm") else ""
        lic = (s.get("license") or {})
        w.writerow([s["id"], (s.get("title") or {}).get("es", ""), (s.get("title") or {}).get("en", ""), (s.get("genre_name") or {}).get("en", s.get("genre", "")), s.get("bpm", ""), s.get("key", ""), s.get("mode", ""),
                    (s.get("theme") or {}).get("en", ""), dur, lic.get("owner", "Community16 LLC"), "Original; licencia gratuita para redes con credito a SingVoz", ctx.sitio.url_de("canciones/%s.html" % s["id"])])
        n += 1
    escribir_texto("propuestas/voz_marketplaces_metadatos/catalogo.csv", buf.getvalue())
    ctx.propuesta("voz_marketplaces_metadatos", "Metadatos del catalogo para tiendas de musica", "Hoja con %d canciones en `propuestas/voz_marketplaces_metadatos/catalogo.csv`.\n\n**Antes de listar nada (decision del dueno):**\n- Las canciones se sintetizan en el navegador: las tiendas piden archivos de audio; hay que renderizarlos (proceso gratuito pero pendiente).\n- Revisar cada tienda: algunas piden exclusividad o cobran por alta; con la regla «todo gratis» solo valen las de alta gratuita.\n- La licencia actual (gratis para redes con credito) debe ser compatible con la que pida la tienda.\n" % n)
    ctx.estado("voz_marketplaces_metadatos", {"filas": n})
    return R("hoja de metadatos con %d canciones lista para tiendas de musica" % n, 0, 1, top="Decidir si se renderiza el audio para listar el catalogo en tiendas gratuitas de musica")


SEASON = [("navidad", 12, 1, "Navidad y fin de ano", "Christmas and New Year"), ("ano nuevo", 1, 1, "Ano nuevo, propositos", "New year, resolutions"), ("san valentin", 2, 1, "San Valentin / amor", "Valentine's / love"),
          ("primavera", 3, 15, "Primavera y renovacion", "Spring and renewal"), ("verano", 6, 1, "Verano y vacaciones", "Summer and holidays"), ("vuelta", 9, 1, "Vuelta a la rutina", "Back to routine"), ("halloween", 10, 1, "Noche de miedo (Halloween)", "Spooky night (Halloween)")]


@motor("voz_estacional_musical", "negocio", "Temas de temporada para los proximos 120 dias frente a los temas que ya tiene el catalogo y las paginas de tema publicadas; propone que canciones originales generar.", ventas=True)
def voz_estacional_musical(ctx):
    hoy_d = datetime.date.today()
    temas_cat = Counter((s.get("theme") or {}).get("es") for s in catalogo(ctx))
    pags = [p for p in ctx.sitio.paginas() if p.ruta.startswith("canciones-genero/tema-")]
    filas, falta = [], []
    for clave, mes, dia, es, en in SEASON:
        for anio in (hoy_d.year, hoy_d.year + 1):
            f = datetime.date(anio, mes, dia)
            if 0 <= (f - hoy_d).days <= 120 or (clave == "navidad" and (hoy_d - f).days in range(0, 20)):
                cubre_ = sum(c for t, c in temas_cat.items() if t and clave.split()[0] in t.lower())
                filas.append((str(f), es, en, cubre_))
                if cubre_ < 10:
                    falta.append((clave, es, en, f))
                break
    cuerpo = "Temas actuales del catalogo: %s. Paginas de tema publicadas: %d.\n\n" % (", ".join("%s (%d)" % kv for kv in temas_cat.most_common(8)), len(pags)) + tabla(["Fecha", "Tema ES", "Tema EN", "Canciones con ese tema"], filas)
    cuerpo += "\n\n## Para generar (canciones ORIGINALES; nunca villancicos ni canciones conocidas)\n" + "\n".join("- %s: 12 canciones nuevas con tema «%s» y pagina `tema-%s`; publicar 3 semanas antes del %s" % (c, es, slug(c), f) for c, es, en, f in falta)
    ctx.propuesta("voz_estacional_musical", "Temas de temporada para el catalogo", cuerpo)
    ctx.estado("voz_estacional_musical", {"proximas": filas, "temas_sin_cubrir": [c for c, _, _, _ in falta]})
    return R("%d fechas de temporada en 120 dias; %d temas sin canciones" % (len(filas), len(falta)), len(falta), len(falta), top=("Generar canciones de temporada: %s (antes del %s)" % (falta[0][1], falta[0][3])) if falta else None)


# ------------------------------------------------------------------ venta cruzada dentro de la marca (aplica)
@motor("voz_cross_sell_cancion", "negocio", "En cada pagina de cancion anade «Mas canciones de su genero» y el camino al test de voz y a la pagina del genero (todo dentro de SingVoz).", ventas=True, aplica=True)
def voz_cross_sell_cancion(ctx):
    ctx.limite = max(ctx.limite, 150)
    cat = catalogo(ctx)
    gen = {s["id"]: s for s in cat}
    por = defaultdict(list)
    for s in cat:
        por[s["genre"]].append(s)
    pr = ctx.sitio.por_ruta()
    guia_voz = "guias/que-tipo-de-voz-tengo.html" if "guias/que-tipo-de-voz-tengo.html" in pr else None
    cand = [p for p in indexables(ctx) if re.match(r"^canciones/[^/]+\.html$", p.ruta) and p.ruta != "canciones/index.html"]

    def tr(html, p):
        if tiene_marca(html, "xsell") or "Más canciones de" in html:
            return None
        sid = p.ruta.split("/")[-1].replace(".html", "")
        s = gen.get(sid)
        if not s:
            return None
        g = s["genre"]
        pool = [x for x in por[g] if x["id"] != sid]
        if len(pool) < 4:
            return None
        i = int(hashlib.md5(sid.encode()).hexdigest(), 16) % len(pool)
        sel = [pool[(i + k * 7) % len(pool)] for k in range(4)]
        gname = s.get("genre_name") or {"es": g, "en": g}
        gs = GEN_SLUG.get(g, g)
        gi = "canciones-genero/%s/index.html" % gs
        li = "".join('<a href="%s.html"><b data-en="%s">%s</b><br><small>%s · %s BPM</small></a>' % (x["id"], esc((x.get("title") or {}).get("en", "")), esc((x.get("title") or {}).get("es", "")), esc((x.get("genre_name") or {}).get("es", g)), x.get("bpm", "")) for x in sel)
        extra = []
        if gi in pr:
            extra.append('<a href="../canciones-genero/%s/" data-en="All %s songs">Todas las canciones de %s</a>' % (gs, esc(gname.get("en", g)), esc(gname.get("es", g))))
        if guia_voz:
            extra.append('<a href="../%s" data-en="What voice type do I have?">¿Qué tipo de voz tengo?</a>' % guia_voz)
        extra.append('<a href="../#scanner" data-en="Scan my voice free">Escanear mi voz gratis</a>')
        b = bloque_marcado("xsell", '<section style="width:100%%;margin-top:28px"><h2 data-en="More %s songs">Más canciones de %s</h2><div class="list">%s</div><p style="margin-top:12px">%s</p></section>' % (esc(gname.get("en", g)), esc(gname.get("es", g)), li, " · ".join(extra)))
        return insertar_antes(html, "</main>", b)
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    ctx.estado("voz_cross_sell_cancion", {"candidatas": len(cand), "aplicadas_hoy": n})
    return R("%d paginas de cancion con venta cruzada anadida hoy (%d candidatas)" % (n, len(cand)), len(cand), 0)
