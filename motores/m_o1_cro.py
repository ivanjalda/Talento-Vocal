# -*- coding: utf-8 -*-
"""Ola 150 · conversion, redes, correo, captacion y comunidad. Todo lo que sale hacia fuera (redes, correos, mensajes a otros)
es propuesta o borrador: nada se publica ni se envia desde aqui, y todo se queda dentro de este negocio."""
import datetime
import json
import re
from collections import Counter, defaultdict

from base import *
from m_o1_seo import (adulta, cta_url, cubre, indexables, nombre_pagina, semillas, seguras, slug, tabla, tokens)
from m_ventas import FORMATOS, GANCHOS, T, cabecera_ia, frase_titulo, idiomas_activos

LOGO_REGLA = "foto de aspecto real o captura real con el logo de la marca; nada de renders planos ni recortes con borde feo"


def idi(ctx):
    return idiomas_activos(ctx)


def top_paginas(ctx, n=8, lang=None):
    """Paginas fuertes (por enlaces entrantes y contenido), sin categorias para adultos."""
    out = []
    for l in ([lang] if lang else idi(ctx)):
        out += [t for t in temas(ctx, n + 8, l, para_redes=True) if not re.search(r"legal|privacy|privacidad|terms|cookies|404|index\.html$", t["ruta"])][:n]
    return out


def conv_re(ctx):
    return re.compile(ctx.cfg.get("cta_destinos", r"premium|stripe|pro\b"), re.I)


def enlaza_conversion(ctx, p):
    rx = conv_re(ctx)
    return [h for h in p.enlaces if rx.search(h)]


def tu_url(ctx, url, canal, camp):
    return utm(url, canal, camp)


# ------------------------------------------------------------------ CONVERSION
@motor("cro_prueba_ab_real", "conversion", "Prepara pruebas A/B reales de titular y boton en las paginas mas vistas, con regla de reparto, eventos de la analitica propia y criterio de decision.", ventas=True)
def cro_prueba_ab_real(ctx):
    pags = [p for p in indexables(ctx) if not adulta(ctx, p.ruta)]
    inl = inlinks(ctx)
    pags.sort(key=lambda p: (-inl.get(p.ruta, 0), -p.palabras))
    sel = [p for p in pags if p.h1][:8]
    exp = []
    for p in sel:
        base = p.h1[0]
        es = p.lang == "es"
        k = (palabras_clave(base, 2, 4) or [""])[0]
        var = ([base, "%s: empieza gratis hoy" % frase_titulo(base)[:60], "¿Listo para %s? Pruebalo sin coste" % (k or "empezar")] if es
               else [base, "%s: start free today" % frase_titulo(base)[:60], "Ready to %s? Try it at no cost" % (k or "start")])
        exp.append({"pagina": p.ruta, "idioma": p.lang, "variantes_h1": var, "metrica": "clic_premium + registro", "reparto": "50/50 por hash del visitante anonimo",
                    "duracion_min_dias": 14, "decision": "elegir la variante con mas clics_premium/visitas si hay al menos 100 clics en total y la diferencia supera el 20 %"})
    snippet = ("<script>/* Prueba A/B (propuesta): se activa solo con consentimiento y reparte por hash estable */\n"
               "(function(){try{if(localStorage.getItem('c16_cookies')!=='si')return;var k='c16_ab',v=localStorage.getItem(k);\n"
               "if(!v){v=String(Math.floor(Math.random()*2));localStorage.setItem(k,v)}\n"
               "var h=document.querySelector('h1[data-ab]');if(h&&h.dataset['v'+v]){h.textContent=h.dataset['v'+v]}\n"
               "if(window.c16)window.c16.evento('ab_vista',{variante:'v'+v});}catch(e){}})();</script>")
    escribir_texto("propuestas/cro_prueba_ab_real/snippet.html", snippet + "\n")
    guardar_json("estado/ab_plan.json", {"fecha": hoy(), "experimentos": exp, "nota": "Plan de pruebas; nada se aplica sin revision. Eventos: window.c16.evento (analitica propia)."})
    cuerpo = "Plan de %d pruebas. Cada una dura al menos 14 dias y se decide con datos de la analitica propia (consentimiento previo).\n\n" % len(exp)
    cuerpo += "\n".join("### %s\n- Variante A (actual): %s\n- Variante B: %s\n- Variante C: %s\n- Metrica: %s · %s" % (e["pagina"], e["variantes_h1"][0], e["variantes_h1"][1], e["variantes_h1"][2], e["metrica"], e["decision"]) for e in exp)
    cuerpo += "\n\nFragmento listo en `propuestas/cro_prueba_ab_real/snippet.html` (no aplicado)."
    ctx.propuesta("cro_prueba_ab_real", "Pruebas A/B de titular", cuerpo)
    return R("%d pruebas A/B planificadas (plan en estado/ab_plan.json)" % len(exp), 0, len(exp), top="Elegir 1-2 pruebas A/B del plan para activarlas" if exp else None)


@motor("cro_popup_salida", "conversion", "Deja listo (sin aplicar) un aviso de salida accesible que ofrece el iman de captacion de cada seccion, una vez por visitante y semana.", ventas=True)
def cro_popup_salida(ctx):
    iman = ctx.cfg.get("iman") or {}
    es = iman.get("es") or (ctx.cfg.get("cta") or {}).get("es", "")
    en = iman.get("en") or (ctx.cfg.get("cta") or {}).get("en", "")
    destino = {l: cta_url(ctx, l) for l in ("es", "en")}
    js = ("<script>/* Aviso de salida (propuesta, no aplicado): escritorio al salir por arriba; movil al subir rapido. Una vez cada 7 dias. */\n"
          "(function(){var K='c16_salida',T=%s,U=%s;\n"
          "function ya(){try{return Date.now()-Number(localStorage.getItem(K)||0)<6048e5}catch(e){return false}}\n"
          "function ver(){if(ya())return;try{localStorage.setItem(K,Date.now())}catch(e){}\n"
          "var l=/^es/i.test(document.documentElement.lang)?'es':'en';var d=document.createElement('div');d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');\n"
          "d.style.cssText='position:fixed;inset:0;z-index:99990;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;padding:16px';\n"
          "d.innerHTML='<div style=\"background:#fff;color:#111;max-width:420px;width:100%%;border-radius:14px;padding:22px;font:16px/1.4 system-ui\"><p style=\"margin:0 0 14px\">'+T[l]+'</p><a href=\"'+U[l]+'\" style=\"display:inline-block;padding:12px 18px;border-radius:10px;background:#111;color:#fff;text-decoration:none\">OK</a> <button type=\"button\" style=\"padding:12px 18px;border-radius:10px;border:1px solid #111;background:#fff\">%s</button></div>';\n"
          "d.querySelector('button').onclick=function(){d.remove()};document.addEventListener('keydown',function(e){if(e.key==='Escape')d.remove()});document.body.appendChild(d);if(window.c16)window.c16.evento('salida_vista');}\n"
          "document.addEventListener('mouseout',function(e){if(!e.relatedTarget&&e.clientY<8)ver()});\n"
          "var y=0,t=0;addEventListener('scroll',function(){var n=scrollY;if(n<y-120&&Date.now()-t>1500&&n>400)ver();y=n;t=Date.now()},{passive:true});})();</script>"
          % (json.dumps({"es": es, "en": en}, ensure_ascii=False), json.dumps({l: utm(destino[l], "salida", "popup") for l in destino}), "Cerrar / Close"))
    escribir_texto("propuestas/cro_popup_salida/snippet.html", js + "\n")
    inl = inlinks(ctx)
    cand = sorted([p for p in indexables(ctx) if not adulta(ctx, p.ruta) and p.palabras >= 300 and p.ruta not in ctx.cfg.get("portadas", []) and not re.search(r"legal|privac|terms|cookies", p.ruta)], key=lambda p: -inl.get(p.ruta, 0))
    cuerpo = "Aviso de salida listo en `propuestas/cro_popup_salida/snippet.html` (NO aplicado). Reglas: una vez por visitante y semana, se cierra con Escape y con boton, sin cookies de terceros, nunca en legales ni en categorias para adultos.\n\nOferta ES: %s\nOferta EN: %s\n\nPaginas candidatas (las mas enlazadas): %s\n" % (es, en, ", ".join(p.ruta for p in cand[:12]))
    ctx.propuesta("cro_popup_salida", "Aviso de salida con oferta de captacion", cuerpo)
    return R("aviso de salida preparado para %d paginas candidatas" % len(cand), len(cand), 1, top="Decidir si se activa el aviso de salida en las paginas mas vistas" if cand else None)


