# -*- coding: utf-8 -*-
"""MOTOR: REVISOR DE DATOS ESTRUCTURADOS (JSON-LD).
Que hace: abre todas las paginas .html, lee cada bloque <script type="application/ld+json"> y comprueba que es JSON valido,
que tiene @context y @type, y que cada FAQPage tiene mainEntity con preguntas (name) y respuestas (acceptedAnswer.text).
Ademas REPARA: si una pagina no tiene ningun bloque (p. ej. porque un generador diario la reescribio sin ellos), le pone uno
basico y cierto (WebPage o CollectionPage con su titulo, descripcion, direccion y la marca). Termina siempre sin error.
Metrica: paginas revisadas, bloques revisados, FAQ revisadas, paginas reparadas y errores (data/motores/datos_estructurados.json con la lista de errores).
Uso: python3 scripts/c16_datos_estructurados.py [--seco]   (--seco = solo calcula y muestra, no escribe nada)"""
import json
import os
import re

import c16_html as h

IGNORAR_DIRS = {".git", "node_modules", ".github"}
PAT = re.compile(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)


def nodos(doc):
    if isinstance(doc, dict):
        if "@graph" in doc and isinstance(doc["@graph"], list):
            for n in doc["@graph"]:
                yield n, doc.get("@context")
        else:
            yield doc, doc.get("@context")
    elif isinstance(doc, list):
        for d in doc:
            yield from nodos(d)


def revisar_faq(nodo):
    errs = []
    me = nodo.get("mainEntity")
    if not isinstance(me, list) or not me:
        return ["FAQPage sin mainEntity"]
    for i, q in enumerate(me, 1):
        if not isinstance(q, dict) or not q.get("name"):
            errs.append("pregunta %d sin name" % i)
            continue
        ans = q.get("acceptedAnswer")
        if not isinstance(ans, dict) or not str(ans.get("text", "")).strip():
            errs.append("pregunta %d sin acceptedAnswer.text" % i)
    return errs


def bloque_basico(html, rel):
    t = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
    if not t or "</head>" not in html:
        return None
    d = re.search(r'<meta name="description" content="([^"]*)"', html)
    c = re.search(r'<link rel="canonical" href="([^"]*)"', html)
    url = c.group(1) if c else "https://singvoz.com/" + rel.replace("index.html", "")
    ld = {"@context": "https://schema.org", "@type": "CollectionPage" if rel.endswith("index.html") and "/" in rel else "WebPage",
          "name": t.group(1).strip(), "url": url,
          "publisher": {"@type": "Organization", "name": "SingVoz (Community16 LLC)", "url": "https://singvoz.com/", "logo": "https://singvoz.com/logo.png"}}
    if d:
        ld["description"] = d.group(1)
    return html.replace("</head>", '<script type="application/ld+json">%s</script></head>' % json.dumps(ld, ensure_ascii=False), 1)


def main():
    es_seco = h.seco()
    paginas, bloques, faqs, errores, reparadas = 0, 0, 0, [], []
    for dp, ds, fs in os.walk(h.RAIZ):
        ds[:] = [d for d in ds if d not in IGNORAR_DIRS]
        for fn in sorted(fs):
            if not fn.endswith(".html"):
                continue
            rel = os.path.relpath(os.path.join(dp, fn), h.RAIZ).replace(os.sep, "/")
            paginas += 1
            with open(os.path.join(dp, fn), encoding="utf-8", errors="replace") as f:
                html = f.read()
            if not PAT.search(html):
                nuevo = bloque_basico(html, rel)
                if nuevo:
                    reparadas.append(rel)
                    if not es_seco:
                        with open(os.path.join(dp, fn), "w", encoding="utf-8") as f:
                            f.write(nuevo)
                    html = nuevo
            for raw in PAT.findall(html):
                bloques += 1
                try:
                    doc = json.loads(raw)
                except Exception as e:
                    errores.append({"pagina": rel, "error": "JSON no valido: %s" % e})
                    continue
                for nodo, ctx in nodos(doc):
                    if not isinstance(nodo, dict):
                        errores.append({"pagina": rel, "error": "bloque que no es un objeto"})
                        continue
                    if not ctx:
                        errores.append({"pagina": rel, "error": "falta @context"})
                    if not nodo.get("@type"):
                        errores.append({"pagina": rel, "error": "falta @type"})
                    tipos = nodo.get("@type")
                    tipos = tipos if isinstance(tipos, list) else [tipos]
                    if "FAQPage" in tipos:
                        faqs += 1
                        for e in revisar_faq(nodo):
                            errores.append({"pagina": rel, "error": e})
    metrica = {"paginas": paginas, "bloques": bloques, "faq": faqs, "reparadas": len(reparadas), "errores": len(errores), "seco": es_seco}
    h.guardar_metrica("datos_estructurados", metrica, es_seco, extra={"errores": errores, "reparadas": reparadas})
    print("datos_estructurados:", metrica)
    for e in errores[:40]:
        print("  ERROR:", e["pagina"], "-", e["error"])


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("datos_estructurados: error inesperado:", e)
