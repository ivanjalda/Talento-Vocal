# -*- coding: utf-8 -*-
"""MOTOR: PAGINAS POR TEMA (libertad, noche en la ciudad, amor propio, volver a casa, segunda oportunidad, verano).
Que hace: con la biblioteca de canciones (data/library/index.json) crea una pagina por cada tema (6),
en ingles (/songs/theme-<tema>/) y en español (/canciones-genero/tema-<tema>/).
Cada pagina cuenta las canciones reales, lista las 30 primeras y lleva botones para escanear la voz gratis y para PRO.
Metrica: paginas creadas o cambiadas, paginas totales y canciones cubiertas (data/motores/paginas_tema.json).
Uso: python3 scripts/c16_paginas_tema.py [--seco]   (--seco = solo calcula y muestra, no escribe nada)
Repetirlo el mismo dia da exactamente el mismo resultado."""
import c16_html as h


def main():
    es_seco = h.seco()
    todas = h.cargar_biblioteca()
    estados = {"nuevo": 0, "cambiado": 0, "igual": 0}
    paginas = []
    for clave, _, _ in h.coleccion_lista("en", "tema", todas):
        canc = h.seleccionar(todas, "tema", clave)
        nom = {l: canc[0]["theme"][l] for l in ("en", "es")}
        for lang in ("en", "es"):
            ruta = (h.ruta_en(clave, "tema") if lang == "en" else h.ruta_es(clave, "tema")) + "index.html"
            html = h.pagina_coleccion(lang, "tema", clave, canc, todas, None, None, nom[lang], nom["es" if lang == "en" else "en"], len(todas))
            estados[h.escribir(ruta, html, es_seco)] += 1
            paginas.append(ruta)
    metrica = {"temas": len(h.coleccion_lista("en", "tema", todas)), "paginas": len(paginas), "paginas_nuevas": estados["nuevo"],
               "paginas_cambiadas": estados["cambiado"], "paginas_iguales": estados["igual"], "canciones_cubiertas": len(todas), "seco": es_seco}
    estable = {k: v for k, v in metrica.items() if k not in ("paginas_nuevas", "paginas_cambiadas", "paginas_iguales", "seco")}
    h.guardar_metrica("paginas_tema", estable, es_seco)  # lo guardado no cambia al repetir el mismo dia
    print("paginas_tema:", metrica)


if __name__ == "__main__":
    main()
