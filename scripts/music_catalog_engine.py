#!/usr/bin/env python3
"""
Talento Vocal - Motor del catalogo musical y del ranking.

Solo usa la libreria estandar de Python.

Que hace cada dia:
  1. Compone canciones nuevas y originales (acordes, ritmo, melodia y letra)
     y las guarda en data/generated_songs.json.
  2. Si existe el secreto TELEGRAM_BOT_TOKEN, lee las puntuaciones que los
     usuarios han enviado al bot y actualiza data/vocal_ranking.json.
  3. Elige el "Talento Vocal del Dia" (la mejor puntuacion recibida en las
     ultimas 24 horas). Si nadie ha participado, no inventa a nadie.
"""

import datetime as dt
import hashlib
import json
import os
import random
import re
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
SONGS_FILE = os.path.join(DATA, "generated_songs.json")
RANKING_FILE = os.path.join(DATA, "vocal_ranking.json")
STATE_FILE = os.path.join(DATA, "telegram_state.json")

SONGS_PER_DAY = 3
KEEP_DAYS = 60
RANKING_SIZE = 100
LICENSE = {
    "owner": "Community16 LLC",
    "es": "Base y letra originales propiedad de Community16 LLC (Talento Vocal). "
          "Licencia gratuita para usarla en redes sociales (TikTok, Reels, Shorts, etc.) "
          "mencionando a Talento Vocal. Prohibida su venta o registro por terceros.",
    "en": "Original beat and lyrics owned by Community16 LLC (Talento Vocal). "
          "Free licence to use it on social media (TikTok, Reels, Shorts, etc.) "
          "crediting Talento Vocal. Resale or registration by third parties is prohibited.",
}

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
SCALES = {
    "major": [0, 2, 4, 5, 7, 9, 11],
    "minor": [0, 2, 3, 5, 7, 8, 10],
}
# Grados de progresiones clasicas de dominio publico
PROGRESSIONS = {
    "major": [[0, 4, 5, 3], [5, 3, 0, 4], [0, 5, 3, 4], [0, 3, 5, 4], [3, 0, 4, 5]],
    "minor": [[0, 5, 2, 6], [0, 3, 5, 4], [0, 6, 5, 6], [5, 6, 0, 0], [0, 3, 6, 2]],
}
ROMAN = {
    "major": ["I", "ii", "iii", "IV", "V", "vi", "vii°"],
    "minor": ["i", "ii°", "III", "iv", "v", "VI", "VII"],
}


def p(s):
    return [1 if c == "x" else 0 for c in s]


GENRES = {
    "pop": {"name": {"es": "Pop", "en": "Pop"}, "bpm": (96, 118), "modes": ["major", "minor"],
            "kick": p("x.......x.x....."), "snare": p("....x.......x..."), "hat": p("x.x.x.x.x.x.x.x."), "sound": "pad"},
    "lofi": {"name": {"es": "Lo-fi", "en": "Lo-fi"}, "bpm": (72, 86), "modes": ["major", "minor"],
             "kick": p("x......x..x....."), "snare": p("....x.......x..."), "hat": p("x.x.x.x.x.x.x.xx"), "sound": "keys"},
    "balada": {"name": {"es": "Balada", "en": "Ballad"}, "bpm": (64, 76), "modes": ["major", "minor"],
               "kick": p("x.......x......."), "snare": p("....x.......x..."), "hat": p("x...x...x...x..."), "sound": "keys"},
    "urbano": {"name": {"es": "Urbano latino", "en": "Latin urban"}, "bpm": (88, 98), "modes": ["minor"],
               "kick": p("x...x...x...x..."), "snare": p("...x..x....x..x."), "hat": p("x.x.x.x.x.x.x.x."), "sound": "pluck"},
    "rnb": {"name": {"es": "R&B", "en": "R&B"}, "bpm": (66, 80), "modes": ["minor", "major"],
            "kick": p("x.....x...x....."), "snare": p("....x.......x..."), "hat": p("x.xxx.x.x.xxx.x."), "sound": "pad"},
    "dance": {"name": {"es": "Dance", "en": "Dance"}, "bpm": (118, 126), "modes": ["minor", "major"],
              "kick": p("x...x...x...x..."), "snare": p("....x.......x..."), "hat": p("..x...x...x...x."), "sound": "pluck"},
}

RHYTHMS = [
    [(0, 2), (2, 2), (4, 4), (10, 2), (12, 4)],
    [(0, 3), (3, 1), (4, 2), (6, 2), (8, 6)],
    [(2, 2), (4, 2), (6, 2), (8, 4), (12, 2)],
    [(0, 4), (4, 2), (6, 2), (8, 2), (10, 6)],
    [(0, 2), (3, 3), (6, 2), (8, 2), (12, 4)],
]

