# -*- coding: utf-8 -*-
"""Ola 150 · datos, fiabilidad, cumplimiento y vigilancia externa. Los motores que usan red lo hacen con tiempos cortos, pocas peticiones,
solo a paginas publicas (respetando robots.txt) y degradan con elegancia si no hay red."""
import datetime
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections import Counter, defaultdict

from base import *
from m_o1_seo import adulta, cta_url, indexables, tabla, tokens
from m_ventas import frase_titulo


def _get(url, timeout=12, max_bytes=300_000):
    t0 = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": "c16-motores/1.0 (+lectura publica)", "Accept": "text/html,application/json;q=0.9,*/*;q=0.5"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read(max_bytes)
            return r.status, body, round((time.time() - t0) * 1000), r.geturl()
    except urllib.error.HTTPError as ex:
        return ex.code, b"", round((time.time() - t0) * 1000), url
    except Exception:
        return 0, b"", round((time.time() - t0) * 1000), url


def _robots_ok(url):
    try:
        u = urllib.parse.urlparse(url)
        rp = urllib.robotparser.RobotFileParser()
        st, body, _, _ = _get("%s://%s/robots.txt" % (u.scheme, u.netloc), 8, 100_000)
        if st != 200:
            return st in (404, 410)
        rp.parse(body.decode("utf-8", "ignore").splitlines())
        return rp.can_fetch("c16-motores", url)
    except Exception:
        return False


# ------------------------------------------------------------------ embudo real (idea de la capa de evolucion)
@motor("datos_embudo_real", "datos", "Calcula el embudo visita, clic al plan de pago, registro y pago con la analitica propia cuando hay datos; si esta en seco, dice exactamente que falta activar.", ventas=True)
def datos_embudo_real(ctx):
    cand = ctx.cfg.get("embudo_archivos") or ["data/analitica_resumen.json", "data/analitica_eventos.json"]
    ev = Counter()
    fuente = None
    for f in cand:
        d = leer_json(f, None)
        if d is None:
            continue
        fuente = f
        filas = d if isinstance(d, list) else (d.get("eventos") or d.get("resumen") or [])
        if isinstance(filas, dict):
            for k, v in filas.items():
                ev[k] += int(v) if isinstance(v, (int, float)) else 0
        else:
            for e in filas:
                ev[e.get("tipo", "?")] += int(e.get("n", 1))
    activo = any(re.search(r"C16_ANALITICA\s*=\s*\{[^}]*sink", leer_texto(p.ruta)) for p in indexables(ctx)[:30])
    if ev:
        vis = max(1, ev.get("pagina", 0))
        pasos = [("visitas", ev.get("pagina", 0)), ("clic_premium", ev.get("clic_premium", 0)), ("registro", ev.get("registro", 0)), ("pago", ev.get("pago", 0))]
        filas = [(n, v, "%.1f %%" % (100.0 * v / vis)) for n, v in pasos]
        cuerpo = "Fuente: `%s`\n\n" % fuente + tabla(["Paso", "Eventos", "% de las visitas"], filas)
        ctx.estado("datos_embudo_real", {"fuente": fuente, "eventos": dict(ev), "conversion_clic": round(ev.get("clic_premium", 0) / vis, 4)})
        ctx.propuesta("datos_embudo_real", "Embudo real de visita a pago", cuerpo, "informe")
        return R("embudo con %d visitas y %d clics al plan de pago" % (ev.get("pagina", 0), ev.get("clic_premium", 0)), 0, 1)
    estado = "la analitica propia esta activada pero no hay un archivo de resumen en el repositorio" if activo else "la analitica propia esta EN SECO (no envia nada)"
    cuerpo = ("Sin datos reales todavia: %s.\n\nPara medir el embudo hace falta: 1) activar `window.C16_ANALITICA = {sink:\"firestore\"}` (o un endpoint propio) en las paginas, "
              "2) exportar un resumen diario a `data/analitica_resumen.json` con el formato `{\"eventos\": {\"pagina\": N, \"clic_premium\": N, \"registro\": N, \"pago\": N}}`. "
              "Hasta entonces no se inventa ninguna cifra.\n" % estado)
    ctx.propuesta("datos_embudo_real", "Embudo real: pendiente de datos", cuerpo, "informe")
    ctx.estado("datos_embudo_real", {"estado": "sin_datos", "analitica_activa": activo, "formato_esperado": {"eventos": {"pagina": 0, "clic_premium": 0, "registro": 0, "pago": 0}}})
    return R("sin datos de embudo: %s" % estado, 0, 1, top="Activar la analitica propia y exportar su resumen para medir el embudo real")


# ------------------------------------------------------------------ precios de la competencia (idea de la capa de evolucion)
PRECIO_RX = re.compile(r"((?:US\$|\$|€|£)\s?\d{1,3}(?:[.,]\d{2})?\s?(?:/|per|al|a|por)?\s?(?:mo|month|mes|year|yr|ano|año|week|semana)?)|(\d{1,3}(?:[.,]\d{2})?\s?(?:€|EUR|USD|GBP)\s?(?:/|per|al|por)?\s?(?:mo|month|mes|year|ano|año)?)", re.I)


@motor("datos_competencia_precios", "datos", "Lee las paginas publicas de precios de los competidores (si su robots.txt lo permite), anota los precios que muestran y los compara con los propios.", ventas=True, freq="semanal")
def datos_competencia_precios(ctx):
    comp = ctx.cfg.get("competidores") or []
    if ctx.sin_red or not comp:
        return R("sin red o sin competidores configurados", 0, 0)
    res = []
    for c in comp[:6]:
        url = c.get("precios") or c["url"]
        if not _robots_ok(url):
            res.append({"competidor": c["nombre"], "url": url, "estado": "no permitido o no accesible", "precios": []})
            continue
        st, body, ms, final = _get(url)
        if st != 200:
            res.append({"competidor": c["nombre"], "url": url, "estado": "HTTP %s" % st, "precios": []})
            continue
        txt = limpia(body.decode("utf-8", "ignore"))
        precios = []
        for m in PRECIO_RX.finditer(txt):
            s = m.group(0).strip()
            if s not in precios:
                precios.append(s)
        res.append({"competidor": c["nombre"], "url": final, "estado": "leido", "precios": precios[:8]})
    propio = ctx.cfg.get("precio_propio") or "ver la pagina de planes"
    cuerpo = "Precio propio: %s\n\n" % propio + tabla(["Competidor", "Estado", "Precios detectados (verificar a mano)", "Fuente"], [(r["competidor"], r["estado"], ", ".join(r["precios"]) or "-", r["url"]) for r in res])
    cuerpo += "\n\nSolo se anotan cifras publicas; no se copia contenido ajeno. Cualquier cambio de precio propio lo decide el dueno.\n"
    ctx.propuesta("datos_competencia_precios", "Precios publicos de la competencia", cuerpo, "informe")
    ctx.estado("datos_competencia_precios", {"fecha": hoy(), "resultados": res})
    leidos = [r for r in res if r["estado"] == "leido"]
    return R("%d de %d competidores leidos; %d con precios detectados" % (len(leidos), len(res), sum(1 for r in leidos if r["precios"])), len(leidos), 1 if leidos else 0)


# ------------------------------------------------------------------ estado en vivo
@motor("datos_vivo_status", "datos", "Visita las paginas clave publicadas (portadas, pago y las mas enlazadas) y anota codigo, tiempo y tamano; avisa de las que fallan o tardan mas de 3 segundos.")
def datos_vivo_status(ctx):
    if ctx.sin_red:
        return R("sin red", 0, 0)
    web = ctx.sitio.web
    urls = [web + "/"] + [ctx.sitio.url_de(r) for r in ctx.cfg.get("portadas", []) if r != "index.html"]
    urls += [t["url"] for t in temas(ctx, 14, lang_base(ctx))]
    urls += [cta_url(ctx, l).split("#")[0] for l in ("es", "en")]
    vistos, filas = set(), []
    for u in urls:
        if u in vistos or len(vistos) >= 22:
            continue
        vistos.add(u)
        st, body, ms, final = _get(u, 12, 400_000)
        filas.append({"url": u, "codigo": st, "ms": ms, "kb": len(body) // 1024, "redirigida": final != u})
    mal = [f for f in filas if f["codigo"] != 200]
    lentas = [f for f in filas if f["codigo"] == 200 and f["ms"] > 3000]
    ctx.estado("datos_vivo_status", {"revisadas": len(filas), "fallan": mal, "lentas": lentas, "media_ms": round(sum(f["ms"] for f in filas) / max(1, len(filas)))})
    cuerpo = tabla(["URL", "Codigo", "ms", "KB"], [(f["url"], f["codigo"], f["ms"], f["kb"]) for f in filas])
    ctx.propuesta("datos_vivo_status", "Estado en vivo de las paginas clave", cuerpo, "informe")
    return R("%d paginas clave: %d fallan, %d lentas (media %d ms)" % (len(filas), len(mal), len(lentas), sum(f["ms"] for f in filas) / max(1, len(filas))), len(mal) + len(lentas), 1 if mal else 0,
             top=("Pagina clave caida o con error: %s" % mal[0]["url"]) if mal else None)


# ------------------------------------------------------------------ correo: DNS
def _doh(nombre, tipo="TXT"):
    req = urllib.request.Request("https://cloudflare-dns.com/dns-query?name=%s&type=%s" % (urllib.parse.quote(nombre), tipo), headers={"accept": "application/dns-json", "User-Agent": "c16-motores/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            j = json.loads(r.read(60000))
        return [a.get("data", "").strip('"') for a in j.get("Answer", [])]
    except Exception:
        return None


@motor("datos_dns_correo", "cumplimiento", "Comprueba en DNS publico que el dominio tiene SPF, DMARC, MX y la firma de Brevo (DKIM), para que los correos de la marca lleguen a la bandeja.", ventas=True, freq="semanal")
def datos_dns_correo(ctx):
    if ctx.sin_red:
        return R("sin red", 0, 0)
    dom = re.sub(r"^https?://(www\.)?", "", ctx.sitio.web).split("/")[0]
    txt = _doh(dom, "TXT")
    if txt is None:
        return R("DNS publico no accesible desde aqui", 0, 0)
    dm = _doh("_dmarc." + dom, "TXT") or []
    dk = _doh("mail._domainkey." + dom, "TXT") or []
    dk2 = _doh("mail._domainkey." + dom, "CNAME") or []
    mx = _doh(dom, "MX") or []
    spf = [t for t in txt if t.lower().startswith("v=spf1")]
    brevo = [t for t in txt if t.lower().startswith("brevo-code")]
    chk = {"SPF": bool(spf), "SPF incluye Brevo": any("brevo" in s or "sendinblue" in s for s in spf), "DMARC": any(d.lower().startswith("v=dmarc1") for d in dm),
           "DKIM (mail._domainkey)": bool(dk or dk2), "Codigo de Brevo": bool(brevo), "MX (recibe correo)": bool(mx)}
    falta = [k for k, v in chk.items() if not v]
    cuerpo = "Dominio: %s\n\n" % dom + tabla(["Comprobacion", "Resultado"], [(k, "ok" if v else "FALTA") for k, v in chk.items()])
    cuerpo += "\n\nSi falta algo: anadir el registro en el DNS del dominio (Cloudflare) siguiendo las indicaciones de Brevo (Remitentes y dominios > Autenticar dominio). DMARC recomendado para empezar: `v=DMARC1; p=none; rua=mailto:%s`.\n" % ctx.cfg.get("correo_marca", "")
    ctx.propuesta("datos_dns_correo", "Autenticacion del correo del dominio", cuerpo, "informe")
    ctx.estado("datos_dns_correo", {"dominio": dom, "comprobaciones": chk, "faltan": falta})
    return R("correo del dominio: %d de %d comprobaciones ok (falta: %s)" % (len(chk) - len(falta), len(chk), ", ".join(falta) or "nada"), len(falta), 1 if falta else 0,
             top=("Autenticar el correo del dominio: falta %s" % ", ".join(falta[:3])) if falta else None)


@motor("datos_dependencias_externas", "cumplimiento", "Inventario de los servidores de terceros que cargan las paginas (fuentes, scripts, iframes, imagenes) y que implica cada uno para la privacidad y la velocidad.")
def datos_dependencias_externas(ctx):
    host = re.sub(r"^https?://(www\.)?", "", ctx.sitio.web)
    cat = {"fuentes": r"fonts\.(googleapis|gstatic)", "analitica": r"google-analytics|googletagmanager|plausible|clarity|hotjar|facebook\.net|connect\.facebook|tiktok", "pagos": r"stripe|paypal", "backend": r"firebase|gstatic\.com/firebasejs|googleapis\.com/identitytoolkit",
           "video_embeds": r"youtube|youtu\.be|vimeo", "cdn": r"cdn|unpkg|jsdelivr|cloudflare"}
    por = defaultdict(lambda: {"paginas": set(), "tipos": set()})
    for p in indexables(ctx):
        h = leer_texto(p.ruta)
        for tag, attr in re.findall(r'(?is)<(script|link|iframe|img|source)\b[^>]*?(?:src|href)\s*=\s*["\'](https?://[^"\']+)["\']', h):
            if tag == "link" and "stylesheet" not in h[max(0, h.find(attr) - 200):h.find(attr) + 50].lower() and "preconnect" not in h[max(0, h.find(attr) - 200):h.find(attr) + 50].lower():
                continue
            d = re.sub(r"^https?://", "", attr).split("/")[0].lower()
            if d.endswith(host):
                continue
            por[d]["paginas"].add(p.ruta)
            por[d]["tipos"].add(tag)
    filas = []
    for d, v in sorted(por.items(), key=lambda kv: -len(kv[1]["paginas"])):
        c = next((k for k, rx in cat.items() if re.search(rx, d)), "otro")
        filas.append((d, c, len(v["paginas"]), ",".join(sorted(v["tipos"]))))
    sensibles = [f for f in filas if f[1] in ("fuentes", "analitica", "video_embeds")]
    cuerpo = tabla(["Servidor", "Tipo", "Paginas", "Etiquetas"], filas[:40])
    cuerpo += "\n\nPara la privacidad: las fuentes de Google se pueden alojar en el propio sitio (evita enviar la IP del visitante a un tercero) y la analitica de terceros solo debe cargarse tras aceptar cookies.\n"
    ctx.propuesta("datos_dependencias_externas", "Servidores de terceros que cargan las paginas", cuerpo, "informe")
    ctx.estado("datos_dependencias_externas", {"servidores": len(filas), "sensibles": [f[0] for f in sensibles], "lista": filas[:25]})
    return R("%d servidores de terceros; %d sensibles para la privacidad (%s)" % (len(filas), len(sensibles), ", ".join(f[0] for f in sensibles[:3])), len(sensibles), 1 if sensibles else 0)


@motor("datos_tendencia_kpi", "datos", "Compara los indicadores propios de hoy con los de hace 7 y 30 dias y marca lo que sube, lo que baja y lo que lleva dias sin moverse.", ventas=True)
def datos_tendencia_kpi(ctx):
    h = leer_json("estado/kpi_historial.json", {}) or {}
    dias = sorted(h)
    if len(dias) < 2:
        ctx.estado("datos_tendencia_kpi", {"dias_con_datos": len(dias), "nota": "se necesita al menos 2 dias de historial"})
        return R("historial de %d dia(s): aun no hay tendencia" % len(dias), 0, 0)
    ult = h[dias[-1]]
    def ref(n):
        d = [x for x in dias if (datetime.date.fromisoformat(dias[-1]) - datetime.date.fromisoformat(x)).days >= n]
        return h[d[-1]] if d else h[dias[0]]
    r7, r30 = ref(7), ref(30)
    filas, parados = [], []
    for k, v in ult.items():
        if not isinstance(v, (int, float)):
            continue
        a, b = r7.get(k), r30.get(k)
        d7 = (v - a) if isinstance(a, (int, float)) else None
        d30 = (v - b) if isinstance(b, (int, float)) else None
        filas.append((k, v, d7, d30))
        ultimos = [h[x].get(k) for x in dias[-5:]]
        if len(ultimos) >= 5 and len(set(ultimos)) == 1:
            parados.append(k)
    ctx.propuesta("datos_tendencia_kpi", "Tendencia de indicadores", tabla(["Indicador", "Hoy", "Cambio 7 dias", "Cambio 30 dias"], filas) + "\n\nSin moverse en 5 dias: %s" % (", ".join(parados) or "ninguno"), "informe")
    ctx.estado("datos_tendencia_kpi", {"dias": len(dias), "filas": filas, "parados_5_dias": parados})
    return R("%d indicadores con tendencia; %d parados 5 dias" % (len(filas), len(parados)), len(parados), 1 if parados else 0)


@motor("datos_alertas_caida", "datos", "Detecta caidas bruscas en paginas publicadas, tamaño del mapa del sitio y motores que fallan varios dias seguidos, y las pone arriba del informe.")
def datos_alertas_caida(ctx):
    alertas = []
    h = leer_json("estado/kpi_historial.json", {}) or {}
    dias = sorted(h)
    if len(dias) >= 2:
        a, b = h[dias[-2]], h[dias[-1]]
        for k in b:
            if isinstance(b[k], (int, float)) and isinstance(a.get(k), (int, float)) and a[k] > 20 and b[k] < a[k] * 0.9:
                alertas.append("«%s» bajo de %s a %s (mas del 10 %%)" % (k, a[k], b[k]))
    import os
    d = os.path.join(RAIZ, "estado", "historial")
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        lin = [json.loads(x) for x in open(os.path.join(d, f), encoding="utf-8").read().splitlines()[-4:] if x.strip()]
        if len(lin) >= 3 and all(not e.get("ok", True) for e in lin[-3:]):
            alertas.append("el motor %s lleva 3 ejecuciones seguidas con fallo" % f.replace(".jsonl", ""))
    pc = leer_json("estado/puerta_calidad.json", {}) or {}
    if len(pc.get("rechazados", [])) >= 5:
        alertas.append("la puerta de calidad revirtio %d cambios hoy" % len(pc["rechazados"]))
    n_idx = len(indexables(ctx))
    previo = (leer_json("estado/datos_alertas_caida.json", {}) or {}).get("resultado", {}).get("paginas_indexables")
    if previo and n_idx < previo * 0.95:
        alertas.append("las paginas indexables bajaron de %s a %s" % (previo, n_idx))
    ctx.estado("datos_alertas_caida", {"paginas_indexables": n_idx, "alertas": alertas})
    return R("%d alertas" % len(alertas), len(alertas), 1 if alertas else 0, top=alertas[0] if alertas else None)


# ------------------------------------------------------------------ velocidad real (idea de la capa de evolucion)
@motor("calidad_velocidad_real", "calidad", "Mide con PageSpeed Insights (API gratuita de Google) la velocidad en movil de las paginas clave y guarda nota, LCP y CLS, rotando 3 paginas por vuelta.", freq="semanal")
def calidad_velocidad_real(ctx):
    if ctx.sin_red:
        return R("sin red", 0, 0)
    base = [ctx.sitio.web + "/"] + [t["url"] for t in temas(ctx, 5, lang_base(ctx))] + [cta_url(ctx, "es").split("#")[0]]
    base = list(dict.fromkeys(base))
    prev = leer_json("estado/calidad_velocidad_real.json", {}) or {}
    hist = (prev.get("resultado") or {}).get("paginas", {})
    orden = sorted(base, key=lambda u: hist.get(u, {}).get("fecha", ""))
    res = {}
    for u in orden[:3]:
        api = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed?strategy=mobile&category=performance&url=" + urllib.parse.quote(u, safe="")
        st, body, _, _ = _get(api, 60, 2_000_000)
        if st != 200:
            res[u] = {"fecha": hoy(), "error": "HTTP %s" % st}
            continue
        try:
            j = json.loads(body)
            lh = j["lighthouseResult"]
            a = lh["audits"]
            res[u] = {"fecha": hoy(), "nota": round(lh["categories"]["performance"]["score"] * 100), "lcp_s": round(a["largest-contentful-paint"]["numericValue"] / 1000, 1),
                      "cls": round(a["cumulative-layout-shift"]["numericValue"], 3), "tbt_ms": round(a["total-blocking-time"]["numericValue"])}
        except Exception:
            res[u] = {"fecha": hoy(), "error": "respuesta no valida"}
    hist.update(res)
    ok = {u: v for u, v in hist.items() if "nota" in v}
    malas = [u for u, v in ok.items() if v["nota"] < 70]
    ctx.estado("calidad_velocidad_real", {"paginas": hist, "bajo_70": malas})
    cuerpo = tabla(["Pagina", "Nota movil", "LCP s", "CLS", "TBT ms", "Fecha"], [(u, v.get("nota", v.get("error")), v.get("lcp_s", ""), v.get("cls", ""), v.get("tbt_ms", ""), v.get("fecha")) for u, v in hist.items()])
    ctx.propuesta("calidad_velocidad_real", "Velocidad real en movil (PageSpeed)", cuerpo, "informe")
    return R("%d paginas medidas hoy; %d con nota bajo 70" % (len(res), len(malas)), len(malas), 1 if malas else 0, top=("Mejorar velocidad movil en %s" % malas[0]) if malas else None)


# ------------------------------------------------------------------ vigilancia de normas (idea de la capa de evolucion)
@motor("cumplimiento_cambios_normativa", "cumplimiento", "Vigila las paginas oficiales de las normas que afectan al negocio y avisa cuando su texto cambia, para revisar los avisos legales de la web.", freq="semanal")
def cumplimiento_cambios_normativa(ctx):
    fuentes = ctx.cfg.get("normativa") or []
    if ctx.sin_red or not fuentes:
        return R("sin red o sin fuentes configuradas", 0, 0)
    ruta = "estado/normativa_hashes.json"
    prev = leer_json(ruta, {}) or {}
    cambios, filas = [], []
    for f in fuentes:
        st, body, _, _ = _get(f["url"], 15, 600_000)
        if st != 200:
            filas.append((f["nombre"], "HTTP %s" % st, ""))
            continue
        t = re.sub(r"\s+", " ", limpia(body.decode("utf-8", "ignore")))
        h = hashlib.sha256(t.encode()).hexdigest()[:16]
        antes = prev.get(f["nombre"], {}).get("hash")
        if antes and antes != h:
            cambios.append(f["nombre"])
        prev[f["nombre"]] = {"hash": h, "fecha": hoy(), "url": f["url"], "cambio_detectado": hoy() if (antes and antes != h) else prev.get(f["nombre"], {}).get("cambio_detectado")}
        filas.append((f["nombre"], "cambio" if f["nombre"] in cambios else ("primera lectura" if not antes else "sin cambios"), f["url"]))
    guardar_json(ruta, prev)
    cuerpo = tabla(["Norma o guia", "Estado", "Fuente"], filas) + "\n\nSi hay cambio: leer la pagina oficial, decidir si afecta a los avisos de la web y, solo entonces, actualizarlos. El motor no interpreta la norma.\n"
    ctx.propuesta("cumplimiento_cambios_normativa", "Cambios en normas oficiales", cuerpo, "informe")
    return R("%d fuentes vigiladas; %d con cambios" % (len(fuentes), len(cambios)), len(cambios), 1 if cambios else 0, top=("Revisar cambio en la norma: %s" % cambios[0]) if cambios else None)


@motor("leg_cookies_consentimiento", "cumplimiento", "Comprueba que la medicion y los scripts de terceros solo arrancan tras aceptar cookies, y que el aviso ofrece Aceptar y Rechazar con el mismo peso.")
def leg_cookies_consentimiento(ctx):
    ps = indexables(ctx)
    sin_aviso, terceros_sin_consent = [], []
    rx3 = re.compile(r"googletagmanager|google-analytics|facebook\.net|connect\.facebook|analytics\.tiktok|clarity\.ms|hotjar", re.I)
    con_analitica = 0
    for p in ps:
        h = leer_texto(p.ruta)
        usa = "analitica.js" in h
        con_analitica += usa
        if rx3.search(h):
            terceros_sin_consent.append(p.ruta)
        if not usa and p.ruta in ctx.cfg.get("portadas", []):
            sin_aviso.append(p.ruta)
    js = leer_texto("analitica.js")
    reglas = {"acepta y rechaza": bool(re.search(r"Rechazar|Reject", js)) and bool(re.search(r"Aceptar|Accept", js)), "no mide si rechaza": "if (!acepto()) return" in js,
              "boton para cambiar la decision": "c16-ck" in js, "sin terceros publicitarios": not terceros_sin_consent}
    mal = [k for k, v in reglas.items() if not v]
    cuerpo = tabla(["Regla", "Cumple"], [(k, "si" if v else "NO") for k, v in reglas.items()]) + "\n\nPaginas con analitica propia: %d de %d. Portadas sin ella: %s. Paginas con scripts de terceros de medicion: %d.\n" % (con_analitica, len(ps), ", ".join(sin_aviso) or "ninguna", len(terceros_sin_consent))
    ctx.propuesta("leg_cookies_consentimiento", "Consentimiento de cookies y medicion", cuerpo, "informe")
    ctx.estado("leg_cookies_consentimiento", {"reglas": reglas, "paginas_con_analitica": con_analitica, "portadas_sin_analitica": sin_aviso, "terceros": len(terceros_sin_consent)})
    return R("cookies: %d de %d reglas cumplidas%s" % (len(reglas) - len(mal), len(reglas), (" (falla: %s)" % ", ".join(mal)) if mal else ""), len(mal) + len(sin_aviso), 1 if (mal or sin_aviso) else 0)
