# -*- coding: utf-8 -*-
"""MOTOR: REVISOR DE ENLACES INTERNOS.
Que hace: recorre todas las paginas .html del sitio, mira cada enlace o imagen interno (href/src que empieza por /,
por https://singvoz.com/ o que es relativo) y comprueba que el archivo existe (una carpeta con / final apunta a su index.html;
se ignoran #ancla y ?consulta). Solo informa: termina siempre sin error para no parar el trabajo diario.
Metrica: paginas revisadas, enlaces revisados y enlaces rotos (data/motores/enlaces.json con la lista de rotos).
Uso: python3 scripts/c16_enlaces.py [--seco]   (--seco = solo calcula y muestra, no escribe nada)"""
import os
import re
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

import c16_html as h

IGNORAR_DIRS = {".git", "node_modules", ".github"}
ESQUEMAS = ("mailto:", "tel:", "javascript:", "data:", "sms:", "whatsapp:")


class Enlaces(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lista = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        for a in ("href", "src"):
            v = d.get(a)
            if v and tag in ("a", "link", "img", "script", "source", "iframe", "area"):
                if tag == "link" and d.get("rel") in ("canonical", "alternate"):
                    pass  # tambien se revisan: deben apuntar a paginas que existen
                self.lista.append(v.strip())


def destino(pagina_rel, enlace):
    """Devuelve la ruta (relativa a RAIZ) a comprobar, o None si no es interno."""
    if not enlace or enlace.startswith("#") or enlace.lower().startswith(ESQUEMAS) or enlace.startswith("//"):
        return None
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", enlace) and not enlace.startswith(h.SITE.rstrip("/")):
        return None
    if enlace.startswith(h.SITE.rstrip("/")):
        enlace = enlace[len(h.SITE.rstrip("/")):] or "/"
    p = unquote(urlsplit(enlace).path)
    if p == "":
        return None
    if p.startswith("/"):
        ruta = p.lstrip("/")
    else:
        ruta = os.path.normpath(os.path.join(os.path.dirname(pagina_rel), p)).replace(os.sep, "/")
        if ruta.startswith(".."):
            return ruta
    if ruta in ("", ".") or ruta.endswith("/"):
        ruta = os.path.join(ruta, "index.html")
    return ruta


def existe(ruta):
    ap = os.path.join(h.RAIZ, ruta)
    if os.path.isfile(ap):
        return True
    return os.path.isdir(ap) and os.path.isfile(os.path.join(ap, "index.html"))


def main():
    es_seco = h.seco()
    paginas = []
    for dp, ds, fs in os.walk(h.RAIZ):
        ds[:] = [d for d in ds if d not in IGNORAR_DIRS]
        for fn in fs:
            if fn.endswith(".html"):
                paginas.append(os.path.relpath(os.path.join(dp, fn), h.RAIZ).replace(os.sep, "/"))
    paginas.sort()
    total, rotos = 0, []
    for pg in paginas:
        with open(os.path.join(h.RAIZ, pg), encoding="utf-8", errors="replace") as f:
            p = Enlaces()
            p.feed(f.read())
        for enl in sorted(set(p.lista)):
            ruta = destino(pg, enl)
            if ruta is None:
                continue
            total += 1
            if not existe(ruta):
                rotos.append({"pagina": pg, "enlace": enl})
    metrica = {"paginas": len(paginas), "enlaces": total, "rotos": len(rotos), "seco": es_seco}
    h.guardar_metrica("enlaces", metrica, es_seco, extra={"paginas": len(paginas), "enlaces": total, "rotos": rotos})
    print("enlaces:", metrica)
    for r in rotos[:40]:
        print("  ROTO:", r["pagina"], "->", r["enlace"])
    if len(rotos) > 40:
        print("  ... y %d más (ver data/motores/enlaces.json)" % (len(rotos) - 40))


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # informa, no rompe el trabajo diario
        print("enlaces: error inesperado:", e)