# Frases ORIGINALES escritas para la plataforma
LYRICS = {
    "es": {
        "open": [
            "Enciendo la luz de esta ciudad dormida",
            "Camino descalzo sobre el ruido del día",
            "Guardo tu nombre en el bolsillo del abrigo",
            "Hay un latido que no pide permiso",
            "Abro la ventana y entra todo el verano",
            "Llevo una canción escondida en la garganta",
            "Las calles brillan cuando vuelves a mirarme",
            "Me sobra el miedo y me falta la calma",
        ],
        "middle": [
            "y cada paso suena como un tambor",
            "y el reloj se olvida de contar",
            "aunque el mundo diga que no",
            "con el corazón a todo volumen",
            "como un eco que no quiere parar",
            "mientras la noche se vuelve canción",
            "dejando atrás lo que pesaba",
            "con la voz temblando pero firme",
        ],
        "hook": [
            "Esta es mi voz, nadie la puede callar",
            "Si tú me escuchas, vuelvo a empezar",
            "Brilla, brilla, no te apagues hoy",
            "Canta conmigo hasta que salga el sol",
            "Todo lo que soy cabe en esta canción",
            "Sube el volumen, que llego yo",
        ],
        "theme": ["libertad", "verano", "segunda oportunidad", "noche en la ciudad", "amor propio", "volver a casa"],
        # sustantivo y su genero (m/f) para que el adjetivo concuerde
        "title_a": [("Luz", "f"), ("Eco", "m"), ("Latido", "m"), ("Ciudad", "f"), ("Fuego", "m"), ("Marea", "f"),
                    ("Neón", "m"), ("Horizonte", "m"), ("Reflejo", "m"), ("Brillo", "m"), ("Lluvia", "f"), ("Estrella", "f")],
        "title_b": ["de medianoche", "sin miedo", "en mi voz", "de verano", ("infinito", "infinita"), ("dorado", "dorada"),
                    "en calma", "salvaje", "de cristal", ("eterno", "eterna")],
    },
    "en": {
        "open": [
            "I light up the city while it's sleeping",
            "Walking barefoot through the noise of the day",
            "I keep your name inside my coat pocket",
            "There's a heartbeat that won't ask permission",
            "I open the window and the summer rushes in",
            "I've got a song hiding in my throat",
            "The streets start shining when you look my way",
            "Too much fear and not enough calm",
        ],
        "middle": [
            "and every step is beating like a drum",
            "and the clock forgets to count",
            "even if the world says no",
            "with my heart at full volume",
            "like an echo that won't fade away",
            "while the night turns into a song",
            "leaving behind what weighed me down",
            "with a shaking but steady voice",
        ],
        "hook": [
            "This is my voice, no one can silence it",
            "If you're listening, I'll start again",
            "Shine, shine, don't you fade tonight",
            "Sing with me until the sun comes up",
            "Everything I am fits in this song",
            "Turn it up, here I come",
        ],
        "theme": ["freedom", "summer", "second chance", "city night", "self-love", "coming home"],
        "title_a": ["Midnight", "Fearless", "Golden", "Wild", "Endless", "Neon", "Quiet", "Electric", "Burning", "Bright", "Crystal", "Northern"],
        "title_b": ["Light", "Echo", "Heartbeat", "City", "Fire", "Tide", "Horizon", "Reflection", "Voice", "Glow", "Rain", "Star"],
    },
}

VOICE_TYPES = {"bs": "Bajo", "br": "Barítono", "tn": "Tenor", "ct": "Contralto", "mz": "Mezzosoprano", "sp": "Soprano"}
VOICE_TYPES_EN = {"bs": "Bass", "br": "Baritone", "tn": "Tenor", "ct": "Contralto", "mz": "Mezzo-soprano", "sp": "Soprano"}


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def base36(n):
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    if n == 0:
        return "0"
    out = ""
    while n:
        n, r = divmod(n, 36)
        out = chars[r] + out
    return out


def fnv1a(text):
    """Mismo calculo que la web (JavaScript) para comprobar las puntuaciones."""
    h = 0x811C9DC5
    for b in text.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return base36(h)


def chord_notes(root, mode, degree):
    sc = SCALES[mode]
    notes = []
    for k in (0, 2, 4):
        octave, i = divmod(degree + k, 7)
        notes.append(root + sc[i] + 12 * octave)
    return notes


def scale_pitches(tonic, mode, low, high):
    sc = SCALES[mode]
    return [m for m in range(low, high + 1) if (m - tonic) % 12 in sc]


