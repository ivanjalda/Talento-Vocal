# -*- coding: utf-8 -*-
"""REVISOR DE ACCESIBILIDAD Y BASICOS DE SEO (diario).
Funcion: revisa todas las paginas .html: idioma (<html lang>), titulo, descripcion, viewport, imagenes sin texto alternativo (alt),
botones o enlaces sin texto que se pueda leer, y ids repetidos en la portada.
Metrica: cuantos problemas hay de cada tipo y las 30 paginas con mas problemas.
Solo lee; escribe data/motores/accesibilidad.json. Con --seco solo muestra. Siempre termina bien (exit 0)."""
import glob
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def revisar(html):
    """Cuenta problemas de una pagina (funcion probable en tests)."""
    p = Counter()
    if not re.search(r"<html[^>]*\blang=[\"'][a-zA-Z\-]+[\"']", html):
        p["sin_lang"] += 1
    t = re.search(r"<title[^>]*>(.*?)</title>", html, re.S)
    if not t or not t.group(1).strip():
        p["sin_titulo"] += 1
    if not re.search(r'<meta[^>]+name=["\']description["\'][^>]+content=["\'][^"\']+', html):
        p["sin_descripcion"] += 1
    if not re.search(r'<meta[^>]+name=["\']viewport', html):
        p["sin_viewport"] += 1
    for im in re.findall(r"<img\b[^>]*>", html):
        if not re.search(r"\balt=", im):
            p["img_sin_alt"] += 1
    sin_scripts = re.sub(r"<(script|style)\b.*?</\1>", "", html, flags=re.S | re.I)
    for tag in ("button", "a"):
        for m in re.finditer(r"<%s\b([^>]*)>(.*?)</%s>" % (tag, tag), sin_scripts, re.S | re.I):
            attrs, inner = m.group(1), m.group(2)
            if re.search(r"aria-label=[\"'][^\"']+|\btitle=[\"'][^\"']+", attrs):
                continue
            if re.search(r"data-i18n", attrs):
                continue  # el texto lo pone el traductor de la web
            texto = re.sub(r"<[^>]+>", "", inner).strip()
            if not texto and not re.search(r"<img\b[^>]*\balt=[\"'][^\"']+", inner):
                if tag == "a" and not re.search(r"\bhref=", attrs):
                    continue
                p["boton_enlace_sin_texto" if tag == "button" else "enlace_sin_texto"] += 1
    return p


def ids_repetidos(html):
    sin = re.sub(r"<script\b.*?</script>", "", html, flags=re.S | re.I)
    c = Counter(re.findall(r"<[a-zA-Z][^>]*\sid=[\"']([^\"'$]+)[\"']", sin))
    return {k: v for k, v in c.items() if v > 1}


def main():
    seco = "--seco" in sys.argv
    try:
        files = sorted(glob.glob(os.path.join(RAIZ, "**", "*.html"), recursive=True))
        files = [f for f in files if "/.git/" not in f and "/node_modules/" not in f]
        total, por_pag = Counter(), {}
        for f in files:
            c = revisar(open(f, encoding="utf-8", errors="ignore").read())
            if c:
                por_pag[os.path.relpath(f, RAIZ)] = dict(c)
                total.update(c)
        ih = open(os.path.join(RAIZ, "index.html"), encoding="utf-8", errors="ignore").read()
        dup = ids_repetidos(ih)
        peores = sorted(por_pag.items(), key=lambda kv: -sum(kv[1].values()))[:30]
        sal = {"fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "paginas_revisadas": len(files),
               "paginas_con_problemas": len(por_pag), "problemas_por_tipo": dict(total), "total_problemas": sum(total.values()),
               "ids_repetidos_en_portada": dup, "ids_repetidos_cantidad": len(dup),
               "las_30_peores": [{"pagina": k, "problemas": v, "total": sum(v.values())} for k, v in peores]}
        print("Accesibilidad: %d paginas, %d con problemas; por tipo: %s; ids repetidos en portada: %d" % (len(files), len(por_pag), dict(total), len(dup)))
        if not seco:
            os.makedirs(os.path.join(RAIZ, "data", "motores"), exist_ok=True)
            json.dump(sal, open(os.path.join(RAIZ, "data", "motores", "accesibilidad.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception as ex:
        print("Accesibilidad: error controlado:", ex)


if __name__ == "__main__":
    main()
    sys.exit(0)