@motor("cro_cta_arriba", "conversion", "Mide en que punto de cada pagina aparece la primera llamada a la accion; las que la dejan por debajo del 35 % del contenido pierden clics.", ventas=True)
def cro_cta_arriba(ctx):
    rx = conv_re(ctx)
    tarde, sin = [], []
    n = 0
    for p in seguras(ctx, indexables(ctx)):
        if p.palabras < 120 or p.ruta in ctx.cfg.get("portadas", []):
            continue
        h = leer_texto(p.ruta)
        m = re.search(r"(?is)<body.*", h)
        cuerpo = m.group(0) if m else h
        cuerpo = re.sub(r"(?is)<(script|style).*?</\1>", "", cuerpo)
        pos = None
        for a in re.finditer(r'(?is)<a\b[^>]*href=["\']([^"\']+)["\']', cuerpo):
            if rx.search(a.group(1)):
                pos = a.start() / max(1, len(cuerpo))
                break
        n += 1
        if pos is None:
            sin.append(p.ruta)
        elif pos > 0.35:
            tarde.append((round(pos * 100), p.ruta))
    tarde.sort(reverse=True)
    carp = Counter((r.split("/")[0] if "/" in r else "(raiz)") for _, r in tarde)
    carp_sin = Counter((r.split("/")[0] if "/" in r else "(raiz)") for r in sin)
    cuerpo = "Paginas revisadas: %d. Sin llamada a la accion: %d. Con la primera llamada pasado el 35 %%: %d.\n\nPor plantilla (carpeta): demasiado abajo %s; sin llamada %s. Si una carpeta concentra casi todo, es un solo cambio de plantilla, no cientos de arreglos.\n\n" % (n, len(sin), len(tarde), dict(carp.most_common(6)), dict(carp_sin.most_common(6))) + tabla(["% del contenido", "Pagina"], tarde[:30])
    cuerpo += "\n\nSin llamada: " + ", ".join(sin[:30])
    ctx.propuesta("cro_cta_arriba", "Llamada a la accion demasiado abajo", cuerpo)
    ctx.estado("cro_cta_arriba", {"revisadas": n, "sin_cta": len(sin), "cta_tarde": len(tarde), "ejemplos_tarde": tarde[:15], "ejemplos_sin": sin[:15]})
    plant = [k for k, v in (carp + carp_sin).most_common(3)]
    return R("%d paginas sin llamada a la accion y %d con ella demasiado abajo (de %d); plantillas mas afectadas: %s" % (len(sin), len(tarde), n, ", ".join(plant)), len(sin) + len(tarde), 1 if (sin or tarde) else 0,
             top=("Subir la llamada a la accion en la plantilla «%s» (%d paginas)" % (plant[0], (carp + carp_sin)[plant[0]])) if plant and (len(sin) + len(tarde)) > 10 else None)


@motor("cro_friccion_checkout", "conversion", "Revisa el camino hacia el pago: clics desde la portada, precio visible, cancelacion explicita, pago seguro y contacto. Solo lectura; no toca pagos.", ventas=True)
def cro_friccion_checkout(ctx):
    rx_pago = re.compile(r"stripe\.com|checkout|premium|pro\b|#planes|suscrib|subscribe", re.I)
    g = ctx.sitio.grafo()
    pr = ctx.sitio.por_ruta()
    destinos = [p for p in indexables(ctx) if any(rx_pago.search(h) for h in p.enlaces)]
    prof = {}
    cola = ["index.html"] if "index.html" in g else []
    for r in cola:
        prof[r] = 0
    i = 0
    while i < len(cola):
        o = cola[i]
        i += 1
        for d in g.get(o, ()):
            if d not in prof:
                prof[d] = prof[o] + 1
                cola.append(d)
    ds = [prof[p.ruta] for p in destinos if p.ruta in prof]
    minimo = min(ds) if ds else None
    items = {"precio visible": r"[€$]\s?\d|\d+([.,]\d+)?\s?(€|eur|usd|\$)", "cancelacion": r"cancel", "pago seguro": r"stripe|pago seguro|secure payment|secure checkout",
             "contacto": r"mailto:|contacto|contact", "sin tarjeta o prueba": r"sin tarjeta|no credit card|gratis|free|prueba|trial", "devolucion": r"devoluci|reembols|refund"}
    base = [p for p in destinos if p.ruta in ctx.cfg.get("portadas", [])] or destinos[:3]
    estado = {}
    for k, rx in items.items():
        estado[k] = sum(1 for p in destinos if re.search(rx, leer_texto(p.ruta), re.I))
    falta = [k for k, v in estado.items() if v == 0]
    cuerpo = "Paginas con enlace al pago o a los planes: %d. Clics minimos desde la portada: %s.\n\n" % (len(destinos), minimo if minimo is not None else "sin camino")
    cuerpo += tabla(["Elemento de confianza", "Paginas de pago que lo muestran"], list(estado.items()))
    cuerpo += "\n\nFalta en todas: %s.\n\nRegla: precio, cancelacion y quien cobra deben verse junto al boton de pago, en el idioma de la pagina.\n" % (", ".join(falta) or "nada")
    ctx.propuesta("cro_friccion_checkout", "Friccion en el camino al pago", cuerpo)
    ctx.estado("cro_friccion_checkout", {"paginas_con_pago": len(destinos), "clics_minimos": minimo, "elementos": estado, "faltan_en_todas": falta})
    return R("pago a %s clics de la portada; faltan junto al pago: %s" % (minimo, ", ".join(falta) or "nada"), len(falta), 1 if falta else 0,
             top=("Mostrar junto al boton de pago: %s" % ", ".join(falta[:3])) if falta else None)


@motor("cro_garantias_confianza", "conversion", "Inventaria que frases de confianza ya dice la web (cancelacion, pago seguro, privacidad, contacto) y en que paginas con llamada a la accion faltan.", ventas=True)
def cro_garantias_confianza(ctx):
    rasgos = {"cancelacion": r"cancel(a|ar|aci|e|l)", "pago_seguro": r"pago seguro|secure (payment|checkout)|stripe", "privacidad": r"privacidad|privacy", "contacto": r"mailto:|@%s" % re.escape(re.sub(r"^.*@", "", ctx.cfg.get("correo_marca", "x@x"))),
              "gratis_sin_tarjeta": r"sin tarjeta|no credit card|gratis|free"}
    con_cta = [p for p in seguras(ctx, indexables(ctx)) if enlaza_conversion(ctx, p) and p.palabras > 120]
    falta = defaultdict(list)
    frases = {}
    for p in con_cta:
        h = leer_texto(p.ruta)
        t = limpia(h)
        for k, rx in rasgos.items():
            m = re.search(rx, t if k != "contacto" else h, re.I)
            if not m:
                falta[k].append(p.ruta)
            elif k not in frases and k != "contacto":
                a = max(0, m.start() - 60)
                frases[k] = t[a:m.end() + 80]
    filas = [(k, len(v), ", ".join(v[:3])) for k, v in sorted(falta.items(), key=lambda kv: -len(kv[1]))]
    cuerpo = "Paginas con llamada a la accion revisadas: %d.\n\n" % len(con_cta) + tabla(["Rasgo de confianza", "Paginas donde falta", "Ejemplos"], filas)
    cuerpo += "\n\n## Frases que la propia web ya usa (reutilizar tal cual, sin inventar garantias nuevas)\n" + "\n".join("- **%s**: «%s»" % (k, v.strip()) for k, v in frases.items())
    ctx.propuesta("cro_garantias_confianza", "Frases de confianza junto a la llamada a la accion", cuerpo)
    ctx.estado("cro_garantias_confianza", {"paginas_con_cta": len(con_cta), "falta": {k: len(v) for k, v in falta.items()}})
    top_ = max(falta.items(), key=lambda kv: len(kv[1]), default=(None, []))
    return R("%d paginas con llamada a la accion; rasgo que mas falta: %s (%d)" % (len(con_cta), top_[0], len(top_[1])), sum(len(v) for v in falta.values()), 1 if falta else 0)


