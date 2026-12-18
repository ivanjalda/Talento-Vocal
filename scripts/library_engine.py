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


if __name__ == "__main__":
    main()
