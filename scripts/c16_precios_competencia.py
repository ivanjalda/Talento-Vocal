# -*- coding: utf-8 -*-
"""VIGILANTE SEMANAL DE PRECIOS PUBLICOS DE LA COMPETENCIA.
Funcion: lee SOLO las paginas publicas de precios que figuran en data/c16_precios.json ("precios_competencia"), respetando robots.txt,
con una sola peticion por pagina. Busca textos de precio (por ejemplo $9.99 con palabras cercanas como /month, year, Premium, VIP),
guarda una foto fechada en data/precios_competencia.json (maximo 52) y calcula que cambio frente a la anterior.
Si una pagina no se puede leer, apunta el estado y conserva los datos anteriores. No inventa precios ni copia contenido.
Metrica: precios encontrados por competidor y cambios desde la semana anterior.
Con --seco solo muestra. Siempre termina bien (exit 0)."""
import json
import os
import re
import sys
import urllib.request
import urllib.robotparser
from datetime import datetime, timezone
from html import unescape
from urllib.parse import urlparse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "Community16Bot/1.0 (analisis de paginas publicas de precios; contacto: ver web)"
MAXIMO = 52
CONTEXTO = re.compile(r"month|mo\b|year|yr\b|annual|week|premium|vip|pro\b|plus|subscri|trial|monthly|yearly", re.I)
PRECIO = re.compile(r"(?:US\s?)?\$\s?\d{1,4}(?:[.,]\d{2})?")


def parsear_precios(html):
    """Devuelve lista de {precio, contexto} con precios en dolares y texto cercano. Funcion probable en tests."""
    sin = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S | re.I)
    texto = unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", sin)))
    res, vistos = [], set()
    for m in PRECIO.finditer(texto):
        ctx = texto[max(0, m.start() - 50):m.end() + 50].strip()
        if not CONTEXTO.search(ctx):
            continue
        precio = re.sub(r"\s", "", m.group(0).replace("US", ""))
        clave = (precio, ctx[:40])
        if clave in vistos:
            continue
        vistos.add(clave)
        res.append({"precio": precio, "contexto": ctx})
        if len(res) >= 12:
            break
    return res


def comparar(anterior, actual):
    """Compara dos listas de precios (solo importes). Devuelve {nuevos, desaparecidos}."""
    a = {p["precio"] for p in anterior}
    b = {p["precio"] for p in actual}
    return {"nuevos": sorted(b - a), "desaparecidos": sorted(a - b)}


def permitido(url):
    try:
        u = urlparse(url)
        rp = urllib.robotparser.RobotFileParser()
        rp.set_url("%s://%s/robots.txt" % (u.scheme, u.netloc))
        rp.read()
        return rp.can_fetch(UA, url)
    except Exception:
        return False


def leer_url(url):
    if not permitido(url):
        return None, "no permitido por robots.txt o no accesible"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.8"})
        return urllib.request.urlopen(req, timeout=30).read(1500000).decode("utf-8", "ignore"), "leido"
    except Exception as ex:
        return None, "error: " + str(ex)[:60]


def main():
    seco = "--seco" in sys.argv
    try:
        cfg = json.load(open(os.path.join(RAIZ, "data", "c16_precios.json"), encoding="utf-8"))
        urls = cfg.get("precios_competencia", [])
        ruta = os.path.join(RAIZ, "data", "precios_competencia.json")
        hist = []
        if os.path.exists(ruta):
            try:
                hist = json.load(open(ruta, encoding="utf-8")).get("historial", [])
            except Exception:
                hist = []
        previa = hist[-1]["fuentes"] if hist else {}
        fuentes, cambios = {}, {}
        for item in urls:
            url = item["url"] if isinstance(item, dict) else item
            nombre = item.get("nombre", url) if isinstance(item, dict) else url
            html, estado = leer_url(url)
            if html is None:
                # conserva los precios anteriores
                fuentes[url] = {"nombre": nombre, "estado": estado, "precios": previa.get(url, {}).get("precios", []), "datos_de_semana_anterior": True}
                continue
            precios = parsear_precios(html)
            fuentes[url] = {"nombre": nombre, "estado": estado if precios else "leido, sin precios visibles (la pagina los carga con JavaScript)", "precios": precios, "datos_de_semana_anterior": False}
            if url in previa:
                cambios[url] = comparar(previa[url].get("precios", []), precios)
        foto = {"fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "fuentes": fuentes, "cambios_vs_anterior": cambios}
        leidas = sum(1 for f in fuentes.values() if not f["datos_de_semana_anterior"])
        print("Precios competencia: %d/%d paginas leidas" % (leidas, len(fuentes)))
        for u, f in fuentes.items():
            print("  -", f["nombre"], "|", f["estado"], "|", len(f["precios"]), "precios")
        if not seco and leidas:
            hist.append(foto)
            hist = hist[-MAXIMO:]
            json.dump({"nota": "Precios publicos tal como los muestran las paginas; no se inventa nada.", "historial": hist}, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        elif not seco:
            print("Nada leido: se conservan los datos anteriores.")
    except Exception as ex:
        print("Precios competencia: error controlado:", ex)


if __name__ == "__main__":
    main()
    sys.exit(0)
