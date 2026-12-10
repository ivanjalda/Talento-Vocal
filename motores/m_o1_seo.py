# -*- coding: utf-8 -*-
"""Ola 150 · SEO y calidad tecnica. Cada motor trabaja solo con las paginas y datos de este repositorio.
Los que cambian la web (aplica=True) solo hacen cambios aditivos o de recorte seguro y pasan la puerta de calidad."""
import datetime
import json
import re
import subprocess
import threading
import unicodedata
from collections import Counter, defaultdict

from base import *

_L = threading.Lock()


# ------------------------------------------------------------------ utilidades comunes de la ola 150
def indexables(ctx):
    """Paginas con contenido real: sin alias de redireccion y sin noindex (se calcula una sola vez por vuelta)."""
    with _L:
        c = getattr(ctx, "_o1_idx", None)
        if c is None:
            c = [p for p in ctx.sitio.paginas() if not getattr(p, "redireccion", False) and not es_noindex(p)]
            ctx._o1_idx = c
        return c


def adulta(ctx, texto):
    """True si la ruta o el texto pertenece a una categoria para adultos que nunca se promociona (campo evitar_en_redes)."""
    pat = ctx.cfg.get("evitar_en_redes")
    return bool(pat and re.search(pat, texto or "", re.I))


def seguras(ctx, paginas):
    """Paginas aptas para redes, correo y bloques de portada: sin categorias para adultos ni titulo/descripcion que hablen de ellas."""
    pal = ctx.cfg.get("adultas_palabras")
    rx = re.compile(pal, re.I) if pal else None
    return [p for p in paginas if not adulta(ctx, p.ruta) and not (rx and rx.search(" ".join([p.titulo or "", p.desc or ""])))]


