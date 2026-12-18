#!/usr/bin/env python3
"""
Biblioteca de 1000 canciones originales (se crea sola y crece).

Usa el mismo compositor que el motor diario. Guarda:
  data/library/index.json      lista ligera (titulo, genero, tempo...)
  data/library/page-XX.json    canciones completas, 50 por archivo
Si la biblioteca ya existe, no la toca (solo la completa hasta la meta).
Solo libreria estandar.
"""
import datetime as dt
import hashlib
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music_catalog_engine as m  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIB = os.path.join(ROOT, "data", "library")
TARGET = int(os.environ.get("LIBRARY_TARGET", "1000"))
PER_PAGE = 50

NOUNS_ES = [("Luz", "f"), ("Eco", "m"), ("Latido", "m"), ("Ciudad", "f"), ("Fuego", "m"), ("Marea", "f"), ("Neón", "m"), ("Horizonte", "m"),
            ("Reflejo", "m"), ("Brillo", "m"), ("Lluvia", "f"), ("Estrella", "f"), ("Noche", "f"), ("Verano", "m"), ("Camino", "m"), ("Sueño", "m"),
            ("Corazón", "m"), ("Tormenta", "f"), ("Promesa", "f"), ("Viento", "m"), ("Luna", "f"), ("Mar", "m"), ("Ritmo", "m"), ("Calle", "f"),
            ("Llama", "f"), ("Ola", "f"), ("Cielo", "m"), ("Destino", "m"), ("Aurora", "f"), ("Silencio", "m"), ("Huella", "f"), ("Puerta", "f"),
            ("Frontera", "f"), ("Abrazo", "m"), ("Secreto", "m"), ("Canción", "f"), ("Mirada", "f"), ("Instante", "m"), ("Pulso", "m"), ("Rumbo", "m")]
MODS_ES = ["de medianoche", "sin miedo", "en mi voz", "de verano", ("infinito", "infinita"), ("dorado", "dorada"), "en calma", "salvaje",
           "de cristal", ("eterno", "eterna"), "de neón", "en la piel", "al amanecer", ("perdido", "perdida"), "de fuego", ("nuevo", "nueva"),
           "sin final", "de papel", "bajo la lluvia", ("encendido", "encendida"), "de plata", "en el aire", ("sincero", "sincera"), "del sur",
           "de invierno", ("libre", "libre"), "a contraluz", "sin frenos", "de terciopelo", ("brillante", "brillante")]
ADJ_EN = ["Midnight", "Fearless", "Golden", "Wild", "Endless", "Neon", "Quiet", "Electric", "Burning", "Bright", "Crystal", "Northern",
          "Silver", "Velvet", "Restless", "Broken", "Sacred", "Electric Blue", "Lost", "Sweet", "Rising", "Faded", "Secret", "Summer",
          "Winter", "Hidden", "Fearless Little", "Paper", "Wildfire", "Starlit"]
NOUN_EN = ["Light", "Echo", "Heartbeat", "City", "Fire", "Tide", "Horizon", "Reflection", "Voice", "Glow", "Rain", "Star", "Night",
           "Road", "Dream", "Storm", "Promise", "Wind", "Moon", "Ocean", "Rhythm", "Street", "Flame", "Wave", "Sky", "Sunrise", "Silence",
           "Door", "Border", "Secret", "Song", "Pulse", "Heart", "Lights", "Skyline", "Runaway", "Paradise", "Signal", "Mirror", "Satellite"]


def all_titles(seed):
    es = []
    for n, g in NOUNS_ES:
        for mod in MODS_ES:
            es.append(f"{n} {mod[1] if (isinstance(mod, tuple) and g == 'f') else (mod[0] if isinstance(mod, tuple) else mod)}")
    en = [f"{a} {b}" for a in ADJ_EN for b in NOUN_EN]
    r = random.Random(seed)
    r.shuffle(es)
    r.shuffle(en)
    return es, en


def _clave(sheet):
    return json.dumps(sheet, ensure_ascii=False, sort_keys=True)