CANAL_PALABRAS = {"tiktok": ["tiktok"], "instagram": ["instagram", "reels"], "youtube_shorts": ["shorts", "youtube"], "pinterest": ["pinterest"], "facebook": ["facebook"], "telegram": ["telegram"], "x": ["twitter"]}


@motor("cro_landings_canal", "conversion", "Para cada red social elige la pagina de destino que mas habla de esa red (titulo, encabezados, texto) y propone el titular exacto que ve quien llega desde ahi.", ventas=True)
def cro_landings_canal(ctx):
    ps = [p for p in indexables(ctx) if not adulta(ctx, p.ruta) and not re.search(r"legal|privacy|terms|cookies", p.ruta)]
    filas, brief = [], []
    for canal in ctx.cfg.get("canales", []):
        kws = CANAL_PALABRAS.get(canal, [canal])
        mejor, mejor_s = None, 0
        for p in ps:
            cab = (p.titulo + " " + " ".join(p.h1) + " " + " ".join(p.h2[:10])).lower()
            s = sum(3 * cab.count(k) + p.texto.lower().count(k) for k in kws) * (1 if p.palabras >= 200 else 0.5)
            if s > mejor_s:
                mejor, mejor_s = p, s
        dest = mejor.url if mejor else cta_url(ctx, "es")
        filas.append((canal, mejor.ruta if mejor else "(sin pagina propia de la red: usar la de alta)", int(mejor_s), utm(dest, canal, "landing")))
        brief.append("### %s\n- Quien llega: %s\n- Pagina de destino: %s\n- Titular que debe ver: el mismo tema y promesa que el contenido que le trajo, en su idioma%s\n- Una sola accion: %s\n- Enlace: %s" % (
            canal, ctx.cfg.get("audiencia", ""), mejor.ruta if mejor else "(crear una pagina pensada para esta red)", "" if mejor else " (hueco: crear pagina de aterrizaje para %s)" % canal, (ctx.cfg.get("cta") or {}).get("es", ""), utm(dest, canal, "landing")))
    huecos = [f[0] for f in filas if f[1].startswith("(sin")]
    ctx.propuesta("cro_landings_canal", "Pagina de destino por red social", tabla(["Canal", "Mejor pagina", "Puntos de encaje", "Enlace con UTM"], filas) + "\n\n" + "\n\n".join(brief))
    ctx.estado("cro_landings_canal", {"canales": len(filas), "sin_pagina_propia": huecos, "enlaces": [(f[0], f[3]) for f in filas]})
    return R("destino elegido para %d canales; sin pagina propia: %s" % (len(filas), ", ".join(huecos) or "ninguno"), len(huecos), len(filas),
             top=("Crear pagina de aterrizaje para %s" % huecos[0]) if huecos else None)


