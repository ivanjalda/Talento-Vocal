# -*- coding: utf-8 -*-
"""MEJORA COMPROBADA A PARTIR DE LA COMPETENCIA (diario, motor 5).
Lee data/competencia.json (temas que los competidores destacan y nosotros no) y, si alguno coincide con algo que SingVoz
YA ofrece de verdad, añade esa pregunta y su respuesta (EN y ES) a los índices de guías, con sus datos para Google.
Una mejora al día como máximo, nunca repite, no copia texto ajeno y no promete nada que no exista.
Comprueba la página después de cambiarla (HTML, datos para Google y enlaces); si algo falla, deshace el cambio.
Cifra: mejoras aplicadas y la de hoy, en data/mejoras_competencia.json. Uso: python3 scripts/c16_mejora_competencia.py [--seco]"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from html import escape
from html.parser import HTMLParser

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SECO = "--seco" in sys.argv or os.environ.get("SECO") == "1"

# Solo hechos ciertos de SingVoz (comprobados en la web el 08/12/2026).
CATALOGO = [
    {"id": "clases", "claves": ["lessons", "lesson", "teacher", "learn", "training", "exercises", "course", "courses", "classes", "clases"],
     "q_en": "Does SingVoz have singing lessons?",
     "a_en": "SingVoz has a free vocal coach: after you scan your voice it builds daily exercises for your voice type (warm-up, breathing, long notes and pitch).",
     "q_es": "¿SingVoz tiene clases de canto?",
     "a_es": "SingVoz tiene un coach vocal gratis: después de escanear tu voz te prepara ejercicios diarios para tu tipo de voz (calentamiento, respiración, notas largas y afinación)."},
    {"id": "afinar", "claves": ["pitch", "tune", "tuning", "autotune", "perfect", "afinar"],
     "q_en": "Can SingVoz fix my pitch?",
     "a_en": "Yes. The SingVoz studio has autotune that tunes your voice to the song's key, free in the browser.",
     "q_es": "¿SingVoz puede afinar mi voz?",
     "a_es": "Sí. El estudio de SingVoz tiene autotune que ajusta tu voz a la tonalidad de la canción, gratis en el navegador."},
    {"id": "grabar", "claves": ["record", "recording", "recordings", "studio", "effects", "audio", "mixing", "grabar"],
     "q_en": "Can I record and download my song?",
     "a_en": "Yes. You record in the SingVoz studio, mix your voice with the beat and download the audio or a vertical video for TikTok or Reels.",
     "q_es": "¿Puedo grabar y descargar mi canción?",
     "a_es": "Sí. Grabas en el estudio de SingVoz, mezclas tu voz con la base y descargas el audio o un vídeo vertical para TikTok o Reels."},
    {"id": "sin_instalar", "claves": ["download", "install", "app", "apps", "iphone", "android", "store", "trial"],
     "q_en": "Do I need to install an app?",
     "a_en": "No. SingVoz works in the browser on mobile and computer. The free plan needs no card.",
     "q_es": "¿Tengo que instalar una aplicación?",
     "a_es": "No. SingVoz funciona en el navegador del móvil y del ordenador. El plan gratis no pide tarjeta."},
    {"id": "canciones", "claves": ["songs", "song", "karaoke", "lyrics", "catalog", "library", "hits", "millions"],
     "q_en": "What songs can I sing on SingVoz?",
     "a_en": "SingVoz has more than 1000 original songs with full lyrics in English and Spanish, plus new songs every day.",
     "q_es": "¿Qué canciones puedo cantar en SingVoz?",
     "a_es": "SingVoz tiene más de 1000 canciones originales con letra completa en inglés y español, y canciones nuevas cada día."},
    {"id": "redes", "claves": ["share", "social", "tiktok", "video", "videos", "reels", "community", "followers", "fans"],
     "q_en": "Can I post my SingVoz songs on TikTok or Reels?",
     "a_en": "Yes. You get a free licence to use SingVoz songs in your social media posts (TikTok, Instagram Reels, YouTube Shorts, Facebook and similar) crediting SingVoz.",
     "q_es": "¿Puedo publicar mis canciones de SingVoz en TikTok o Reels?",
     "a_es": "Sí. Tienes una licencia gratuita para usar las canciones de SingVoz en tus publicaciones de redes (TikTok, Instagram Reels, YouTube Shorts, Facebook y similares) mencionando a SingVoz."},
    {"id": "talento", "claves": ["talent", "artist", "artists", "career", "label", "labels", "discovered", "contest", "star"],
     "q_en": "Can SingVoz help me reach a record label?",
     "a_en": "SingVoz prepares your artist dossier and lets you send your demo to the official sites of the major labels (Universal, Sony and Warner). The decision is always theirs.",
     "q_es": "¿SingVoz me ayuda a llegar a una discográfica?",
     "a_es": "SingVoz prepara tu dossier de artista y te deja enviar tu maqueta a las webs oficiales de las grandes discográficas (Universal, Sony y Warner). La decisión siempre es suya."},
    {"id": "voz", "claves": ["range", "voice", "vocal", "vocals", "test", "type", "notes", "singer"],
     "q_en": "How do I find my voice type?",
     "a_en": "Use the free SingVoz scanner: sing for 15 seconds and it shows your range and voice type.",
     "q_es": "¿Cómo sé mi tipo de voz?",
     "a_es": "Usa el escáner gratis de SingVoz: canta 15 segundos y te muestra tu rango y tu tipo de voz."},
    {"id": "bases", "claves": ["beats", "beat", "music", "produce", "producer", "create", "creator", "maker"],
     "q_en": "Can I make my own beat?",
     "a_en": "Yes. The SingVoz DJ has beats, 8 effect pads and recording of your mix, free.",
     "q_es": "¿Puedo hacer mi propia base?",
     "a_es": "Sí. El DJ de SingVoz tiene ritmos, 8 pads de efectos y grabación de tu mezcla, gratis."},
]

PAGINAS = {"en": os.path.join(RAIZ, "guides", "index.html"), "es": os.path.join(RAIZ, "guias", "index.html")}
INI, FIN = "<!--c16faq-->", "<!--/c16faq-->"


def cargar(p, defecto):
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return defecto


def elegir(temas, hechas):
    temas = [t.lower() for t in temas]
    for t in temas:                       # por orden de importancia en la competencia
        for e in CATALOGO:
            if e["id"] not in hechas and t in e["claves"]:
                return e, t
    return None, None


def bloque(items, lang):
    titulo = "Questions" if lang == "en" else "Preguntas"
    qa = "".join("<details><summary><b>%s</b></summary><p>%s</p></details>" % (escape(i["q_" + lang]), escape(i["a_" + lang])) for i in items)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": i["q_" + lang], "acceptedAnswer": {"@type": "Answer", "text": i["a_" + lang]}} for i in items]}
    return "%s<section class='c16faq'><h2>%s</h2>%s<script type=\"application/ld+json\">%s</script></section>%s" % (
        INI, titulo, qa, json.dumps(ld, ensure_ascii=False), FIN)


class Comprobar(HTMLParser):
    VACIAS = {"br", "img", "meta", "link", "input", "hr", "source", "wbr", "area", "base", "col", "embed", "track", "param"}

    def __init__(self):
        super().__init__()
        self.pila, self.mal, self.ld, self.en_ld, self.hrefs = [], 0, [], False, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and a.get("type") == "application/ld+json":
            self.en_ld = True
            self.ld.append("")
        if a.get("href"):
            self.hrefs.append(a["href"])
        if tag not in self.VACIAS:
            self.pila.append(tag)

    def handle_endtag(self, tag):
        if tag == "script":
            self.en_ld = False
        if tag in self.VACIAS:
            return
        if self.pila and self.pila[-1] == tag:
            self.pila.pop()
        else:
            self.mal += 1

    def handle_data(self, data):
        if self.en_ld:
            self.ld[-1] += data


def pagina_ok(html, ruta):
    c = Comprobar()
    c.feed(html)
    if c.mal or c.pila:
        return False, "etiquetas descuadradas"
    for t in c.ld:
        try:
            json.loads(t)
        except Exception:
            return False, "datos para Google rotos"
    base = os.path.dirname(ruta)
    for h in c.hrefs:
        if h.startswith(("http", "mailto:", "#")):
            continue
        f = h.split("#")[0].split("?")[0]
        if not f:
            continue
        p = os.path.normpath(os.path.join(base, f))
        if f.endswith("/"):
            p = os.path.join(p, "index.html")
        if not os.path.exists(p):
            return False, "enlace roto: " + h
    return True, "ok"


def main():
    hoy = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    comp = cargar(os.path.join(RAIZ, "data", "competencia.json"), {})
    reg_p = os.path.join(RAIZ, "data", "mejoras_competencia.json")
    reg = cargar(reg_p, {"aplicadas": []})
    hechas = {m["id"] for m in reg["aplicadas"]}
    if any(m.get("fecha") == hoy for m in reg["aplicadas"]):
        print("Mejora de hoy ya aplicada.")
        return
    temas = comp.get("temas_que_ellos_destacan_y_nosotros_no", [])
    e, tema = elegir(temas, hechas)
    if not e:
        print("Sin mejora nueva hoy (temas: %s)." % ", ".join(temas[:8]))
        return
    items = [x for x in CATALOGO if x["id"] in hechas] + [e]
    originales, resultado = {}, "aplicada"
    for lang, ruta in PAGINAS.items():
        html = open(ruta, encoding="utf-8").read()
        originales[ruta] = html
        nuevo = bloque(items, lang)
        if INI in html:
            html = re.sub(re.escape(INI) + ".*?" + re.escape(FIN), lambda m: nuevo, html, flags=re.S)
        else:
            html = html.replace("</article></main>", nuevo + "</article></main>", 1)
        ok, motivo = pagina_ok(html, ruta)
        if not ok or nuevo not in html:
            resultado = "descartada (%s: %s)" % (os.path.relpath(ruta, RAIZ), motivo if not ok else "sin sitio donde insertar")
            break
        originales[ruta + "#nuevo"] = html
    print("Tema de la competencia: %s → mejora «%s»: %s" % (tema, e["id"], resultado))
    if SECO or resultado != "aplicada":
        return
    for ruta in PAGINAS.values():
        open(ruta, "w", encoding="utf-8").write(originales[ruta + "#nuevo"])
    reg["aplicadas"].append({"fecha": hoy, "id": e["id"], "tema_competencia": tema, "pregunta_en": e["q_en"], "pregunta_es": e["q_es"]})
    reg["metrica"] = {"aplicadas": len(reg["aplicadas"]), "pendientes_en_catalogo": len(CATALOGO) - len(reg["aplicadas"])}
    json.dump(reg, open(reg_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