def letras_unicas():
    """Cada canción de la biblioteca con su propia letra completa (sin repetir dentro de la biblioteca
    ni con el archivo de canciones diarias). Conserva la letra de la primera canción que la usa y solo
    cambia las repetidas, por otra combinación de estrofas de su mismo tema. Seguro repetirlo."""
    pages = sorted(f for f in os.listdir(LIB) if f.startswith("page-") and f.endswith(".json"))
    if not pages:
        return 0
    datos = {}
    for fn in pages:
        with open(os.path.join(LIB, fn), encoding="utf-8") as f:
            datos[fn] = json.load(f)
    usadas = set()
    try:
        with open(os.path.join(ROOT, "data", "song_archive.json"), encoding="utf-8") as f:
            usadas |= {_clave(x["sheet"]) for x in json.load(f).get("songs", []) if x.get("sheet")}
    except Exception:  # noqa: BLE001
        pass
    temas = m.LYRICS["es"]["theme"]
    libres = {}
    for th, bank in enumerate(m.SHEETS):
        combos = [[{"p": "v1", **v1}, {"p": "ch", **ch}, {"p": "v2", **v2}, {"p": "br", **br}]
                  for v1 in bank["v"] for v2 in bank["v"] if v2 is not v1 for ch in bank["c"] for br in bank["b"]]
        random.Random(f"letras-{th}").shuffle(combos)
        libres[th] = combos
    canciones = sorted((s for d in datos.values() for s in d["songs"]), key=lambda s: s["id"])
    vistas, cambiadas = set(), 0
    for s in canciones:  # primero se guardan las letras que ya son únicas
        k = _clave(s.get("sheet", []))
        if s.get("sheet") and k not in vistas and k not in usadas:
            vistas.add(k)
            s["_ok"] = True
    for s in canciones:
        if s.pop("_ok", False):
            continue
        th = temas.index(s["theme"]["es"]) if s.get("theme", {}).get("es") in temas else 0
        nueva = next((c for c in libres[th] if _clave(c) not in vistas and _clave(c) not in usadas), None)
        if nueva is None:
            continue
        s["sheet"] = nueva
        s["lyrics"] = {"es": nueva[0]["es"], "en": nueva[0]["en"]}
        vistas.add(_clave(nueva))
        cambiadas += 1
    if cambiadas:
        for fn, d in datos.items():
            with open(os.path.join(LIB, fn), "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
        ip = os.path.join(LIB, "index.json")
        with open(ip, encoding="utf-8") as f:
            index = json.load(f)
        por_id = {s["id"]: s for s in canciones}
        for x in index.get("songs", []):
            s = por_id.get(x["id"])
            if s:
                x["first"] = {"es": s["sheet"][1]["es"][0], "en": s["sheet"][1]["en"][0]}
        with open(ip, "w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Letras: {cambiadas} canciones con letra nueva propia")
    return cambiadas


# Palabras de título que casan con cada tema (mismo orden que LYRICS["es"]["theme"]).
AFINES = [
    (["libre", "sin frenos", "sin miedo", "salvaje", "Viento", "Rumbo", "Camino", "Frontera", "Cielo", "en el aire"],
     ["Wild", "Fearless", "Restless", "Runaway", "Road", "Wind", "Sky", "Border", "Horizon"]),
    (["de verano", "Mar ", "Ola", "Marea", "al amanecer", "del sur", "dorad", "en la piel", "Fuego", "Brillo"],
     ["Summer", "Golden", "Ocean", "Wave", "Tide", "Sunrise", "Paradise", "Burning", "Bright"]),
    (["nuev", "Promesa", "Destino", "Aurora", "al amanecer", "Puerta", "sin final", "Instante"],
     ["Rising", "Sunrise", "Promise", "Door", "Horizon", "Endless", "Signal"]),
    (["Noche", "Ciudad", "Calle", "Neón", "de neón", "de medianoche", "Luna", "de plata", "Ritmo"],
     ["Midnight", "Neon", "City", "Street", "Night", "Skyline", "Lights", "Electric", "Moon", "Starlit"]),
    (["Corazón", "en mi voz", "sincer", "Reflejo", "Mirada", "Latido", "Pulso", "en calma", "Luz "],
     ["Heart", "Heartbeat", "Voice", "Mirror", "Reflection", "Sacred", "Quiet", "Pulse", "Glow"]),
    (["Camino", "Huella", "Abrazo", "Puerta", "Rumbo", "Horizonte", "de invierno", "Silencio", "Eco "],
     ["Northern", "Road", "Door", "Echo", "Heart", "Winter", "Signal", "Light"]),
]


def titulos_coherentes():
    """Cambia SOLO los títulos que contradicen el tema de su letra (m.titulo_choca), en la biblioteca y en las
    canciones diarias, y los de la biblioteca que repiten el título de una canción diaria, por un título libre
    que casa con el tema. Devuelve [(id, idioma, viejo, nuevo)]. Seguro repetirlo."""
    temas = m.LYRICS["es"]["theme"]
    pages = sorted(f for f in os.listdir(LIB) if f.startswith("page-") and f.endswith(".json")) if os.path.isdir(LIB) else []
    datos = {}
    for fn in pages:
        with open(os.path.join(LIB, fn), encoding="utf-8") as f:
            datos[os.path.join(LIB, fn)] = json.load(f)
    for extra in ("generated_songs.json", "song_archive.json"):
        fp = os.path.join(ROOT, "data", extra)
        if os.path.exists(fp):
            with open(fp, encoding="utf-8") as f:
                datos[fp] = json.load(f)
    todas = [s for d in datos.values() for s in d.get("songs", [])]
    usados = {t for s in todas for t in s.get("title", {}).values()}
    diarias = {}  # título -> ids de canciones diarias que lo usan
    for s in todas:
        if not s.get("lib"):
            for t in s.get("title", {}).values():
                diarias.setdefault(t, set()).add(s["id"])
    es_pool, en_pool = all_titles(20261218)
    es_pool += [f"{n} {a[1] if (isinstance(a, tuple) and g == 'f') else (a[0] if isinstance(a, tuple) else a)}"
                for n, g in m.LYRICS["es"]["title_a"] for a in m.LYRICS["es"]["title_b"]]
    pool = {"es": list(dict.fromkeys(es_pool)), "en": list(dict.fromkeys(en_pool))}
    hecho, cambios = {}, []
    for s in sorted(todas, key=lambda x: x["id"]):
        th = temas.index(s["theme"]["es"]) if s.get("theme", {}).get("es") in temas else None
        if th is None:
            continue
        for lang, k in (("es", 0), ("en", 1)):
            viejo = s["title"].get(lang, "")
            clave = (s["id"], lang)
            if clave in hecho:  # la misma canción en otro archivo (diarias + archivo): mismo título nuevo
                if viejo == hecho[clave][0]:
                    s["title"][lang] = hecho[clave][1]
                continue
            repetido = bool(s.get("lib")) and bool(diarias.get(viejo, set()) - {s["id"]})
            if not m.titulo_choca(viejo, th) and not repetido:
                continue
            afines = AFINES[th][k]
            r = random.Random(f"titulo-{s['id']}-{lang}")
            cand = [t for t in pool[lang] if t not in usados and not m.titulo_choca(t, th)]
            buenos = [t for t in cand if any(w in t + " " for w in afines)]
            elegido = r.choice(buenos or cand) if (buenos or cand) else None
            if not elegido:
                continue
            usados.add(elegido)
            s["title"][lang] = elegido
            hecho[clave] = (viejo, elegido)
            cambios.append((s["id"], lang, viejo, elegido))
    if cambios:
        for fp, d in datos.items():
            with open(fp, "w", encoding="utf-8") as f:
                if fp.endswith("song_archive.json") or fp.endswith("generated_songs.json"):
                    json.dump(d, f, ensure_ascii=False, indent=1)
                else:
                    json.dump(d, f, ensure_ascii=False, separators=(",", ":"))
        ip = os.path.join(LIB, "index.json")
        if os.path.exists(ip):
            with open(ip, encoding="utf-8") as f:
                index = json.load(f)
            nuevos = {(i, l): n for i, l, _, n in cambios}
            for x in index.get("songs", []):
                for lang in ("es", "en"):
                    if (x["id"], lang) in nuevos:
                        x["title"][lang] = nuevos[(x["id"], lang)]
            with open(ip, "w", encoding="utf-8") as f:
                json.dump(index, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Títulos: {len(cambios)} cambiados para que casen con su letra o no repitan uno diario")
    return cambios


def main():
    os.makedirs(LIB, exist_ok=True)
    ip = os.path.join(LIB, "index.json")
    try:
        with open(ip, encoding="utf-8") as f:
            index = json.load(f)
    except Exception:  # noqa: BLE001
        index = {"songs": []}
    have = len(index["songs"])
    if have >= TARGET:
        print(f"Biblioteca completa: {have} canciones")
        letras_unicas()
        titulos_coherentes()
        return
    es, en = all_titles(20261130)
    live = set()
    try:
        with open(os.path.join(ROOT, "data", "generated_songs.json"), encoding="utf-8") as f:
            live = {t for s in json.load(f)["songs"] for t in s["title"].values()}
    except Exception:  # noqa: BLE001
        pass
    es = [t for t in es if t not in live]
    en = [t for t in en if t not in live]
    today = dt.date.today().isoformat()
    pages = {}
    for i in range(have, TARGET):
        s = m.compose_song("biblioteca", i)
        s["id"] = f"lib-{i + 1:04d}"
        s["date"] = today
        s["lib"] = True
        s["title"] = {"es": es[i % len(es)], "en": en[i % len(en)]}
        p = i // PER_PAGE
        pages.setdefault(p, []).append(s)
        index["songs"].append({"id": s["id"], "p": p, "title": s["title"], "genre": s["genre"], "genre_name": s["genre_name"],
                               "bpm": s["bpm"], "key": s["key"], "mode": s["mode"], "tonic": s["tonic"],
                               "theme": s["theme"], "first": {"es": s["sheet"][1]["es"][0], "en": s["sheet"][1]["en"][0]}})
    for p, songs in pages.items():
        fp = os.path.join(LIB, f"page-{p:02d}.json")
        old = []
        if os.path.exists(fp):
            with open(fp, encoding="utf-8") as f:
                old = json.load(f).get("songs", [])
        with open(fp, "w", encoding="utf-8") as f:
            json.dump({"songs": old + songs}, f, ensure_ascii=False, separators=(",", ":"))
    index["total"] = len(index["songs"])
    index["updated"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(ip, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, separators=(",", ":"))
    print(f"Biblioteca: {have} -> {index['total']} canciones")
    letras_unicas()
    titulos_coherentes()


if __name__ == "__main__":
    main()