def make_melody(rng, tonic, mode, chords, bars):
    """Melodia con estructura A A' A B (motivo que se repite y varia)."""
    pitches = scale_pitches(tonic, mode, tonic - 5, tonic + 12)
    base_rhythm, alt_rhythm = rng.choice(RHYTHMS), rng.choice(RHYTHMS)
    melody, prev, motif = [], tonic + SCALES[mode][2], None
    for bar in range(bars):
        chord_pcs = {n % 12 for n in chords[bar % len(chords)]}
        section = bar % 4
        rhythm = alt_rhythm if section == 3 else base_rhythm
        notes_bar = []
        for j, (start, length) in enumerate(rhythm):
            cands = [m for m in pitches if abs(m - prev) <= 5]
            if start in (0, 4, 8, 12):
                ct = [m for m in cands if m % 12 in chord_pcs]
                cands = ct or cands
            cands = cands or pitches
            choice = rng.choices(cands, weights=[1.0 / (1 + abs(m - prev)) for m in cands], k=1)[0]
            if section == 1 and motif and j < len(motif):
                target = prev + motif[j]
                choice = min(pitches, key=lambda m: abs(m - target))
            notes_bar.append((start, length, choice))
            prev = choice
        if bar == 0:
            motif = [0] + [notes_bar[k][2] - notes_bar[k - 1][2] for k in range(1, len(notes_bar))]
        if section == 3:
            s, l, m = notes_bar[-1]
            ct = [x for x in pitches if x % 12 in chord_pcs]
            if ct:
                m = min(ct, key=lambda x: abs(x - m))
            notes_bar[-1] = (s, max(l, 4), m)
        for s, l, m in notes_bar:
            melody.append({"s": bar * 16 + s, "l": l, "n": m})
    return melody


