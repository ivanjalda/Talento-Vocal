# -*- coding: utf-8 -*-
"""MOTOR: PAGINAS POR GENERO (para que Google encuentre las canciones por estilo).
Que hace: con la biblioteca de canciones (data/library/index.json) crea una pagina por cada genero (6),
en ingles (/songs/<genero>/) y en español (/canciones-genero/<genero>/), mas las dos portadas de indice.
Cada pagina cuenta las canciones reales, lista las 30 primeras y lleva botones para escanear la voz gratis y para PRO.
Metrica: paginas creadas o cambiadas, paginas totales y canciones cubiertas (data/motores/paginas_genero.json).
Uso: python3 scripts/c16_paginas_genero.py [--seco]   (--seco = solo calcula y muestra, no escribe nada)
Repetirlo el mismo dia da exactamente el mismo resultado."""
import c16_html as h


def main():
    es_seco = h.seco()
    todas = h.cargar_biblioteca()
    estados = {"nuevo": 0, "cambiado": 0, "igual": 0}
    paginas = []
    for clave, _, _ in h.coleccion_lista("en", "genero", todas):
        canc = h.seleccionar(todas, "genero", clave)
        nom = {l: canc[0]["genre_name"][l] for l in ("en", "es")}
        for lang in ("en", "es"):
            ruta = (h.ruta_en(clave, "genero") if lang == "en" else h.ruta_es(clave, "genero")) + "index.html"
            html = h.pagina_coleccion(lang, "genero", clave, canc, todas, None, None, nom[lang], nom["es" if lang == "en" else "en"], len(todas))
            estados[h.escribir(ruta, html, es_seco)] += 1
            paginas.append(ruta)
    for lang, ruta in (("en", "songs/index.html"), ("es", "canciones-genero/index.html")):
        estados[h.escribir(ruta, h.pagina_indice(lang, todas), es_seco)] += 1
        paginas.append(ruta)
    metrica = {"generos": len(h.coleccion_lista("en", "genero", todas)), "paginas": len(paginas), "paginas_nuevas": estados["nuevo"],
               "paginas_cambiadas": estados["cambiado"], "paginas_iguales": estados["igual"], "canciones_cubiertas": len(todas), "seco": es_seco}
    estable = {k: v for k, v in metrica.items() if k not in ("paginas_nuevas", "paginas_cambiadas", "paginas_iguales", "seco")}
    h.guardar_metrica("paginas_genero", estable, es_seco)  # lo guardado no cambia al repetir el mismo dia
    print("paginas_genero:", metrica)


if __name__ == "__main__":
    main()