def slug(t):
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def tabla(cab, filas):
    out = ["| " + " | ".join(cab) + " |", "|" + "---|" * len(cab)]
    for f in filas:
        out.append("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in f) + " |")
    return "\n".join(out)


def nombre_pagina(ctx, p):
    return (p.h1[0] if p.h1 else sin_marca(p.titulo, ctx.marca)) or p.ruta


def tokens(t, minimo=3):
    t = unicodedata.normalize("NFKD", (t or "").lower()).encode("ascii", "ignore").decode()
    return [w for w in re.findall(r"[a-z0-9]{%d,}" % minimo, t) if w not in STOP_O1]


STOP_O1 = {"para", "como", "que", "con", "the", "and", "for", "del", "los", "las", "una", "uno", "por", "how", "what", "can", "you", "your", "online", "mas", "una"}


def cubre(ctx, consulta, paginas):
    """Fraccion de las palabras de la consulta que aparecen en el titulo/h1/h2 de la mejor pagina, y esa pagina."""
    tk = set(tokens(consulta))
    if not tk:
        return 0, None
    mejor = (0, None)
    for p in paginas:
        cab = set(tokens(" ".join([p.titulo] + p.h1 + p.h2[:12])))
        s = len(tk & cab) / len(tk)
        if s > mejor[0]:
            mejor = (s, p)
    return mejor


def cta_url(ctx, lang="es"):
    c = ctx.cfg.get("cta_url") or {}
    return c.get(lang) or c.get("es") or ctx.cfg.get("web", "")


def semillas(ctx, lang):
    return (ctx.cfg.get("semillas") or {}).get(lang, [])


def home_de(ctx, p):
    arch = ctx.sitio.conjunto()
    if p.lang == "en" and "en/index.html" in arch:
        return "en/index.html"
    return "index.html"


# ------------------------------------------------------------------ 1. titulos largos (idea de la capa de evolucion)
@motor("seo_titulos_arreglo", "seo", "Acorta los titulos de mas de 65 caracteres que repiten la misma idea («A | B · Marca» pasa a «A · Marca»); el resto lo deja propuesto.", ventas=True, aplica=True)
def seo_titulos_arreglo(ctx):
    ctx.limite = max(ctx.limite, 100)
    marca = re.escape(ctx.marca)
    rx = re.compile(r"^(?P<a>.{10,60}?) \| (?P<b>.+?)(?P<suf> [·–—-] %s)$" % marca)
    largos = [p for p in indexables(ctx) if len(p.titulo) > 65]
    plan = {}
    for p in largos:
        m = rx.match(p.titulo)
        if m and set(tokens(m.group("a"))) & set(tokens(m.group("b"))):
            nuevo = m.group("a") + m.group("suf")
            if len(nuevo) <= 65:
                plan[p.ruta] = (p.titulo, nuevo)

    def tr(html, p):
        if p.ruta not in plan:
            return None
        viejo, nuevo = plan[p.ruta]
        ev, en = esc(viejo), esc(nuevo)
        h2 = re.sub(r"(?is)(<title[^>]*>)\s*%s\s*(</title>)" % re.escape(ev), lambda m: m.group(1) + en + m.group(2), html, count=1)
        h2 = re.sub(r'(?is)(<meta[^>]+(?:property|name)=["\'](?:og|twitter):title["\'][^>]+content=["\'])%s(["\'])' % re.escape(ev), lambda m: m.group(1) + en + m.group(2), h2)
        return h2 if h2 != html else None
    n = aplicar_a_paginas(ctx, lambda p: p.ruta in plan, tr, paginas=[p for p in largos if p.ruta in plan])
    pend = [p for p in largos if p.ruta not in plan]
    filas = [(p.ruta, len(p.titulo), p.titulo) for p in pend[:60]]
    cuerpo = ("Titulos que superan los 65 caracteres y no tienen un recorte seguro automatico (hace falta decidir que parte conservar):\n\n" + tabla(["Pagina", "Largo", "Titulo"], filas)) if filas else "Sin titulos largos pendientes."
    ctx.propuesta("seo_titulos_arreglo", "Titulos largos pendientes de revisar", cuerpo)
    ctx.estado("seo_titulos_arreglo", {"largos": len(largos), "recorte_seguro": len(plan), "aplicados_hoy": n, "pendientes_manuales": len(pend)})
    return R("%d titulos largos: %d con recorte seguro (%d aplicados hoy), %d para revisar a mano" % (len(largos), len(plan), n, len(pend)), len(largos), n,
             top=("Revisar %d titulos largos sin recorte automatico" % len(pend)) if pend else None)


# ------------------------------------------------------------------ 2. migas de pan (idea de la capa de evolucion)
@motor("seo_migas_schema", "seo", "Anade datos estructurados BreadcrumbList a las paginas que cuelgan de carpetas con indice, con los nombres reales de cada nivel.", ventas=True, aplica=True)
def seo_migas_schema(ctx):
    ctx.limite = max(ctx.limite, 150)
    pr = ctx.sitio.por_ruta()
    ps = indexables(ctx)

    def trail(p):
        partes = p.ruta.split("/")[:-1]
        items = []
        for i in range(1, len(partes) + 1):
            idx = "/".join(partes[:i]) + "/index.html"
            q = pr.get(idx)
            if q and q.ruta != p.ruta and q.h1 and not getattr(q, "redireccion", False):
                items.append(q)
        return items

    def tr(html, p):
        if tiene_marca(html, "migas") or "BreadcrumbList" in html:
            return None
        pad = trail(p)
        if not pad:
            return None
        hm = pr.get(home_de(ctx, p))
        lista = ([(("Home" if p.lang == "en" else "Inicio"), ctx.sitio.url_de(home_de(ctx, p)))] +
                 [(nombre_pagina(ctx, q)[:80], q.url) for q in pad] + [(nombre_pagina(ctx, p)[:90], p.url)])
        data = {"@context": "https://schema.org", "@type": "BreadcrumbList",
                "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(lista)]}
        b = bloque_marcado("migas", '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False, separators=(",", ":")))
        return insertar_antes(html, "</head>", b)
    cand = [p for p in seguras(ctx, ps) if "/" in p.ruta and "BreadcrumbList" not in p.jsonld and trail(p)]
    n = aplicar_a_paginas(ctx, None, tr, paginas=cand)
    ctx.estado("seo_migas_schema", {"candidatas": len(cand), "aplicadas_hoy": n})
    return R("%d paginas con miga de pan estructurada anadida hoy; %d candidatas en total" % (n, len(cand)), len(cand), 0)


# ------------------------------------------------------------------ 3. descripciones demasiado largas
@motor("seo_descripciones_ajuste", "seo", "Recorta por frase completa las meta descripciones de mas de 165 caracteres para que el resultado de busqueda no salga cortado.", aplica=True)
def seo_descripciones_ajuste(ctx):
    ctx.limite = max(ctx.limite, 120)
    plan = {}
    for p in indexables(ctx):
        d = (p.desc or "").strip()
        if len(d) <= 165:
            continue
        frases = re.split(r"(?<=[.!?])\s+", d)
        acum = ""
        for f in frases:
            if len(acum) + len(f) + (1 if acum else 0) <= 160:
                acum = (acum + " " + f).strip()
            else:
                break
        if len(acum) >= 90 and acum.endswith((".", "!", "?")):
            plan[p.ruta] = (d, acum)

    def tr(html, p):
        if p.ruta not in plan:
            return None
        viejo, nuevo = plan[p.ruta]
        ev, en = esc(viejo), esc(nuevo)
        h2 = html
        for patt in (r'(<meta[^>]+name=["\']description["\'][^>]+content=["\'])%s(["\'])', r'(<meta[^>]+property=["\']og:description["\'][^>]+content=["\'])%s(["\'])',
                     r'(<meta[^>]+name=["\']twitter:description["\'][^>]+content=["\'])%s(["\'])'):
            h2 = re.sub("(?is)" + patt % re.escape(ev), lambda m: m.group(1) + en + m.group(2), h2)
        return h2 if h2 != html else None
    n = aplicar_a_paginas(ctx, lambda p: p.ruta in plan, tr, paginas=[p for p in indexables(ctx) if p.ruta in plan])
    largas = [p for p in indexables(ctx) if len(p.desc or "") > 165]
    ctx.estado("seo_descripciones_ajuste", {"largas": len(largas), "con_recorte_seguro": len(plan), "aplicadas_hoy": n})
    return R("%d descripciones largas (%d con recorte por frase; %d aplicadas hoy)" % (len(largas), len(plan), n), len(largas), n)


# ------------------------------------------------------------------ 4. paginas por pais (idea de la capa de evolucion)
@motor("seo_paginas_pais_ciudad", "seo", "Cruza las busquedas semilla con cada mercado (pais) y propone una pagina propia solo donde la web no responde ya a esa busqueda local.", ventas=True, freq="semanal")
def seo_paginas_pais_ciudad(ctx):
    mercados = ctx.cfg.get("mercados_paises") or []
    ps = indexables(ctx)
    filas, huecos = [], []
    for m in mercados:
        l = m.get("idioma", "es")
        for s in semillas(ctx, l)[:4]:
            q = "%s %s" % (s, m["nombre"])
            c, mejor = cubre(ctx, q, [p for p in ps if p.lang == l])
            filas.append((m["nombre"], l, s, "%d %%" % int(c * 100), mejor.ruta if mejor else "-"))
            if c < 0.8:
                huecos.append((m, l, s))
    cuerpo = ("Solo se crea una pagina de pais cuando hay un dato propio y real que contar de ese pais (normas locales, moneda, plataformas del pais); sin eso seria relleno.\n\n"
              + tabla(["Mercado", "Idioma", "Busqueda base", "Cobertura", "Mejor pagina hoy"], filas[:80]))
    cuerpo += "\n\n## Plantilla\n- title: «{busqueda} en {pais} | %s»; un solo h1 con la busqueda; 3 secciones con datos propios; enlace a la conversion; hreflang con el otro idioma.\n" % ctx.marca
    ctx.propuesta("seo_paginas_pais_ciudad", "Paginas por pais: huecos de busqueda local", cuerpo)
    ctx.estado("seo_paginas_pais_ciudad", {"mercados": len(mercados), "huecos": len(huecos), "ejemplos": [(m["nombre"], s) for m, l, s in huecos[:20]]})
    return R("%d huecos de busqueda local en %d mercados" % (len(huecos), len(mercados)), len(huecos), min(5, len(huecos)),
             top=("Valorar pagina de pais: «%s %s»" % (huecos[0][2], huecos[0][0]["nombre"])) if huecos else None)


# ------------------------------------------------------------------ 5. hreflang reciproco
@motor("seo_hreflang_pares", "seo", "Comprueba que cada pagina con hreflang se cita a si misma, que su pareja existe, que la pareja le responde y que hay x-default.", ventas=True)
def seo_hreflang_pares(ctx):
    pr = ctx.sitio.por_ruta()
    sin_self, sin_pareja, sin_vuelta, sin_xdef = [], [], [], []
    n = 0
    for p in indexables(ctx):
        if not p.hreflang:
            continue
        n += 1
        propios = {ctx.sitio.normaliza(ctx.sitio.resolver(p.ruta, h) or "") for h in p.hreflang.values()}
        if p.ruta not in propios:
            sin_self.append(p.ruta)
        if "x-default" not in p.hreflang:
            sin_xdef.append(p.ruta)
        for lg, h in p.hreflang.items():
            if lg == "x-default":
                continue
            r = ctx.sitio.resolver(p.ruta, h)
            d = ctx.sitio.normaliza(r) if r is not None else None
            if r is None:
                continue
            if not d or d not in pr:
                sin_pareja.append((p.ruta, lg, h))
            elif d != p.ruta and p.ruta not in {ctx.sitio.normaliza(ctx.sitio.resolver(d, x) or "") for x in pr[d].hreflang.values()}:
                sin_vuelta.append((p.ruta, d))
    cuerpo = "Paginas con hreflang: %d.\n\n- Sin autorreferencia: %d\n- Pareja inexistente: %d\n- La pareja no responde (sin retorno): %d\n- Sin x-default: %d\n\n" % (n, len(sin_self), len(sin_pareja), len(sin_vuelta), len(sin_xdef))
    cuerpo += tabla(["Pagina", "Idioma", "Destino"], sin_pareja[:30]) + "\n\n" + tabla(["Pagina", "Pareja sin retorno"], sin_vuelta[:30])
    ctx.propuesta("seo_hreflang_pares", "Pares de idioma (hreflang): problemas", cuerpo)
    ctx.estado("seo_hreflang_pares", {"con_hreflang": n, "sin_autorreferencia": len(sin_self), "pareja_inexistente": len(sin_pareja), "sin_retorno": len(sin_vuelta), "sin_xdefault": len(sin_xdef)})
    mal = len(sin_self) + len(sin_pareja) + len(sin_vuelta)
    return R("%d paginas con hreflang; %d problemas (sin retorno %d, pareja inexistente %d)" % (n, mal, len(sin_vuelta), len(sin_pareja)), mal, 1 if mal else 0,
             top=("Corregir %d errores de hreflang (pares de idioma)" % mal) if mal else None)


# ------------------------------------------------------------------ 6. calidad de los mapas del sitio
@motor("seo_sitemap_calidad", "seo", "Revisa los sitemap.xml: URLs que no existen, con noindex o alias, duplicadas, fechas viejas y si robots.txt los declara.")
def seo_sitemap_calidad(ctx):
    pr = ctx.sitio.por_ruta()
    idx = {p.ruta for p in indexables(ctx)}
    archivos = [f for f in ctx.sitio.archivos() if re.match(r"^sitemap[^/]*\.xml$", f)]
    urls, malas, noidx, dup, viejas = [], [], [], [], []
    vistos = set()
    hoy_d = datetime.date.today()
    for f in archivos:
        t = leer_texto(f)
        for loc, lm in re.findall(r"<loc>\s*([^<]+?)\s*</loc>(?:\s*<lastmod>\s*([^<]+?)\s*</lastmod>)?", t):
            urls.append(loc)
            r = ctx.sitio.resolver("index.html", loc)
            if r is None:
                if not loc.startswith("http"):
                    malas.append((f, loc))
                continue
            d = ctx.sitio.normaliza(r)
            if not d:
                malas.append((f, loc))
            elif d in pr and d not in idx:
                noidx.append((f, loc))
            if loc in vistos:
                dup.append(loc)
            vistos.add(loc)
            if lm:
                try:
                    if (hoy_d - datetime.date.fromisoformat(lm[:10])).days > 365:
                        viejas.append(loc)
                except ValueError:
                    pass
    robots = leer_texto("robots.txt")
    decl = [f for f in archivos if f in robots or (ctx.sitio.web + "/" + f) in robots]
    cuerpo = "Archivos: %s\n\n- URLs totales: %d\n- No existen: %d\n- Con noindex o alias: %d\n- Repetidas: %d\n- Con fecha de hace mas de un ano: %d\n- Mapas declarados en robots.txt: %d de %d\n\n" % (
        ", ".join(archivos) or "(ninguno)", len(urls), len(malas), len(noidx), len(dup), len(viejas), len(decl), len(archivos))
    cuerpo += tabla(["Mapa", "URL"], (malas + noidx)[:40])
    ctx.propuesta("seo_sitemap_calidad", "Mapas del sitio: calidad", cuerpo)
    ctx.estado("seo_sitemap_calidad", {"archivos": archivos, "urls": len(urls), "no_existen": len(malas), "noindex_o_alias": len(noidx), "repetidas": len(dup), "viejas": len(viejas)})
    mal = len(malas) + len(noidx) + len(dup)
    return R("%d URLs en %d mapas; %d con problema (inexistentes %d, noindex/alias %d, repetidas %d)" % (len(urls), len(archivos), mal, len(malas), len(noidx), len(dup)), mal, 1 if mal else 0)


# ------------------------------------------------------------------ 7. profundidad de clics
@motor("seo_profundidad_clics", "seo", "Calcula a cuantos clics de la portada esta cada pagina; las que estan a mas de 3 clics o fuera del recorrido pierden visitas y ventas.", ventas=True)
def seo_profundidad_clics(ctx):
    g = ctx.sitio.grafo()
    idx = {p.ruta for p in indexables(ctx)}
    prof = {}
    cola = [r for r in ("index.html", "en/index.html") if r in g]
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
    hondas = sorted([(d, r) for r, d in prof.items() if d > 3 and r in idx], reverse=True)
    fuera = sorted(r for r in idx if r not in prof)
    dist = Counter(min(d, 6) for d in prof.values())
    carp = Counter((r.split("/")[0] if "/" in r else "(raiz)") for _, r in hondas)
    cuerpo = "Distribucion por clics desde la portada: " + ", ".join("%d clics: %d" % (k, v) for k, v in sorted(dist.items())) + "\n\n"
    cuerpo += "Paginas a mas de 3 clics: %d (por carpeta: %s). Paginas sin camino desde la portada: %d.\n\n" % (len(hondas), dict(carp.most_common(6)), len(fuera))
    cuerpo += tabla(["Clics", "Pagina"], hondas[:40]) + "\n\nSolucion: enlazarlas desde el indice de su carpeta o desde una pagina de nivel 1-2 con un bloque de enlaces.\n"
    ctx.propuesta("seo_profundidad_clics", "Profundidad de clics desde la portada", cuerpo)
    ctx.estado("seo_profundidad_clics", {"distribucion": dict(dist), "mas_de_3_clics": len(hondas), "sin_camino": len(fuera), "ejemplos": [r for _, r in hondas[:20]]})
    return R("%d paginas a mas de 3 clics y %d sin camino desde la portada" % (len(hondas), len(fuera)), len(hondas) + len(fuera), 1 if (hondas or fuera) else 0,
             top=("Acercar a la portada %d paginas hondas" % len(hondas)) if len(hondas) > 20 else None)


# ------------------------------------------------------------------ 8. contenido fino
@motor("seo_contenido_fino", "seo", "Lista las paginas indexables con poco texto (menos de 200 palabras) por carpeta para ampliarlas, fusionarlas o dejarlas fuera de buscadores.")
def seo_contenido_fino(ctx):
    por = ctx.cfg.get("portadas", [])
    finas = sorted([p for p in indexables(ctx) if p.palabras < 200 and p.ruta not in por], key=lambda p: p.palabras)
    carp = Counter((p.ruta.split("/")[0] if "/" in p.ruta else "(raiz)") for p in finas)
    cuerpo = "Paginas con menos de 200 palabras: %d de %d. Por carpeta: %s.\n\n" % (len(finas), len(indexables(ctx)), dict(carp.most_common(8)))
    cuerpo += tabla(["Pagina", "Palabras", "Titulo"], [(p.ruta, p.palabras, p.titulo[:60]) for p in finas[:50]])
    cuerpo += "\n\nRegla: ampliar con datos propios si la busqueda tiene demanda; si no, fusionar con la pagina madre o marcar noindex.\n"
    ctx.propuesta("seo_contenido_fino", "Paginas con poco contenido", cuerpo)
    ctx.estado("seo_contenido_fino", {"finas": len(finas), "por_carpeta": dict(carp), "peores": [(p.ruta, p.palabras) for p in finas[:20]]})
    return R("%d paginas con menos de 200 palabras" % len(finas), len(finas), 1 if finas else 0)


# ------------------------------------------------------------------ 9. titulos y descripciones repetidos
@motor("seo_meta_duplicadas", "seo", "Detecta titulos y meta descripciones exactamente iguales en paginas distintas del mismo idioma (el buscador no sabe cual mostrar).")
def seo_meta_duplicadas(ctx):
    gt, gd = defaultdict(list), defaultdict(list)
    for p in indexables(ctx):
        if p.titulo:
            gt[(p.lang, p.titulo)].append(p.ruta)
        if p.desc:
            gd[(p.lang, p.desc)].append(p.ruta)
    dt = {k: v for k, v in gt.items() if len(v) > 1}
    dd = {k: v for k, v in gd.items() if len(v) > 1}
    filas = [("titulo", k[1][:60], len(v), ", ".join(v[:3])) for k, v in sorted(dt.items(), key=lambda kv: -len(kv[1]))[:20]]
    filas += [("descripcion", k[1][:60], len(v), ", ".join(v[:3])) for k, v in sorted(dd.items(), key=lambda kv: -len(kv[1]))[:20]]
    ctx.propuesta("seo_meta_duplicadas", "Titulos y descripciones repetidos", tabla(["Tipo", "Texto", "Paginas", "Ejemplos"], filas) if filas else "Sin duplicados.")
    ctx.estado("seo_meta_duplicadas", {"titulos_repetidos": len(dt), "descripciones_repetidas": len(dd)})
    return R("%d titulos y %d descripciones repetidos" % (len(dt), len(dd)), len(dt) + len(dd), 1 if (dt or dd) else 0)


# ------------------------------------------------------------------ 10. intencion de busqueda
INTENCION = {
    "es": {"compra": r"precio|premium|suscrib|comprar|plan(?:es)? de|gratis|descargar|pro\b|oferta", "comparar": r"mejor(?:es)?|alternativa|\bvs\b|comparar|opiniones|ranking",
           "aprender": r"como |c[oó]mo|que es|qué es|gu[ií]a|tutorial|ejercicios|consejos|por qu[eé]|errores", "local": r" en [a-z]"},
    "en": {"compra": r"price|pricing|premium|subscribe|buy|plans?\b|free|download|pro\b|deal", "comparar": r"best|alternative|\bvs\b|compare|reviews?|ranking|top \d+",
           "aprender": r"how to|what is|guide|tutorial|exercises|tips|why|mistakes|learn", "local": r" in [a-z]"},
}


@motor("seo_intencion_busqueda", "seo", "Clasifica cada pagina por intencion (comprar, comparar, aprender, local) y señala la intencion que mas dinero mueve y menos paginas tiene.", ventas=True)
def seo_intencion_busqueda(ctx):
    cuenta = {l: Counter() for l in ("es", "en")}
    ej = defaultdict(list)
    for p in seguras(ctx, indexables(ctx)):
        l = p.lang if p.lang in INTENCION else "en"
        txt = (p.titulo + " " + " ".join(p.h1)).lower()
        hit = False
        for k, rx in INTENCION[l].items():
            if re.search(rx, txt):
                cuenta[l][k] += 1
                hit = True
                if len(ej[(l, k)]) < 3:
                    ej[(l, k)].append(p.ruta)
        if not hit:
            cuenta[l]["otra"] += 1
    filas, huecos = [], []
    for l in ("es", "en"):
        tot = sum(cuenta[l].values()) or 1
        for k in ("compra", "comparar", "aprender", "local"):
            n = cuenta[l][k]
            filas.append((l, k, n, "%.1f %%" % (100 * n / tot), ", ".join(ej[(l, k)][:2])))
            if k in ("compra", "comparar") and n < max(3, tot * 0.02):
                huecos.append((l, k, n))
    cuerpo = tabla(["Idioma", "Intencion", "Paginas", "Peso", "Ejemplos"], filas)
    cuerpo += "\n\nIntenciones con pocas paginas y mucho valor comercial:\n" + "\n".join("- [%s] **%s**: %d paginas" % h for h in huecos)
    cuerpo += "\n\nAccion: para cada hueco, una pagina de comparativa/alternativa/precio propia con datos reales (ver seo_comparativas y seo_keywords_compradoras).\n"
    ctx.propuesta("seo_intencion_busqueda", "Mapa de intencion de busqueda", cuerpo)
    ctx.estado("seo_intencion_busqueda", {"por_idioma": {l: dict(c) for l, c in cuenta.items()}, "huecos_comerciales": huecos})
    return R("intenciones comerciales con pocas paginas: %s" % (", ".join("%s/%s" % (l, k) for l, k, n in huecos) or "ninguna"), len(huecos), 1 if huecos else 0,
             top=("Crear paginas de intencion comercial (%s)" % ", ".join("%s/%s" % (l, k) for l, k, n in huecos[:3])) if huecos else None)


# ------------------------------------------------------------------ 11. palabras clave compradoras
MODS = {"es": ["gratis", "app", "mejor", "sin registro", "precio", "opiniones", "alternativa"], "en": ["free", "app", "best", "no sign up", "price", "reviews", "alternative"]}
MODS_INFO = {"es": ["para principiantes", "paso a paso", "en casa", "sin experiencia", "errores comunes"], "en": ["for beginners", "step by step", "at home", "no experience", "common mistakes"]}
PESO_MOD = {"precio": 5, "price": 5, "alternativa": 5, "alternative": 5, "opiniones": 4, "reviews": 4, "mejor": 4, "best": 4, "app": 3, "gratis": 3, "free": 3}
INFO_RX = re.compile(r"^(como|c[oó]mo|que|qu[eé]|por que|how|what|why|when|where)\b", re.I)


@motor("seo_keywords_compradoras", "seo", "Combina las busquedas semilla con palabras de compra (precio, mejor, alternativa, gratis, app) y lista las que ninguna pagina responde, ordenadas por valor.", ventas=True)
def seo_keywords_compradoras(ctx):
    ps = indexables(ctx)
    hue = []
    for l in ("es", "en"):
        pl = [p for p in ps if p.lang == l]
        for s in semillas(ctx, l)[:10]:
            for m in (MODS_INFO[l] if INFO_RX.match(s) else MODS[l]):
                q = "%s %s" % (s, m)
                c, mejor = cubre(ctx, q, pl)
                if c < 0.75:
                    hue.append((PESO_MOD.get(m, 3 if m in MODS_INFO[l] else 2), l, q, int(c * 100), mejor.ruta if mejor else "-"))
    hue.sort(key=lambda x: (-x[0], x[1], x[2]))
    cuerpo = "Busquedas con intencion de compra que la web aun no responde con una pagina propia (cobertura de palabras < 75 %):\n\n" + tabla(["Valor", "Idioma", "Busqueda", "Cobertura", "Mejor pagina hoy"], hue[:60])
    ctx.propuesta("seo_keywords_compradoras", "Palabras clave compradoras sin pagina", cuerpo)
    ctx.estado("seo_keywords_compradoras", {"huecos": len(hue), "top": [(l, q) for _, l, q, _, _ in hue[:25]]})
    return R("%d busquedas compradoras sin pagina propia" % len(hue), len(hue), min(8, len(hue)), top=("Crear pagina para «%s»" % hue[0][2]) if hue else None)


# ------------------------------------------------------------------ 12. comparativas honestas
@motor("seo_comparativas", "seo", "Prepara briefs de paginas «alternativa a X» y «X vs nosotros» con criterios verificables y sin afirmar nada que no se pueda comprobar.", ventas=True, ia=True, freq="semanal")
def seo_comparativas(ctx):
    comp = ctx.cfg.get("competidores") or []
    if not comp:
        return R("sin competidores configurados", 0, 0)
    ventajas = ctx.cfg.get("ventajas_reales") or {}
    salida = []
    for c in comp[:6]:
        for l in ("es", "en"):
            v = ventajas.get(l, [])
            tit = ("Alternativa a %s: %s" % (c["nombre"], ctx.marca)) if l == "es" else ("%s alternative: %s" % (c["nombre"], ctx.marca))
            salida.append("## %s [%s]\n- URL propuesta: `/%s`\n- H1: %s\n- Criterios (todos verificables en paginas publicas): %s\n- Lo que ofrece %s hoy (datos propios de la web): %s\n- Seccion obligatoria «Donde %s puede ser mejor para ti» (honestidad = confianza)\n- Aviso: «Datos comprobados el {fecha}; las condiciones de otras marcas pueden cambiar»\n- Llamada a la accion: %s\n"
                          % (tit, l, slug(tit), tit, "precio, funciones gratuitas, idioma, uso en movil, licencia/condiciones" if l == "es" else "price, free features, language, mobile use, license/terms",
                             ctx.marca, "; ".join(v) or "(completar en ventajas_reales)", c["nombre"], (ctx.cfg.get("cta") or {}).get(l, "")))
    pr = "Redacta un brief breve para una pagina de comparativa honesta entre %s y estas marcas: %s. No afirmes nada no verificable ni critiques; usa solo estos datos propios: %s" % (ctx.marca, ", ".join(c["nombre"] for c in comp[:4]), json.dumps(ventajas, ensure_ascii=False))
    origen, _ = borrador(ctx, "seo_comparativas", "Comparativas honestas (briefs)", pr, lambda: "\n".join(salida))
    return R("%d briefs de comparativa (%s)" % (len(salida), origen.split(" ")[0]), 0, len(salida), top="Revisar los briefs de comparativas con competidores")


# ------------------------------------------------------------------ 13. contenido antiguo (idea de la capa de evolucion)
@motor("contenido_actualizacion", "contenido", "Ordena las paginas escritas a mano por antiguedad real (git) y valor, y deja un brief de actualizacion de las mas viejas con datos de este mes.", ventas=True)
def contenido_actualizacion(ctx):
    gen = tuple(ctx.cfg.get("generadas", []))
    ps = [p for p in indexables(ctx) if p.palabras >= 250 and not (gen and p.ruta.startswith(gen)) and p.ruta not in ctx.cfg.get("portadas", [])]
    ult = {}
    try:
        out = subprocess.run(["git", "-C", RAIZ, "log", "--format=@%cs", "--name-only", "--", "*.html"], capture_output=True, text=True, timeout=90).stdout
        cur = None
        for ln in out.splitlines():
            if ln.startswith("@"):
                cur = ln[1:]
            elif ln.strip() and ln.strip() not in ult and cur:
                ult[ln.strip()] = cur
    except Exception:
        pass
    hoy_d = datetime.date.today()
    filas = []
    for p in ps:
        f = ult.get(p.ruta)
        if not f:
            continue
        try:
            dias = (hoy_d - datetime.date.fromisoformat(f)).days
        except ValueError:
            continue
        filas.append((dias, p))
    filas.sort(key=lambda x: (-x[0], -x[1].palabras))
    sel = filas[:12]
    cuerpo = "Paginas escritas a mano ordenadas por dias sin cambios (fuente: historial git):\n\n" + tabla(["Dias", "Pagina", "Palabras", "Titulo"], [(d, p.ruta, p.palabras, p.titulo[:55]) for d, p in sel])
    cuerpo += "\n\n## Brief de actualizacion (para cada una)\n- Comprobar cifras, enlaces y capturas; anadir 1 dato nuevo de este mes (fuente publica o dato propio).\n- Anadir o actualizar la seccion de preguntas frecuentes y la fecha «Actualizado».\n- Revisar el enlace a la conversion y los enlaces internos hacia paginas nuevas.\n"
    ctx.propuesta("contenido_actualizacion", "Paginas a actualizar primero", cuerpo)
    ctx.estado("contenido_actualizacion", {"revisadas": len(filas), "mas_antiguas": [(p.ruta, d) for d, p in sel]})
    return R("%d paginas a mano; las 12 mas antiguas llevan entre %s dias sin cambios" % (len(filas), ("%d y %d" % (sel[-1][0], sel[0][0])) if sel else "-"), len(sel), 1 if sel else 0,
             top=("Actualizar «%s» (%d dias sin cambios)" % (sel[0][1].ruta, sel[0][0])) if sel and sel[0][0] > 30 else None)


# ------------------------------------------------------------------ 14. idiomas nuevos (idea de la capa de evolucion)
IDIOMAS_MERCADO = [("pt", "portugues", 260, "Brasil: gran mercado de creadores de TikTok y YouTube"), ("fr", "frances", 300, "Francia y Africa francofona"),
                   ("de", "aleman", 130, "Alemania, Austria y Suiza: alto poder adquisitivo"), ("it", "italiano", 68, "Italia"), ("id", "indonesio", 200, "Indonesia: uno de los mayores publicos de TikTok"),
                   ("hi", "hindi", 600, "India: mayor base de usuarios de redes cortas")]


@motor("idiomas_nuevos", "contenido", "Propone el siguiente idioma a anadir segun el tamano del mercado, la paridad ya lograda entre los dos idiomas actuales y el coste de traducir.", ventas=True, freq="semanal")
def idiomas_nuevos(ctx):
    ps = indexables(ctx)
    n = Counter(p.lang for p in ps)
    es, en = n.get("es", 0), n.get("en", 0)
    paridad = min(es, en) / max(es, en, 1)
    filas = [(c, nom, "%d M" % h, mot) for c, nom, h, mot in IDIOMAS_MERCADO]
    prioridad = ctx.cfg.get("idiomas_prioridad") or ["pt", "fr", "de"]
    cuerpo = "Paginas actuales por idioma: %s. Paridad ES/EN: %d %%.\n\n" % (dict(n), int(paridad * 100))
    cuerpo += "**Regla:** no abrir un tercer idioma hasta que la paridad entre los dos actuales supere el 60 % en las paginas que venden; antes rinde mas completar el segundo idioma.\n\n"
    cuerpo += tabla(["Codigo", "Idioma", "Hablantes (aprox.)", "Por que"], filas) + "\n\nOrden recomendado para este negocio: %s.\n" % ", ".join(prioridad)
    cuerpo += "\nAlcance minimo del primer paquete: portada, pagina de precios/alta, 10 paginas con mas trafico, legales y asistente.\n"
    ctx.propuesta("idiomas_nuevos", "Siguiente idioma a anadir", cuerpo)
    listo = paridad >= 0.6
    ctx.estado("idiomas_nuevos", {"paginas_por_idioma": dict(n), "paridad_es_en": round(paridad, 2), "siguiente_idioma": prioridad[0], "listo_para_tercer_idioma": listo})
    return R("paridad ES/EN %d %%; %s para abrir %s" % (int(paridad * 100), "listo" if listo else "primero completar el segundo idioma", prioridad[0]), 0, 1,
             top=None if not listo else "Preparar paquete minimo del idioma «%s»" % prioridad[0])


# ------------------------------------------------------------------ calidad tecnica
@motor("calidad_json_ld_validez", "calidad", "Lee todos los bloques JSON-LD: marca los que no son JSON valido, los que no declaran @type y los que repiten el mismo tipo en la misma pagina.")
def calidad_json_ld_validez(ctx):
    malos, sintipo, repetidos = [], [], []
    total = 0
    for p in indexables(ctx)[:2000]:
        h = leer_texto(p.ruta)
        bl = re.findall(r'(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>', h)
        tipos = Counter()
        for b in bl:
            total += 1
            try:
                d = json.loads(b)
            except Exception:
                malos.append(p.ruta)
                continue
            for x in (d if isinstance(d, list) else [d]):
                if isinstance(x, dict):
                    t = x.get("@type")
                    if not t and "@graph" not in x:
                        sintipo.append(p.ruta)
                    elif isinstance(t, str):
                        tipos[t] += 1
        for t, c in tipos.items():
            if c > 1 and t in ("WebSite", "BreadcrumbList", "FAQPage", "MusicComposition", "Product", "SoftwareApplication"):
                repetidos.append((p.ruta, t, c))
    ctx.estado("calidad_json_ld_validez", {"bloques": total, "json_invalido": len(malos), "sin_tipo": len(sintipo), "tipo_repetido": len(repetidos), "ejemplos": malos[:15]})
    mal = len(malos) + len(sintipo) + len(repetidos)
    return R("%d bloques JSON-LD; %d invalidos, %d sin tipo, %d tipos repetidos" % (total, len(malos), len(sintipo), len(repetidos)), mal, 1 if mal else 0,
             top=("Corregir %d bloques de datos estructurados invalidos" % len(malos)) if malos else None)


def _hex(c):
    c = c.strip().lstrip("#")
    if len(c) == 3:
        c = "".join(x * 2 for x in c)
    try:
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def _lum(rgb):
    def f(v):
        v /= 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def contraste(a, b):
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


# ------------------------------------------------------------------ 15. contraste (idea de la capa de evolucion)
@motor("calidad_contraste", "calidad", "Calcula el contraste (WCAG) entre las variables de color de texto y fondo de la web y avisa de las parejas por debajo de 4,5:1.")
def calidad_contraste(ctx):
    css = ""
    for p in indexables(ctx)[:60]:
        css += "\n".join(re.findall(r"(?is)<style[^>]*>(.*?)</style>", leer_texto(p.ruta)))
    for f in ctx.sitio.archivos():
        if f.endswith(".css"):
            css += "\n" + leer_texto(f)
    vars_ = {}
    for n, v in re.findall(r"--([a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{3,6})\b", css):
        vars_.setdefault(n, v)
    fondos = {n: v for n, v in vars_.items() if re.search(r"bg|back|fondo|card|panel|surface", n)}
    textos = {n: v for n, v in vars_.items() if re.search(r"txt|text|fg|ink|mut|dim|sub|gold|a1|a2|ok|acc|brand|primary", n) and n not in fondos}
    filas, mal = [], []
    for fn, fv in fondos.items():
        for tn, tv in textos.items():
            a, b = _hex(fv), _hex(tv)
            if not a or not b:
                continue
            r = contraste(a, b)
            filas.append((fn, tn, fv, tv, round(r, 2)))
            if r < 4.5:
                mal.append((fn, tn, fv, tv, round(r, 2)))
    mal.sort(key=lambda x: x[4])
    cuerpo = "Variables de color leidas: %d (fondos %d, textos %d). Parejas bajo 4,5:1: %d.\n\n" % (len(vars_), len(fondos), len(textos), len(mal))
    cuerpo += tabla(["Fondo", "Texto", "Fondo hex", "Texto hex", "Contraste"], mal[:40])
    cuerpo += "\n\nNota: solo importan las parejas que realmente se usan juntas; un color decorativo (acento) puede quedar por debajo sin problema. Revisar con el diseno antes de cambiar nada.\n"
    ctx.propuesta("calidad_contraste", "Contraste de colores", cuerpo)
    ctx.estado("calidad_contraste", {"variables": len(vars_), "parejas_bajo_4_5": len(mal), "peores": mal[:15]})
    texto_mut = [m for m in mal if re.search(r"txt|text|mut|dim|sub", m[1])]
    return R("%d parejas de color bajo 4,5:1 (de texto: %d)" % (len(mal), len(texto_mut)), len(texto_mut), 1 if texto_mut else 0,
             top=("Revisar contraste de texto: %d parejas por debajo de 4,5:1" % len(texto_mut)) if texto_mut else None)


@motor("calidad_a11y_basica", "calidad", "Comprueba accesibilidad basica: idioma de la pagina, botones y enlaces sin nombre, campos sin etiqueta, orden de encabezados y enlace de salto.")
def calidad_a11y_basica(ctx):
    c = Counter()
    ej = defaultdict(list)

    def mark(k, r):
        c[k] += 1
        if len(ej[k]) < 5:
            ej[k].append(r)
    ps = indexables(ctx)
    for p in ps:
        h = leer_texto(p.ruta)
        if not re.search(r"(?is)<html[^>]+\blang\s*=", h[:1500]):
            mark("sin_lang", p.ruta)
        for m in re.finditer(r"(?is)<button\b([^>]*)>(.*?)</button>", h):
            if not limpia(m.group(2)) and not re.search(r"aria-label|title=", m.group(1)):
                mark("boton_sin_nombre", p.ruta)
        for m in re.finditer(r"(?is)<a\b([^>]*)>(.*?)</a>", h):
            if not limpia(m.group(2)) and not re.search(r"aria-label|title=", m.group(1)) and "<img" not in m.group(2).lower() and "<svg" not in m.group(2).lower():
                mark("enlace_sin_texto", p.ruta)
        for m in re.finditer(r"(?is)<input\b([^>]*)>", h):
            a = m.group(1)
            if re.search(r'type=["\'](hidden|submit|button|checkbox|radio)', a):
                continue
            idv = re.search(r'\bid=["\']([^"\']+)', a)
            if not re.search(r"aria-label|aria-labelledby|placeholder", a) and not (idv and re.search(r'for=["\']%s["\']' % re.escape(idv.group(1)), h)):
                mark("campo_sin_etiqueta", p.ruta)
        niv = [int(x) for x in re.findall(r"(?i)<h([1-6])\b", h)]
        if any(b - a > 1 for a, b in zip(niv, niv[1:])):
            mark("salto_de_encabezados", p.ruta)
        if len(p.h1) != 1:
            mark("h1_no_unico", p.ruta)
        if not re.search(r"(?i)skip|saltar|ir al contenido", h[:4000]):
            c["sin_enlace_de_salto"] += 1
    cuerpo = "Resumen de %d paginas:\n\n" % len(ps) + tabla(["Problema", "Paginas", "Ejemplos"], [(k, v, ", ".join(ej.get(k, [])[:3])) for k, v in c.most_common()])
    ctx.propuesta("calidad_a11y_basica", "Accesibilidad basica", cuerpo)
    ctx.estado("calidad_a11y_basica", {"paginas": len(ps), "problemas": dict(c), "ejemplos": {k: v[:3] for k, v in ej.items()}})
    graves = c["sin_lang"] + c["boton_sin_nombre"] + c["campo_sin_etiqueta"]
    return R("%d paginas revisadas; graves: %d (sin lang %d, botones %d, campos %d); saltos de encabezado %d" % (len(ps), graves, c["sin_lang"], c["boton_sin_nombre"], c["campo_sin_etiqueta"], c["salto_de_encabezados"]),
             graves + c["salto_de_encabezados"], 1 if graves else 0, top=("Arreglar %d fallos graves de accesibilidad" % graves) if graves else None)


@motor("calidad_enlaces_externos", "calidad", "Audita enlaces a otros sitios: http sin cifrar, target=_blank sin rel=noopener, dominios que mas se enlazan y enlaces con parametros de seguimiento ajenos.")
def calidad_enlaces_externos(ctx):
    host = re.sub(r"^https?://", "", ctx.sitio.web)
    dom = Counter()
    http_, sin_rel, utm_aj = [], [], []
    for p in indexables(ctx):
        h = leer_texto(p.ruta)
        for m in re.finditer(r'(?is)<a\b([^>]*)\bhref=["\'](https?://[^"\']+)["\']([^>]*)>', h):
            url = m.group(2)
            d = re.sub(r"^https?://", "", url).split("/")[0].lower()
            if d.endswith(host) or d.startswith("localhost"):
                continue
            dom[d] += 1
            tag = m.group(1) + m.group(3)
            if url.startswith("http://"):
                http_.append((p.ruta, url))
            if re.search(r'target=["\']_blank', tag) and not re.search(r"noopener", tag):
                sin_rel.append((p.ruta, url))
            if re.search(r"utm_source=", url):
                utm_aj.append((p.ruta, url))
    cuerpo = "Dominios externos mas enlazados: %s\n\n- Enlaces http sin cifrar: %d\n- target=_blank sin noopener: %d\n- Enlaces externos con utm ajeno: %d\n\n" % (
        ", ".join("%s (%d)" % kv for kv in dom.most_common(10)), len(http_), len(sin_rel), len(utm_aj)) + tabla(["Pagina", "Enlace"], (http_ + sin_rel)[:30])
    ctx.propuesta("calidad_enlaces_externos", "Enlaces externos", cuerpo)
    ctx.estado("calidad_enlaces_externos", {"dominios": dict(dom.most_common(20)), "http": len(http_), "sin_noopener": len(sin_rel)})
    return R("%d dominios externos; %d enlaces http y %d _blank sin noopener" % (len(dom), len(http_), len(sin_rel)), len(http_) + len(sin_rel), 1 if (http_ or sin_rel) else 0)