def make_lyrics(rng, lang, bars):
    bank, lines = LYRICS[lang], []
    for i in range(bars // 2):
        key = "hook" if i % 4 == 3 else ("open" if i % 2 == 0 else "middle")
        lines.append(rng.choice(bank[key]))
    return lines


def make_title(rng):
    noun, gender = rng.choice(LYRICS["es"]["title_a"])
    adj = rng.choice(LYRICS["es"]["title_b"])
    if isinstance(adj, tuple):
        adj = adj[1] if gender == "f" else adj[0]
    return {"es": f"{noun} {adj}", "en": f'{rng.choice(LYRICS["en"]["title_a"])} {rng.choice(LYRICS["en"]["title_b"])}'}


def compose_song(day, index, used_titles=()):
    seed = int(hashlib.sha256(f"talento-vocal-{day}-{index}".encode()).hexdigest(), 16)
    rng = random.Random(seed)
    genre_key = rng.choice(list(GENRES))
    g = GENRES[genre_key]
    mode = rng.choice(g["modes"])
    tonic_pc = rng.randrange(12)
    tonic = 57 + ((tonic_pc - 9) % 12)
    if tonic > 64:
        tonic -= 12
    prog = rng.choice(PROGRESSIONS[mode])
    bars = 8
    chords = [chord_notes(tonic - 12, mode, d) for d in prog]
    melody = make_melody(rng, tonic, mode, chords, bars)
    hat = list(g["hat"])
    if rng.random() < 0.5:
        hat = [1 if (i % 2 == 0 or rng.random() < 0.15) else 0 for i in range(16)]
    th = int(rng.random() * 6)
    title = make_title(rng)
    for _ in range(30):  # sin titulos repetidos en el catalogo
        if title["es"] not in used_titles and title["en"] not in used_titles:
            break
        title = make_title(rng)
    return {
        "id": f"{day.replace('-', '')}-{index + 1}",
        "date": day,
        "title": title,
        "genre": genre_key,
        "genre_name": g["name"],
        "sound": g["sound"],
        "bpm": rng.randint(*g["bpm"]),
        "key": NOTE_NAMES[tonic % 12],
        "mode": mode,
        "tonic": tonic,
        "bars": bars,
        "progression": [ROMAN[mode][d] for d in prog],
        "chords": chords,
        "drums": {"kick": g["kick"], "snare": g["snare"], "hat": hat},
        "melody": melody,
        "theme": {"es": LYRICS["es"]["theme"][th], "en": LYRICS["en"]["theme"][th]},
        "lyrics": {"es": make_lyrics(random.Random(seed + 1), "es", bars),
                   "en": make_lyrics(random.Random(seed + 2), "en", bars)},
        "license": LICENSE,
    }


def update_catalog(today):
    data = load_json(SONGS_FILE, {"songs": []})
    songs = [s for s in data.get("songs", []) if s.get("date")]
    have = {s["id"] for s in songs}
    used = {t for s in songs for t in s["title"].values()}
    count = 12 if not songs else SONGS_PER_DAY  # catalogo inicial mas grande
    for i in range(count):
        s = compose_song(today, i, used)
        if s["id"] not in have:
            songs.append(s)
            used.update(s["title"].values())
    limit = (dt.date.fromisoformat(today) - dt.timedelta(days=KEEP_DAYS)).isoformat()
    songs = sorted([s for s in songs if s["date"] >= limit], key=lambda s: s["id"], reverse=True)
    save_json(SONGS_FILE, {"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                           "total": len(songs), "songs": songs})
    print(f"Catalogo: {len(songs)} canciones")


PAYLOAD_RE = re.compile(r"^v1-([A-Za-z0-9]{2,14})-(\d{1,3})-(bs|br|tn|ct|mz|sp)-(\d{8})-([0-9a-z]{1,8})$")


def tg_api(token, method, params):
    req = urllib.request.Request(f"https://api.telegram.org/bot{token}/{method}",
                                 data=urllib.parse.urlencode(params).encode())
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())


def read_submissions(token, ranking):
    state = load_json(STATE_FILE, {"offset": 0})
    try:
        res = tg_api(token, "getUpdates", {"offset": state.get("offset", 0), "timeout": 0,
                                           "allowed_updates": '["message"]'})
    except Exception as e:  # noqa: BLE001
        print("Aviso: no se pudo leer Telegram:", e)
        return 0
    added, today = 0, dt.date.today()
    for upd in res.get("result", []):
        state["offset"] = upd["update_id"] + 1
        msg = upd.get("message") or {}
        text = (msg.get("text") or "").strip()
        if not text.startswith("/start"):
            continue
        m = PAYLOAD_RE.match(text[6:].strip())
        frm = msg.get("from") or {}
        lang = "es" if str(frm.get("language_code", "")).startswith("es") else "en"
        chat_id = (msg.get("chat") or {}).get("id")
        ok = False
        if m:
            name, score, vt, date, chk = m.groups()
            try:
                d = dt.datetime.strptime(date, "%Y%m%d").date()
            except ValueError:
                d = None
            if (d and abs((today - d).days) <= 2 and 0 <= int(score) <= 100
                    and fnv1a(f"{name}|{score}|{vt}|{date}") == chk):
                uid = hashlib.sha256(f"tv-{frm.get('id')}".encode()).hexdigest()[:12]
                prev = next((e for e in ranking["entries"] if e["uid"] == uid), None)
                if prev is None:
                    ranking["entries"].append({"uid": uid, "name": name, "score": int(score),
                                               "voice": vt, "date": d.isoformat()})
                else:
                    prev.update({"name": name, "score": max(int(score), prev["score"]),
                                 "voice": vt, "date": d.isoformat()})
                added += 1
                ok = True
        if chat_id:
            if ok:
                txt = ("✅ ¡Puntuación recibida! Aparecerás en el ranking de Talento Vocal en la próxima actualización."
                       if lang == "es" else
                       "✅ Score received! You will appear in the Talento Vocal ranking in the next update.")
            else:
                txt = ("🎤 Hola. Para entrar en el ranking, haz tu escáner vocal en la web y pulsa «Enviar al ranking»."
                       if lang == "es" else
                       "🎤 Hi! To join the ranking, run your vocal scan on the website and tap “Send to ranking”.")
            try:
                tg_api(token, "sendMessage", {"chat_id": chat_id, "text": txt})
            except Exception as e:  # noqa: BLE001
                print("Aviso: no se pudo responder:", e)
    save_json(STATE_FILE, state)
    return added


def update_ranking():
    ranking = load_json(RANKING_FILE, {"entries": []})
    ranking.setdefault("entries", [])
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if token:
        print(f"Ranking: {read_submissions(token, ranking)} puntuaciones nuevas")
    else:
        print("Ranking: Telegram se conecta al final (falta TELEGRAM_BOT_TOKEN)")
    entries = sorted(ranking["entries"], key=lambda e: (-e["score"], e["date"]))[:RANKING_SIZE]
    since = (dt.date.today() - dt.timedelta(days=1)).isoformat()
    recent = [e for e in entries if e["date"] >= since]
    talent = None
    if recent:
        best = max(recent, key=lambda e: e["score"])
        talent = {"name": best["name"], "score": best["score"], "voice": best["voice"],
                  "voice_name": {"es": VOICE_TYPES[best["voice"]], "en": VOICE_TYPES_EN[best["voice"]]},
                  "date": dt.date.today().isoformat()}
    save_json(RANKING_FILE, {"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "participants": len(entries), "talent_of_day": talent, "entries": entries})


def main():
    os.makedirs(DATA, exist_ok=True)
    update_catalog(dt.date.today().isoformat())
    update_ranking()
    return 0


if __name__ == "__main__":
    sys.exit(main())
