# -*- coding: utf-8 -*-
"""AUDITOR DEL EMBUDO DE VENTAS (diario).
Funcion: revisa cada pagina publica (.html) y comprueba que tenga un enlace al escaner gratis (#scanner), un camino a PRO
(#planes o el enlace de pago de Stripe), que todos los enlaces de Stripe sean el mismo que el de la portada, y que las paginas
en ingles no tengan botones en espanol (por ejemplo "Hazte PRO").
Metrica: porcentaje de paginas con los dos botones, lista de paginas a las que les falta alguno y enlaces de Stripe distintos.
Solo lee; escribe data/motores/embudo.json. Con --seco solo muestra el resultado. Siempre termina bien (exit 0)."""
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRIPE = re.compile(r"https://buy\.stripe\.com/[A-Za-z0-9_\-]+")
ES_CTA = re.compile(r"Hazte PRO|Gratis|Prueba gratis|Empieza ya", re.I)


def paginas():
    pats = ["index.html", "canciones/*.html", "guides/*.html", "guias/*.html", "songs/*/index.html", "canciones-genero/*/index.html"]  # legal.html no es pagina de venta
    out = []
    for p in pats:
        out += sorted(glob.glob(os.path.join(RAIZ, p)))
    return out


def analizar(html, canonico):
    """Devuelve dict con los resultados de una pagina (funcion probable en tests)."""
    scanner = bool(re.search(r'href=["\'][^"\']*#(scanner|letras|studio|dj|coach|sellos|songs)["\']', html))  # cualquier entrada gratis
    stripes = STRIPE.findall(html)
    pro = bool(re.search(r'href=["\'][^"\']*#planes["\']', html)) or bool(stripes)
    malos = sorted({s for s in stripes if canonico and s != canonico})
    m = re.search(r"<html[^>]*\blang=\"([a-zA-Z\-]+)\"", html)
    lang = m.group(1).lower() if m else ""
    es_en_en = []
    if lang.startswith("en"):
        for b in re.findall(r"<(?:button|a)\b[^>]*>(.*?)</(?:button|a)>", html, re.S):
            t = re.sub(r"<[^>]+>", "", b).strip()
            if t and len(t) < 60 and ES_CTA.search(t):
                es_en_en.append(t)
    return {"scanner": scanner, "pro": pro, "stripe_distintos": malos, "cta_espanol_en_ingles": sorted(set(es_en_en))[:5], "lang": lang}


def main():
    seco = "--seco" in sys.argv
    try:
        idx = open(os.path.join(RAIZ, "index.html"), encoding="utf-8", errors="ignore").read()
        s = STRIPE.findall(idx)
        canonico = s[0] if s else ""
        pags = paginas()
        con_ambos, sin_scanner, sin_pro, mal_stripe, mal_idioma = 0, [], [], [], []
        for p in pags:
            rel = os.path.relpath(p, RAIZ)
            r = analizar(open(p, encoding="utf-8", errors="ignore").read(), canonico)
            if r["scanner"] and r["pro"]:
                con_ambos += 1
            if not r["scanner"]:
                sin_scanner.append(rel)
            if not r["pro"]:
                sin_pro.append(rel)
            if r["stripe_distintos"]:
                mal_stripe.append({"pagina": rel, "enlaces": r["stripe_distintos"]})
            if r["cta_espanol_en_ingles"]:
                mal_idioma.append({"pagina": rel, "textos": r["cta_espanol_en_ingles"]})
        n = len(pags)
        sal = {"fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "paginas_revisadas": n,
               "enlace_stripe_oficial_en_portada": bool(canonico), "enlaces_stripe_distintos_en_portada": len(set(s)),
               "pct_paginas_con_ambos_botones": round(100.0 * con_ambos / n, 1) if n else 0.0,
               "paginas_sin_escaner": len(sin_scanner), "paginas_sin_camino_a_pro": len(sin_pro),
               "sin_escaner_lista": sin_scanner[:50], "sin_pro_lista": sin_pro[:50],
               "stripe_distinto": mal_stripe[:50], "botones_en_espanol_en_paginas_en_ingles": mal_idioma[:50]}
        print("Embudo: %s%% con ambos botones (%d paginas); sin escaner %d; sin PRO %d; stripe distinto %d; ES en EN %d" % (
            sal["pct_paginas_con_ambos_botones"], n, len(sin_scanner), len(sin_pro), len(mal_stripe), len(mal_idioma)))
        if not seco:
            os.makedirs(os.path.join(RAIZ, "data", "motores"), exist_ok=True)
            json.dump(sal, open(os.path.join(RAIZ, "data", "motores", "embudo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception as ex:
        print("Embudo: error controlado:", ex)


if __name__ == "__main__":
    main()
    sys.exit(0)
