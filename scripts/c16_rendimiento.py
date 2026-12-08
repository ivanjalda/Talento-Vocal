# -*- coding: utf-8 -*-
"""PRESUPUESTO DE PESO Y VELOCIDAD (diario).
Funcion: mide cuanto pesa la portada (index.html), cuanto pesan las imagenes que usa la portada y 20 paginas de canciones,
cuantos scripts externos cargan, si las imagenes usan carga diferida (loading="lazy") y si hay meta viewport.
Presupuestos: index.html menor de 400 KB y ninguna imagen png mayor de 500 KB.
Metrica: lista de archivos que pasan el presupuesto. Solo lee; escribe data/motores/rendimiento.json.
Con --seco solo muestra. Siempre termina bien (exit 0)."""
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone
from urllib.parse import urlparse

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_INDEX = 400 * 1024
MAX_PNG = 500 * 1024


def leer(p):
    return open(p, encoding="utf-8", errors="ignore").read()


def imagenes(html, base_dir):
    """Rutas locales de imagenes citadas en <img src>, og:image y link icon."""
    urls = re.findall(r"<img\b[^>]*\bsrc=[\"']([^\"']+)[\"']", html)
    urls += re.findall(r'<meta[^>]+property="og:image"[^>]+content="([^"]+)"', html)
    urls += re.findall(r'<link[^>]+rel="(?:icon|apple-touch-icon)"[^>]+href="([^"]+)"', html)
    res = set()
    for u in urls:
        if u.startswith("data:") or "${" in u:
            continue
        pu = urlparse(u)
        if pu.netloc and pu.netloc not in ("singvoz.com", "www.singvoz.com"):
            continue
        ruta = pu.path
        p = os.path.normpath(os.path.join(RAIZ, ruta.lstrip("/")) if (pu.netloc or ruta.startswith("/")) else os.path.join(base_dir, ruta))
        if os.path.isfile(p) and re.search(r"\.(png|jpe?g|webp|gif|svg|ico)$", p, re.I):
            res.add(p)
    return res


def metricas(html):
    imgs = re.findall(r"<img\b[^>]*>", html)
    lazy = sum(1 for i in imgs if re.search(r'loading=["\']lazy', i))
    ext = [s for s in re.findall(r"<script\b[^>]*\bsrc=[\"']([^\"']+)[\"']", html) if re.match(r"(https?:)?//", s)]
    return {"imgs_en_html": len(imgs), "imgs_con_lazy": lazy, "scripts_externos": len(ext), "scripts_externos_lista": sorted(set(ext))[:10],
            "meta_viewport": bool(re.search(r'<meta[^>]+name=["\']viewport', html))}


def main():
    seco = "--seco" in sys.argv
    try:
        ip = os.path.join(RAIZ, "index.html")
        ih = leer(ip)
        tam_index = os.path.getsize(ip)
        archivos = imagenes(ih, RAIZ)
        muestra = sorted(glob.glob(os.path.join(RAIZ, "canciones", "*.html")))[:20]
        for p in muestra:
            archivos |= imagenes(leer(p), os.path.dirname(p))
        # tambien los png sueltos de la raiz
        pesos = {os.path.relpath(a, RAIZ): os.path.getsize(a) for a in archivos}
        sobre = []
        if tam_index > MAX_INDEX:
            sobre.append({"archivo": "index.html", "kb": round(tam_index / 1024, 1), "limite_kb": 400})
        for r, s in sorted(pesos.items(), key=lambda x: -x[1]):
            if r.lower().endswith(".png") and s > MAX_PNG:
                sobre.append({"archivo": r, "kb": round(s / 1024, 1), "limite_kb": 500})
        mi = metricas(ih)
        mp = [metricas(leer(p)) for p in muestra]
        sal = {"fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "index_kb": round(tam_index / 1024, 1),
               "imagenes_distintas": len(pesos), "imagenes_total_kb": round(sum(pesos.values()) / 1024, 1),
               "imagenes_mas_pesadas": [{"archivo": r, "kb": round(s / 1024, 1)} for r, s in sorted(pesos.items(), key=lambda x: -x[1])[:5]],
               "portada": mi, "paginas_cancion_muestra": len(muestra),
               "canciones_sin_viewport": sum(1 for m in mp if not m["meta_viewport"]),
               "canciones_imgs_sin_lazy": sum(m["imgs_en_html"] - m["imgs_con_lazy"] for m in mp),
               "canciones_scripts_externos": sum(m["scripts_externos"] for m in mp),
               "presupuestos": {"index_max_kb": 400, "png_max_kb": 500}, "fuera_de_presupuesto": sobre}
        print("Rendimiento: index %.1f KB; imagenes %d (%.1f KB); fuera de presupuesto: %d" % (sal["index_kb"], len(pesos), sal["imagenes_total_kb"], len(sobre)))
        for o in sobre:
            print("  -", o)
        if not seco:
            os.makedirs(os.path.join(RAIZ, "data", "motores"), exist_ok=True)
            json.dump(sal, open(os.path.join(RAIZ, "data", "motores", "rendimiento.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception as ex:
        print("Rendimiento: error controlado:", ex)


if __name__ == "__main__":
    main()
    sys.exit(0)
