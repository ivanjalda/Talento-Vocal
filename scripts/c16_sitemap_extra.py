# -*- coding: utf-8 -*-
"""MOTOR: MAPA DEL SITIO COMPLETO (sitemap extra).
Que hace: el motor de crecimiento rehace sitemap.xml cada dia y puede dejar fuera paginas que no conoce
(guias, paginas de genero y de tema). Este motor mira todas las paginas .html de guides/, guias/, songs/ y
canciones-genero/ y añade a sitemap.xml las que falten (sin duplicados y dejando el XML valido).
Tambien guarda la lista de direcciones añadidas en data/indexnow_extra.json para avisar a los buscadores (IndexNow).
Metrica: paginas encontradas, ya estaban, añadidas (data/motores/sitemap_extra.json).
Uso: python3 scripts/c16_sitemap_extra.py [--seco]   (--seco = solo calcula y muestra, no escribe nada)"""
import json
import os
import re
import xml.etree.ElementTree as ET

import c16_html as h

CARPETAS = ("guides", "guias", "songs", "canciones-genero")
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def norm(u):
    return re.sub(r"index\.html$", "", u)


def url_de_pagina(ruta_rel, html):
    m = re.search(r'<link rel="canonical" href="([^"]+)"', html)
    if m and m.group(1).startswith(h.SITE):
        return m.group(1)
    return h.SITE + ruta_rel.replace(os.sep, "/")


def main():
    es_seco = h.seco()
    sm_ruta = os.path.join(h.RAIZ, "sitemap.xml")
    with open(sm_ruta, encoding="utf-8") as f:
        texto = f.read()
    existentes = {norm(e.text.strip()) for e in ET.fromstring(texto.encode("utf-8")).iter(NS + "loc") if e.text}
    paginas, nuevas = [], []
    for carpeta in CARPETAS:
        for dp, _, fs in os.walk(os.path.join(h.RAIZ, carpeta)):
            for fn in sorted(fs):
                if fn.endswith(".html"):
                    paginas.append(os.path.relpath(os.path.join(dp, fn), h.RAIZ))
    vistos = set(existentes)
    for ruta in sorted(paginas):
        with open(os.path.join(h.RAIZ, ruta), encoding="utf-8") as f:
            u = url_de_pagina(ruta, f.read())
        if norm(u) not in vistos:
            vistos.add(norm(u))
            nuevas.append(u)
    if nuevas and not es_seco:
        lineas = "".join("  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>0.6</priority></url>\n" % (u, h.HOY) for u in nuevas)
        texto = texto.replace("</urlset>", lineas + "</urlset>")
        ET.fromstring(texto.encode("utf-8"))  # comprueba que sigue siendo XML valido antes de guardar
        with open(sm_ruta, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)
        with open(os.path.join(h.RAIZ, "data", "indexnow_extra.json"), "w", encoding="utf-8") as f:
            json.dump({"fecha": h.HOY, "urls": nuevas}, f, ensure_ascii=False, indent=1)
            f.write("\n")
    metrica = {"paginas_encontradas": len(paginas), "ya_estaban": len(paginas) - len(nuevas), "añadidas": len(nuevas), "seco": es_seco}
    h.guardar_metrica("sitemap_extra", metrica, es_seco)
    print("sitemap_extra: añadidas %d" % len(nuevas), metrica)


if __name__ == "__main__":
    main()