@motor("cro_upsell_momentos", "conversion", "Mapa de momentos en los que ofrecer el plan de pago dentro de la propia web (sin presionar) y cuantas paginas de cada momento ya lo ofrecen.", ventas=True)
def cro_upsell_momentos(ctx):
    mom = ctx.cfg.get("upsell") or []
    if not mom:
        return R("sin momentos de venta configurados", 0, 0)
    filas, gaps = [], []
    for m in mom:
        rx = re.compile(m["donde"], re.I)
        pg = [p for p in seguras(ctx, indexables(ctx)) if rx.search(p.ruta)]
        con = [p for p in pg if enlaza_conversion(ctx, p)]
        filas.append((m["momento"], len(pg), len(con), "%d %%" % (100 * len(con) // max(1, len(pg)))))
        if pg and len(con) < len(pg) * 0.5:
            gaps.append(m)
    cuerpo = tabla(["Momento", "Paginas", "Con oferta", "Cobertura"], filas) + "\n\n"
    for m in gaps:
        cuerpo += "### %s\n- ES: %s\n- EN: %s\n- Regla: ofrecer beneficio concreto del plan, nunca ocultar lo que ya es gratis.\n\n" % (m["momento"], m["es"], m["en"])
    ctx.propuesta("cro_upsell_momentos", "Momentos para ofrecer el plan de pago", cuerpo)
    ctx.estado("cro_upsell_momentos", {"momentos": len(mom), "con_hueco": [g["momento"] for g in gaps]})
    return R("%d momentos de venta; %d con menos del 50 %% de paginas con oferta" % (len(mom), len(gaps)), len(gaps), len(gaps), top=("Anadir oferta en el momento «%s»" % gaps[0]["momento"]) if gaps else None)


MALOS_BTN = {"enviar", "submit", "click aqui", "click here", "aqui", "here", "mas", "more", "ok", "ver", "send", "continuar", "continue", "siguiente", "next", "go"}


@motor("cro_boton_microcopy", "conversion", "Lee el texto de todos los botones: marca los genericos («Enviar», «Click aqui»), los muy largos y los que no dicen que se obtiene, con alternativas de la propia marca.", ventas=True)
def cro_boton_microcopy(ctx):
    cnt = Counter()
    donde = defaultdict(set)
    for p in indexables(ctx):
        h = leer_texto(p.ruta)
        for m in re.finditer(r'(?is)<(?:button|a)\b[^>]*class=["\'][^"\']*\b(?:btn|button|cta|boton)\b[^"\']*["\'][^>]*>(.*?)</(?:button|a)>', h):
            t = limpia(m.group(1)).strip()
            if t:
                cnt[(t, p.lang)] += 1
                donde[(t, p.lang)].add(p.ruta)
    malos = [(t, l, n) for (t, l), n in cnt.items() if t.lower().strip(" .!") in MALOS_BTN]
    largos = [(t, l, n) for (t, l), n in cnt.items() if len(t.split()) > 6]
    sin_verbo = [(t, l, n) for (t, l), n in cnt.items() if len(t.split()) == 1 and t.lower() not in MALOS_BTN and len(t) < 12 and not re.search(r"[a-z]{3}(ar|er|ir|e|a)$", t.lower())]
    alt = (ctx.cfg.get("cta") or {})
    cuerpo = "Botones distintos: %d.\n\n- Genericos: %d\n- Demasiado largos: %d\n\n" % (len(cnt), len(malos), len(largos))
    cuerpo += tabla(["Texto", "Idioma", "Veces"], malos[:20] + largos[:20])
    cuerpo += "\n\nTextos de la propia marca para sustituirlos: ES «%s» · EN «%s».\n" % (alt.get("es", ""), alt.get("en", ""))
    ctx.propuesta("cro_boton_microcopy", "Textos de los botones", cuerpo)
    ctx.estado("cro_boton_microcopy", {"botones_distintos": len(cnt), "genericos": malos[:20], "largos": largos[:20]})
    return R("%d botones distintos; %d genericos y %d largos" % (len(cnt), len(malos), len(largos)), len(malos) + len(largos), 1 if (malos or largos) else 0)


@motor("cro_formularios_friccion", "conversion", "Cuenta formularios y campos: pide telefono sin necesitarlo, muchos campos, sin autocompletado o sin texto de privacidad cerca.", ventas=True)
def cro_formularios_friccion(ctx):
    forms = []
    for p in indexables(ctx):
        h = leer_texto(p.ruta)
        for m in re.finditer(r"(?is)<form\b([^>]*)>(.*?)</form>", h):
            cuerpo = m.group(2)
            campos = re.findall(r"(?is)<(?:input|select|textarea)\b([^>]*)>", cuerpo)
            vis = [c for c in campos if not re.search(r'type=["\'](hidden|submit|button)', c)]
            tel = any(re.search(r'type=["\']tel|name=["\'][^"\']*(tel|phone|movil)', c, re.I) for c in vis)
            auto = sum(1 for c in vis if "autocomplete" in c)
            priv = bool(re.search(r"privacidad|privacy", limpia(cuerpo), re.I))
            forms.append({"pagina": p.ruta, "campos": len(vis), "telefono": tel, "autocomplete": auto, "privacidad": priv, "id": (re.search(r'id=["\']([^"\']+)', m.group(1)) or [None, ""])[1]})
    muchos = [f for f in forms if f["campos"] > 4]
    tel = [f for f in forms if f["telefono"]]
    sin_priv = [f for f in forms if not f["privacidad"] and f["campos"] > 0]
    cuerpo = "Formularios encontrados: %d.\n\n" % len(forms) + tabla(["Pagina", "Campos", "Telefono", "Autocompletado", "Aviso de privacidad"], [(f["pagina"], f["campos"], "si" if f["telefono"] else "", f["autocomplete"], "si" if f["privacidad"] else "NO") for f in forms[:30]])
    cuerpo += "\n\nRegla: pedir solo correo (y nombre si hace falta), activar autocompletado y poner el aviso de privacidad junto al boton."
    ctx.propuesta("cro_formularios_friccion", "Formularios: campos y friccion", cuerpo)
    ctx.estado("cro_formularios_friccion", {"formularios": len(forms), "con_mas_de_4_campos": len(muchos), "piden_telefono": len(tel), "sin_aviso_privacidad": len(sin_priv)})
    return R("%d formularios; %d con mas de 4 campos, %d piden telefono, %d sin aviso de privacidad" % (len(forms), len(muchos), len(tel), len(sin_priv)), len(muchos) + len(tel) + len(sin_priv), 1 if (muchos or tel or sin_priv) else 0)


# ------------------------------------------------------------------ REDES
HORAS_PRIOR = {"tiktok": [(12, "mediodia"), (18, "tarde"), (21, "noche")], "instagram": [(11, "media manana"), (13, "comida"), (19, "tarde")], "pinterest": [(20, "noche"), (21, "noche"), (14, "tarde")],
               "youtube_shorts": [(15, "tarde"), (17, "tarde"), (19, "tarde")], "facebook": [(13, "comida"), (19, "tarde"), (9, "manana")], "telegram": [(9, "manana"), (20, "noche"), (13, "comida")]}


@motor("soc_mejor_hora", "social", "Elige dia y hora de publicacion por red: con datos medidos si los hay y, si no, con horas de partida por audiencia y huso horario, probando una distinta cada semana.", ventas=True)
def soc_mejor_hora(ctx):
    v = leer_json("data/viralidad.json", {}) or {}
    reg = leer_json("data/viralidad_registro.json", []) or []
    medidas = int(v.get("publicaciones_medidas", 0) or 0)
    horas_medidas = (v.get("puntuaciones") or {}).get("hora", {})
    zonas = ctx.cfg.get("zonas") or {"es": ("Madrid", 1), "en": ("Nueva York", -5)}
    semana = datetime.date.today().isocalendar()[1]
    filas = []
    for canal in ctx.cfg.get("canales", []):
        pr = HORAS_PRIOR.get(canal, [(12, "mediodia"), (19, "tarde")])
        for l, (ciudad, off) in zonas.items():
            if l not in idi(ctx):
                continue
            h_local = pr[semana % len(pr)][0]
            h_utc = (h_local - off) % 24
            filas.append({"canal": canal, "idioma": l, "hora_local": h_local, "ciudad": ciudad, "hora_utc": h_utc, "origen": "datos medidos" if medidas >= 10 else "partida (sin datos medidos aun)"})
    mejor_dato = max(horas_medidas.items(), key=lambda kv: kv[1], default=None) if horas_medidas else None
    cuerpo = "Publicaciones medidas hasta hoy: %d. %s\n\n" % (medidas, "Con datos suficientes se usa la hora medida." if medidas >= 10 else "Con menos de 10 medidas no se decide nada: se prueba una hora distinta cada semana (exploracion).")
    cuerpo += tabla(["Canal", "Idioma", "Hora local", "Ciudad", "Hora UTC", "Origen"], [(f["canal"], f["idioma"], f["hora_local"], f["ciudad"], f["hora_utc"], f["origen"]) for f in filas])
    if mejor_dato:
        cuerpo += "\n\nMejor hora medida hasta ahora: %s UTC (%s puntos)." % mejor_dato
    ctx.propuesta("soc_mejor_hora", "Horario de publicacion por red", cuerpo)
    ctx.estado("soc_mejor_hora", {"medidas": medidas, "registradas": len(reg), "horarios": filas, "mejor_hora_medida": mejor_dato})
    return R("%d horarios propuestos (%s)" % (len(filas), "con datos" if medidas >= 10 else "en exploracion, %d medidas" % medidas), 0, len(filas))


@motor("soc_reciclaje_contenido", "social", "Guarda cada pieza social detectada y propone volver a publicar las de mas de 60 dias con un gancho nuevo; dice cuando sera elegible la primera.", ventas=True)
def soc_reciclaje_contenido(ctx):
    ruta = "estado/soc_piezas.json"
    pz = leer_json(ruta, {"piezas": {}}) or {"piezas": {}}
    p_ = pz["piezas"]
    cal = (leer_json("estado/soc_calendario.json", {}) or {}).get("resultado", {}).get("calendario", [])
    for c in cal:
        k = "%s|%s|%s" % (c.get("canal"), c.get("idioma"), re.sub(r"[?&]utm_[^&]+", "", c.get("enlace", "")))
        p_.setdefault(k, {"primera_vez": hoy(), "canal": c.get("canal"), "idioma": c.get("idioma"), "enlace": c.get("enlace"), "gancho": c.get("gancho")})
    for d in (leer_json("data/social.json", {}) or {}).get("days", []):
        k = "dia|%s" % d.get("date")
        p_.setdefault(k, {"primera_vez": d.get("date", hoy()), "canal": "varios", "idioma": "es/en", "enlace": d.get("url"), "gancho": (d.get("caption") or {}).get("es", "")[:60]})
    hoy_d = datetime.date.today()
    elegibles, proxima = [], None
    for k, v in p_.items():
        try:
            dias = (hoy_d - datetime.date.fromisoformat(v["primera_vez"])).days
        except Exception:
            continue
        if dias >= 60:
            elegibles.append((dias, k, v))
        else:
            f = datetime.date.fromisoformat(v["primera_vez"]) + datetime.timedelta(days=60)
            proxima = f if (proxima is None or f < proxima) else proxima
    elegibles.sort(reverse=True)
    pz["piezas"] = p_
    guardar_json(ruta, pz)
    nuevos = [g for g in GANCHOS.get("es", [])]
    cuerpo = "Piezas registradas: %d. Elegibles para reciclar (mas de 60 dias): %d.%s\n\n" % (len(p_), len(elegibles), "" if elegibles else " La primera sera elegible el %s." % (proxima or "(sin datos)"))
    for i, (d, k, v) in enumerate(elegibles[:10]):
        cuerpo += "- %s (%d dias, %s): nuevo gancho: %s → %s\n" % (k.split("|")[0], d, v.get("canal"), nuevos[i % len(nuevos)].replace("{T}", "tema de la pieza"), v.get("enlace"))
    cuerpo += "\n\nRegla: misma pagina de destino, imagen nueva con %s.\n" % LOGO_REGLA
    ctx.propuesta("soc_reciclaje_contenido", "Piezas para reciclar", cuerpo)
    return R("%d piezas registradas, %d listas para reciclar%s" % (len(p_), len(elegibles), "" if elegibles else " (primera: %s)" % proxima), len(elegibles), len(elegibles))


@motor("soc_videos_cortos_guion_largo", "social", "Convierte las guias con mas contenido en guiones de video de 3 a 5 minutos con capitulos, descripcion y enlace a la guia.", ventas=True, ia=True, freq="semanal")
def soc_videos_cortos_guion_largo(ctx):
    guias = [p for p in seguras(ctx, indexables(ctx)) if re.search(r"(^|/)(guias?|guides?|blog|articulos|learn|aprende)(/|$)", p.ruta) and p.palabras >= 400 and len(p.h2) >= 3]
    guias.sort(key=lambda p: -p.palabras)
    sel = guias[:4] or [p for p in seguras(ctx, indexables(ctx)) if p.palabras >= 600 and len(p.h2) >= 4][:4]
    if not sel:
        return R("sin guias con contenido suficiente", 0, 0)
    out = []
    for p in sel:
        caps = p.h2[:6]
        t = 0
        lin = []
        for i, c in enumerate(["Introduccion"] + caps + ["Siguiente paso"]):
            lin.append("%d:%02d %s" % (t // 60, t % 60, c))
            t += 35 if i in (0, len(caps) + 1) else 40
        out.append("## %s\n- Pagina: %s\n- Duracion estimada: %d:%02d\n- Gancho (0-8 s): %s\n- Capitulos:\n%s\n- Cierre: %s → %s\n- Visual: %s\n" % (
            nombre_pagina(ctx, p), utm(p.url, "youtube", "guion_largo"), t // 60, t % 60, frase_titulo(p.h1[0] if p.h1 else p.titulo), "\n".join("  - " + x for x in lin),
            (ctx.cfg.get("cta") or {}).get(p.lang, ""), cta_url(ctx, p.lang), LOGO_REGLA))
    pr = cabecera_ia(ctx, "Escribe guiones de video de 3-5 minutos (gancho, capitulos con tiempos, cierre) a partir de estas guias reales: %s" % ", ".join(p.ruta for p in sel))
    o, _ = borrador(ctx, "soc_videos_cortos_guion_largo", "Guiones de video largo desde las guias", pr, lambda: "\n".join(out))
    return R("%d guiones de video largo (%s)" % (len(sel), o.split(" ")[0]), 0, len(sel))


@motor("soc_series_contenido", "social", "Define series recurrentes (un dia fijo, un formato fijo) a partir de las secciones reales de la web para que la audiencia sepa cuando volver.", ventas=True)
def soc_series_contenido(ctx):
    sec = Counter()
    ej = {}
    for p in seguras(ctx, indexables(ctx)):
        s = p.ruta.split("/")[0] if "/" in p.ruta else None
        if s and s not in ("en", "legal", "assets", "social") and p.palabras >= 150:
            sec[s] += 1
            ej.setdefault(s, p)
    dias = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
    series = []
    for i, (s, n) in enumerate(sec.most_common(5)):
        p = ej[s]
        series.append({"serie": "Serie «%s»" % s.replace("-", " ").title(), "dia": dias[(i * 2) % 7], "formato": ["video vertical 20 s", "carrusel 6 laminas", "pin vertical", "short 30 s", "mensaje de canal"][i % 5],
                       "origen": "%d paginas en /%s/" % (n, s), "pagina_ejemplo": p.ruta, "gancho": GANCHOS["es"][i % len(GANCHOS["es"])].replace("{T}", frase_titulo(nombre_pagina(ctx, p)))})
    ctx.propuesta("soc_series_contenido", "Series de contenido recurrentes", tabla(["Serie", "Dia", "Formato", "Origen", "Gancho de ejemplo"], [(s["serie"], s["dia"], s["formato"], s["origen"], s["gancho"]) for s in series]) + "\n\nTodas las piezas llevan %s." % LOGO_REGLA)
    ctx.estado("soc_series_contenido", {"series": series})
    return R("%d series semanales propuestas" % len(series), 0, len(series))


@motor("soc_ugc_ideas", "social", "Ideas de contenido de usuarios (retos, historias) con texto de permiso, reglas de moderacion y etiqueta propia, sin pedir nada a cambio.", ventas=True)
def soc_ugc_ideas(ctx):
    u = ctx.cfg.get("ugc") or {}
    ideas = u.get("ideas") or ["Cuenta como empezaste con %s en una historia de 15 segundos" % ctx.marca]
    etiqueta = u.get("etiqueta") or "#%s" % slug(ctx.marca).replace("-", "")
    cuerpo = "Etiqueta propia: **%s**\n\n## Ideas\n%s\n\n## Texto de permiso (para pedir antes de republicar)\n«Hola, nos encanta tu publicacion. ¿Nos das permiso para compartirla en las redes de %s, con tu nombre? Puedes decir que no sin ningun problema.»\n\n## Reglas de moderacion\n%s\n" % (
        etiqueta, "\n".join("- " + i for i in ideas), ctx.marca, "\n".join("- " + r for r in (u.get("reglas") or ["Solo se republica con permiso por escrito.", "Nada con menores identificables ni datos personales.", "Sin contenido de terceros con derechos."])))
    ctx.propuesta("soc_ugc_ideas", "Contenido de usuarios: ideas y reglas", cuerpo)
    ctx.estado("soc_ugc_ideas", {"etiqueta": etiqueta, "ideas": len(ideas)})
    return R("%d ideas de contenido de usuarios con reglas de permiso" % len(ideas), 0, len(ideas))


@motor("soc_bio_enlaces", "social", "Prepara los 4-5 enlaces de la biografia de cada red (con UTM propio) y comprueba que cada destino existe y se puede indexar.", ventas=True)
def soc_bio_enlaces(ctx):
    pr = ctx.sitio.por_ruta()
    top = top_paginas(ctx, 4, ctx.cfg.get("idioma_base", "es"))
    base = [{"texto": (ctx.cfg.get("cta") or {}).get("es", "Entrar"), "url": cta_url(ctx, "es")}] + [{"texto": frase_titulo(t["titulo"])[:40], "url": t["url"]} for t in top]
    res, rotos = {}, []
    for canal in ctx.cfg.get("canales", []):
        enl = []
        for b in base[:5]:
            u = utm(b["url"], canal, "bio")
            r = ctx.sitio.resolver("index.html", b["url"])
            ok = bool(r is not None and (ctx.sitio.normaliza(r) or r == "" or "#" in b["url"]))
            if r is not None and not ok:
                rotos.append((canal, b["url"]))
            enl.append({"texto": b["texto"], "url": u, "existe": ok})
        res[canal] = enl
    guardar_json("estado/soc_bio_enlaces.json", {"fecha": hoy(), "enlaces": res})
    cuerpo = "".join("### %s\n%s\n\n" % (c, "\n".join("- %s → %s%s" % (e["texto"], e["url"], "" if e["existe"] else " (DESTINO NO ENCONTRADO)") for e in v)) for c, v in res.items())
    ctx.propuesta("soc_bio_enlaces", "Enlaces de biografia por red", cuerpo)
    return R("%d redes con enlaces de biografia; %d destinos rotos" % (len(res), len(rotos)), len(rotos), len(res))


@motor("soc_pinterest_tableros", "social", "Disena los tableros de Pinterest a partir de las secciones reales (nombre con palabra clave, descripcion) y comprueba que las paginas tienen datos para pines enriquecidos.", ventas=True)
def soc_pinterest_tableros(ctx):
    sec = defaultdict(list)
    for p in seguras(ctx, indexables(ctx)):
        s = p.ruta.split("/")[0] if "/" in p.ruta else None
        if s and s not in ("en", "legal", "assets") and p.palabras >= 150:
            sec[(s, p.lang)].append(p)
    tableros, sinrich = [], []
    for (s, l), pgs in sorted(sec.items(), key=lambda kv: -len(kv[1]))[:8]:
        kw = ", ".join(palabras_clave(" ".join(p.titulo for p in pgs[:30]), 6, 4))
        tableros.append((s, l, len(pgs), kw))
        sinrich += [p.ruta for p in pgs[:40] if not (p.og.get("og:title") and p.og.get("og:image") and p.og.get("og:description"))]
    cuerpo = tabla(["Seccion", "Idioma", "Paginas", "Palabras clave del tablero"], tableros)
    cuerpo += "\n\nPines enriquecidos: %d paginas sin og:title/description/image completos (se necesitan para que Pinterest muestre titulo y descripcion).\n\nCada pin: %s; titulo hasta 100 caracteres; enlace con UTM.\n" % (len(sinrich), FORMATOS["pinterest"])
    ctx.propuesta("soc_pinterest_tableros", "Tableros de Pinterest", cuerpo)
    ctx.estado("soc_pinterest_tableros", {"tableros": len(tableros), "paginas_sin_datos_para_pin_enriquecido": len(sinrich)})
    return R("%d tableros propuestos; %d paginas sin datos para pin enriquecido" % (len(tableros), len(sinrich)), len(sinrich), len(tableros))


@motor("soc_youtube_seo", "social", "Plantillas de titulo, descripcion con capitulos, listas de reproduccion y pantalla final para YouTube, con las palabras clave reales del negocio.", ventas=True)
def soc_youtube_seo(ctx):
    kw = {l: semillas(ctx, l)[:5] for l in idi(ctx)}
    top = top_paginas(ctx, 5)
    listas = [(l, s) for l in idi(ctx) for s in kw[l][:3]]
    cuerpo = "## Listas de reproduccion\n" + "\n".join("- [%s] %s" % (l, s.title()) for l, s in listas)
    cuerpo += "\n\n## Plantilla de descripcion\n```\n{Resumen en 2 lineas con la palabra clave principal}\n\n00:00 Introduccion\n00:20 {Capitulo 1}\n...\n\n▶ %s: {URL con utm_source=youtube&utm_medium=social&utm_campaign=video}\n\nSuscribete para mas. #{palabra_clave} #%s\n```\n" % (ctx.marca, slug(ctx.marca).replace("-", ""))
    cuerpo += "\n## Titulos (maximo 70 caracteres)\n" + "\n".join("- %s" % corto(frase_titulo(t["titulo"]), 70) for t in top)
    cuerpo += "\n\n## Pantalla final\nUn video relacionado + enlace a %s. Miniaturas: %s.\n" % (cta_url(ctx, "es"), LOGO_REGLA)
    ctx.propuesta("soc_youtube_seo", "YouTube: SEO de canal", cuerpo)
    return R("%d listas de reproduccion y %d titulos propuestos" % (len(listas), len(top)), 0, len(listas))


# ------------------------------------------------------------------ CORREO (solo borradores; nunca se envia desde aqui)
FIRMA_LEGAL = {"es": "Recibes este correo porque te suscribiste en {web}. Puedes darte de baja en un clic. {titular}, {direccion}.",
               "en": "You are receiving this email because you subscribed at {web}. You can unsubscribe in one click. {titular}, {direccion}."}


def pie(ctx, l):
    return FIRMA_LEGAL[l].format(web=ctx.sitio.web, titular=ctx.cfg.get("titular", "Community16 LLC"), direccion=ctx.cfg.get("direccion_legal", "500 4th St NW, Suite 102 #1327, Albuquerque, NM 87102, USA"))


@motor("mail_segmentos", "email", "Define los segmentos de Brevo (idioma, interes, actividad, plan) y los atributos que hay que guardar al alta, como borrador importable.", ventas=True)
def mail_segmentos(ctx):
    sec = Counter((p.ruta.split("/")[0]) for p in seguras(ctx, indexables(ctx)) if "/" in p.ruta and p.palabras >= 150)
    intereses = [s for s, _ in sec.most_common(6) if s not in ("en", "legal", "assets")]
    segs = [{"nombre": "Idioma ES", "filtro": "LANG = es"}, {"nombre": "Idioma EN", "filtro": "LANG = en"}, {"nombre": "Nuevos 7 dias", "filtro": "SIGNUP_DATE >= hoy-7"},
            {"nombre": "Inactivos 30 dias", "filtro": "ultima apertura o clic hace mas de 30 dias"}, {"nombre": "Plan de pago", "filtro": "PLAN = pro/premium"}, {"nombre": "Gratis con alta actividad", "filtro": "PLAN = free Y 3+ clics en 14 dias"}]
    segs += [{"nombre": "Interes: %s" % i, "filtro": "INTEREST contiene %s" % i} for i in intereses]
    attrs = ["LANG (texto)", "INTEREST (texto)", "SOURCE (texto: canal UTM)", "PLAN (texto)", "SIGNUP_DATE (fecha)"]
    cuerpo = "Atributos a guardar en el alta (solo con consentimiento): %s\n\n" % ", ".join(attrs) + tabla(["Segmento", "Filtro"], [(s["nombre"], s["filtro"]) for s in segs])
    cuerpo += "\n\nNota: es un borrador para crear en Brevo; no se importa ni se envia nada desde este motor."
    ctx.propuesta("mail_segmentos", "Segmentos de Brevo", cuerpo)
    ctx.estado("mail_segmentos", {"segmentos": segs, "atributos": attrs})
    return R("%d segmentos definidos (%d por interes)" % (len(segs), len(intereses)), 0, len(segs))


SPAM = r"100\s?%|garantizad|gana dinero|urgente|ultima oportunidad|haz clic aqui|click here|act now|free money|!!!|\$\$\$|compra ya"


@motor("mail_pruebas_asunto", "email", "Para los correos clave (bienvenida, reactivacion, boletin) propone 4 asuntos por idioma con su preheader y descarta los que parecen spam o pasan de 45 caracteres.", ventas=True)
def mail_pruebas_asunto(ctx):
    top = top_paginas(ctx, 3)
    filas = []
    for l in idi(ctx):
        t = frase_titulo(top[0]["titulo"]) if top else ctx.marca
        mk = ctx.marca
        base = {"es": [("bienvenida", ["Bienvenido a %s" % mk, "Tu primer paso en %s" % mk, "¿Por donde empezamos?", "3 cosas que puedes hacer hoy"]),
                       ("reactivacion", ["Te echamos de menos en %s" % mk, "Lo nuevo desde tu ultima visita", "¿Seguimos donde lo dejaste?", "Algo nuevo te espera"]),
                       ("boletin", ["Esta semana en %s" % mk, "Lo mas leido: %s" % t[:24], "5 minutos para mejorar", "Guarda este correo"])],
                "en": [("welcome", ["Welcome to %s" % mk, "Your first step at %s" % mk, "Where do we start?", "3 things to do today"]),
                       ("win-back", ["We miss you at %s" % mk, "What's new since your last visit", "Pick up where you left off?", "Something new is waiting"]),
                       ("newsletter", ["This week at %s" % mk, "Most read: %s" % t[:24], "5 minutes to get better", "Save this email"])]}[l]
        for tipo, asuntos in base:
            for a in asuntos:
                ok = len(a) <= 45 and not re.search(SPAM, a, re.I)
                filas.append((l, tipo, a, len(a), "ok" if ok else "revisar"))
    cuerpo = tabla(["Idioma", "Correo", "Asunto", "Largo", "Estado"], filas) + "\n\nPlan de prueba: enviar 2 asuntos a mitades iguales de la lista; gana el de mas aperturas tras 24 h si hay al menos 200 envios por mitad; si la lista es menor, probar un asunto distinto en cada envio y comparar.\n"
    ctx.propuesta("mail_pruebas_asunto", "Pruebas de asunto de correo", cuerpo)
    ctx.estado("mail_pruebas_asunto", {"asuntos": len(filas), "a_revisar": sum(1 for f in filas if f[4] != "ok")})
    return R("%d asuntos propuestos; %d a revisar" % (len(filas), sum(1 for f in filas if f[4] != "ok")), 0, len(filas))


@motor("mail_onboarding_7dias", "email", "Secuencia de bienvenida de 5 correos en 7 dias (valor primero, una sola accion por correo) con pie legal, en cada idioma. Borrador; no se envia.", ventas=True, ia=True, freq="semanal")
def mail_onboarding_7dias(ctx):
    top = top_paginas(ctx, 5)
    pasos = {"es": [(0, "Bienvenido a %s" % ctx.marca, "Esto es lo que puedes hacer hoy"), (1, "Tu primer paso", "Una accion de 2 minutos"), (3, "Lo que mas usa la gente", "Una pagina que te ahorra tiempo"),
                    (5, "Una pregunta rapida", "Cuentanos que buscas y te orientamos"), (7, "Siguiente nivel", "Lo que incluye el plan de pago, sin presion")],
             "en": [(0, "Welcome to %s" % ctx.marca, "Here is what you can do today"), (1, "Your first step", "A 2-minute action"), (3, "What people use the most", "A page that saves you time"),
                    (5, "One quick question", "Tell us what you need and we will point you in the right direction"), (7, "Next level", "What the paid plan includes, no pressure")]}
    out = []
    for l in idi(ctx):
        out.append("## Secuencia [%s]\n" % l)
        for i, (d, asunto, pre) in enumerate(pasos[l]):
            t = top[i % len(top)] if top else {"url": ctx.sitio.web, "titulo": ctx.marca}
            out.append("### Dia %d · Asunto: %s\nPreheader: %s\nCuerpo: 3 frases con valor real. Boton unico → %s\n%s\n" % (d, asunto, pre, utm(t["url"], "email", "onboarding_d%d" % d), pie(ctx, l)))
    pr = cabecera_ia(ctx, "Redacta una secuencia de bienvenida de 5 correos (dias 0,1,3,5,7), una sola accion por correo, sin promesas ni urgencia falsa, con pie legal y baja en un clic.")
    o, _ = borrador(ctx, "mail_onboarding_7dias", "Secuencia de bienvenida de 7 dias", pr, lambda: "\n".join(out))
    return R("secuencia de 5 correos por idioma (%s)" % o.split(" ")[0], 0, 5 * len(idi(ctx)), top="Revisar y activar la secuencia de bienvenida en Brevo")


@motor("mail_estacional_campanas", "email", "Redacta el correo de cada fecha clave de los proximos 120 dias (de la agenda estacional del negocio) con asunto, preheader, cuerpo corto y enlace.", ventas=True)
def mail_estacional_campanas(ctx):
    hoy_d = datetime.date.today()
    prox = []
    for e in ctx.cfg.get("estacional", []):
        for anio in (hoy_d.year, hoy_d.year + 1):
            try:
                f = datetime.date(anio, e["mes"], e["dia"])
            except ValueError:
                continue
            if 0 <= (f - hoy_d).days <= 120:
                prox.append((f, e))
    prox.sort(key=lambda x: x[0])
    out = []
    for f, e in prox[:4]:
        for l in idi(ctx):
            envio = f - datetime.timedelta(days=3)
            out.append("### %s [%s] · enviar el %s\n- Asunto: %s\n- Preheader: %s\n- Cuerpo: un parrafo de contexto + 3 enlaces utiles de la web + un boton → %s\n- %s" % (
                e.get(l, e.get("es")), l, envio, corto(e.get(l, e.get("es")), 45), (ctx.cfg.get("propuesta") or {}).get(l, "")[:90], utm(cta_url(ctx, l), "email", "estacional_%s" % f.strftime("%m%d")), pie(ctx, l)))
    ctx.propuesta("mail_estacional_campanas", "Campanas por fechas clave", "\n\n".join(out) if out else "No hay fechas clave en los proximos 120 dias.")
    ctx.estado("mail_estacional_campanas", {"fechas": [(str(f), e.get("es")) for f, e in prox], "borradores": len(out)})
    return R("%d fechas clave en 120 dias; %d borradores" % (len(prox), len(out)), 0, len(out))


@motor("mail_borradores_calidad", "email", "Revisa todos los borradores de correo de las propuestas: palabras de spam, mayusculas, signos de exclamacion, promesas prohibidas, pie legal y baja.", ventas=True)
def mail_borradores_calidad(ctx):
    import os
    d = os.path.join(RAIZ, "propuestas")
    filas = []
    prohib = ctx.cfg.get("prohibido_regex")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not f.startswith("mail_") or f in ("mail_borradores_calidad.md",) or not f.endswith(".md"):
            continue
        t = leer_texto("propuestas/" + f)
        letras = [c for c in t if c.isalpha()]
        mayus = sum(1 for c in letras if c.isupper()) / max(1, len(letras))
        probs = []
        if re.search(SPAM, t, re.I):
            probs.append("palabras de spam")
        if t.count("!") > 12:
            probs.append("demasiadas exclamaciones")
        if mayus > 0.12:
            probs.append("muchas mayusculas")
        if prohib and re.search(prohib, t, re.I):
            probs.append("promesa prohibida")
        if f not in ("mail_asuntos.md", "mail_segmentos.md", "mail_pruebas_asunto.md") and not re.search(r"baja|unsubscribe|darte de baja|opt-out", t, re.I):
            probs.append("sin baja ni pie legal")
        filas.append((f, "%.0f %%" % (mayus * 100), ", ".join(probs) or "ok"))
    mal = [f for f in filas if f[2] != "ok"]
    ctx.propuesta("mail_borradores_calidad", "Calidad de los borradores de correo", tabla(["Borrador", "Mayusculas", "Resultado"], filas))
    ctx.estado("mail_borradores_calidad", {"revisados": len(filas), "con_problemas": [f[0] for f in mal]})
    return R("%d borradores de correo revisados, %d con problemas" % (len(filas), len(mal)), len(mal), 1 if mal else 0, top=("Corregir %d borradores de correo antes de usarlos" % len(mal)) if mal else None)


# ------------------------------------------------------------------ CAPTACION
@motor("captacion_directorios", "captacion", "Seguimiento de directorios gratuitos donde dar de alta la marca (estado persistente) con el texto de la ficha ya preparado en ambos idiomas.", ventas=True)
def captacion_directorios(ctx):
    lista = ctx.cfg.get("directorios") or []
    ruta = "estado/directorios.json"
    est = leer_json(ruta, {"directorios": {}}) or {"directorios": {}}
    for d in lista:
        est["directorios"].setdefault(d["nombre"], {"estado": "pendiente", "url": d["url"], "nota": d.get("nota", "")})
    guardar_json(ruta, est)
    pend = [(n, v) for n, v in est["directorios"].items() if v["estado"] == "pendiente"]
    prop = ctx.cfg.get("propuesta") or {}
    ficha = "Nombre: %s\nWeb: %s\nLema ES: %s\nLema EN: %s\nDescripcion corta (<=160): %s\nLogo: %s\nCorreo de contacto: %s\n" % (
        ctx.marca, ctx.sitio.web, corto(prop.get("es", ""), 60), corto(prop.get("en", ""), 60), corto(prop.get("en", ""), 160), ctx.cfg.get("logo_url", ""), ctx.cfg.get("correo_marca", ""))
    cuerpo = "Estado: %d pendientes de %d. Para marcar uno como hecho, cambiar su estado a «enviado» o «publicado» en `estado/directorios.json`.\n\n" % (len(pend), len(est["directorios"]))
    cuerpo += tabla(["Directorio", "Estado", "Nota"], [(n, v["estado"], v.get("nota", "")) for n, v in est["directorios"].items()]) + "\n\n## Ficha lista para pegar\n```\n%s```\n" % ficha
    cuerpo += "\nSolo se usan directorios con alta gratuita; si piden pago, se descarta. Antes de enviar se comprueba que la ficha no promete lo que la web no ofrece."
    ctx.propuesta("captacion_directorios", "Directorios gratuitos: seguimiento y ficha", cuerpo)
    return R("%d directorios en seguimiento, %d pendientes" % (len(est["directorios"]), len(pend)), len(pend), min(5, len(pend)), top=("Dar de alta en «%s»" % pend[0][0]) if pend else None)


@motor("captacion_colaboradores", "captacion", "Define tipos de colaboradores reales del sector, como encontrarlos con busquedas publicas y un mensaje corto de colaboracion con beneficio para ambos.", ventas=True, ia=True, freq="semanal")
def captacion_colaboradores(ctx):
    tipos = list(dict.fromkeys((ctx.cfg.get("alianzas") or []) + (ctx.cfg.get("backlinks") or [])))
    sal = []
    for t in tipos[:8]:
        q = '"%s" %s' % (t, (semillas(ctx, "es") or [""])[0])
        sal.append("### %s\n- Busqueda publica: `%s` y `%s`\n- Que se ofrece: contenido o dato propio que les sirva, sin coste y con credito claro\n- Mensaje (ES): «Hola, soy del equipo de %s. Vi vuestro trabajo en %s y hemos preparado %s que podria interesar a vuestra audiencia. Si os encaja, os lo compartimos sin compromiso.»\n- Mensaje (EN): «Hi, I'm from the %s team. I liked your work on %s and we prepared %s that your audience might enjoy. Happy to share it, no strings attached.»\n- Seguimiento: una sola respuesta de cortesia a la semana; si no contestan, se cierra" % (
            t, q, q.replace('"', ""), ctx.marca, t, (ctx.cfg.get("prensa") or ["un recurso propio"])[0][:70], ctx.marca, t, (ctx.cfg.get("prensa") or ["a resource of ours"])[0][:70]))
    pr = cabecera_ia(ctx, "Prepara una lista de tipos de colaboradores y un mensaje corto de colaboracion honesto, con beneficio mutuo y sin spam, para estos tipos: %s" % ", ".join(tipos))
    o, _ = borrador(ctx, "captacion_colaboradores", "Colaboradores: tipos, busquedas y mensajes", pr, lambda: "Solo negocios y creadores publicos; nunca personas privadas ni listas compradas.\n\n" + "\n\n".join(sal))
    return R("%d tipos de colaborador con mensaje (%s)" % (len(tipos), o.split(" ")[0]), 0, len(tipos))


@motor("captacion_podcasts", "captacion", "Preparacion para aparecer como invitado en podcasts del sector: temas con datos propios, 3 angulos de propuesta y ficha de presentacion.", ventas=True, ia=True, freq="semanal")
def captacion_podcasts(ctx):
    top = top_paginas(ctx, 5)
    n = len([p for p in indexables(ctx)])
    angulos = ["Lo que hemos aprendido con %d paginas y cientos de visitas: datos reales" % n, "Como %s ayuda a %s" % (ctx.marca, ctx.cfg.get("audiencia", "su publico")), "Errores comunes de %s y como evitarlos" % ((semillas(ctx, "es") or ["este tema"])[0])]
    cuerpo = "## Ficha de invitado\n- Marca: %s (%s)\n- Presentacion (50 palabras): %s\n- Temas: %s\n\n## Angulos de propuesta\n%s\n\n## Donde buscar\nBuscar en directorios publicos de podcasts programas del sector y revisar si aceptan invitados; proponer solo si el tema encaja con su audiencia.\n\n## Mensaje\n«Hola, escucho vuestro programa y creo que a vuestra audiencia le interesaria %s. Os paso una ficha con datos propios; si os encaja, encantados de hablar.»\n" % (
        ctx.marca, ctx.sitio.web, (ctx.cfg.get("propuesta") or {}).get("es", ""), ", ".join(frase_titulo(t["titulo"]) for t in top[:4]), "\n".join("- " + a for a in angulos), angulos[1])
    pr = cabecera_ia(ctx, "Escribe una ficha de invitado y 3 angulos de propuesta para podcasts del sector, solo con datos reales.")
    o, _ = borrador(ctx, "captacion_podcasts", "Podcasts: ficha de invitado y angulos", pr, lambda: cuerpo)
    return R("ficha de invitado y 3 angulos (%s)" % o.split(" ")[0], 0, 3)


@motor("captacion_embed_insignias", "captacion", "Prepara una insignia o bloque para que otros sitios enlacen a la marca (con texto honesto) y comprueba que el logo y el destino existen.", ventas=True)
def captacion_embed_insignias(ctx):
    logo = ctx.cfg.get("logo_url", "")
    r = ctx.sitio.resolver("index.html", logo) if logo else None
    existe = bool(r and ctx.sitio.normaliza(r))
    textos = ctx.cfg.get("insignia") or {"es": "Hecho con %s" % ctx.marca, "en": "Made with %s" % ctx.marca}
    html = {l: '<a href="%s" style="display:inline-flex;align-items:center;gap:8px;padding:8px 12px;border:1px solid #ccc;border-radius:10px;font:14px system-ui;color:#111;text-decoration:none"><img src="%s" alt="%s" width="24" height="24"> %s</a>' % (utm(ctx.sitio.web + "/", "insignia", "backlink"), logo, esc(ctx.marca), esc(textos.get(l, textos["es"]))) for l in idi(ctx)}
    escribir_texto("propuestas/captacion_embed_insignias/insignia.html", "\n".join("<!-- %s -->\n%s" % (l, h) for l, h in html.items()) + "\n")
    cuerpo = "Insignia lista en `propuestas/captacion_embed_insignias/insignia.html`. Logo: %s (%s). Se ofrece como opcion a quien quiera citar la marca; nunca se obliga ni se promete nada a cambio.\n\n%s" % (logo, "existe en el repositorio" if existe else "NO se encuentra en el repositorio", "\n\n".join(h for h in html.values()))
    ctx.propuesta("captacion_embed_insignias", "Insignia para que enlacen a la marca", cuerpo)
    return R("insignia preparada en %d idiomas (logo %s)" % (len(html), "ok" if existe else "no encontrado"), 0 if existe else 1, 1)


@motor("com_respuestas_resenas", "comunidad", "Plantillas de respuesta a resenas de 1 a 5 estrellas y a casos delicados de la marca, en el tono del negocio y sin discutir nunca en publico.", ventas=True)
def com_respuestas_resenas(ctx):
    mk = ctx.marca
    correo = ctx.cfg.get("correo_marca", "")
    casos = ctx.cfg.get("resenas_casos") or {}
    base = {"es": {5: "¡Gracias por tu valoracion! Nos alegra mucho que %s te sirva. Si hay algo que quieras que mejoremos, escribenos a %s." % (mk, correo),
                   4: "Gracias por tu opinion. Nos encantaria saber que te faltó para las 5 estrellas: escribenos a %s." % correo,
                   3: "Gracias por contarlo. Queremos mejorar: cuentanos que paso en %s y lo revisamos." % correo,
                   2: "Lamentamos que no haya sido una buena experiencia. Escribenos a %s con el detalle y lo miramos personalmente." % correo,
                   1: "Sentimos mucho lo ocurrido. Escribenos a %s y lo resolvemos cuanto antes." % correo},
            "en": {5: "Thank you for your rating! We're glad %s is working for you. If there's anything to improve, write to %s." % (mk, correo),
                   4: "Thanks for your feedback. We'd love to know what kept it from 5 stars: write to %s." % correo,
                   3: "Thanks for telling us. We want to improve: tell us what happened at %s and we'll look into it." % correo,
                   2: "We're sorry it wasn't a good experience. Write to %s with the details and we'll look at it personally." % correo,
                   1: "We're very sorry. Write to %s and we'll fix it as soon as possible." % correo}}
    cuerpo = "".join("### %s\n%s\n\n" % (l, "\n".join("- %d estrellas: %s" % (k, v) for k, v in sorted(d.items(), reverse=True))) for l, d in base.items() if l in idi(ctx))
    if casos:
        cuerpo += "## Casos delicados de la marca\n" + "\n".join("- **%s**: %s" % (k, v) for k, v in casos.items()) + "\n"
    cuerpo += "\nReglas: responder en menos de 48 h, nunca discutir en publico, no ofrecer nada a cambio de cambiar una valoracion, no inventar resenas.\n"
    ctx.propuesta("com_respuestas_resenas", "Respuestas a resenas", cuerpo)
    ctx.estado("com_respuestas_resenas", {"plantillas": 10, "casos_especiales": list(casos)})
    return R("%d plantillas de respuesta a resenas y %d casos especiales" % (5 * len(idi(ctx)), len(casos)), 0, 1)
