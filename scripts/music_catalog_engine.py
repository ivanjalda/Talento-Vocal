#!/usr/bin/env python3
"""
SingVoz - Motor del catalogo musical y del ranking.

Solo usa la libreria estandar de Python.

Que hace cada dia:
  1. Compone canciones nuevas y originales (acordes, ritmo, melodia y letra)
     y las guarda en data/generated_songs.json.
  2. Si existe el secreto TELEGRAM_BOT_TOKEN, lee las puntuaciones que los
     usuarios han enviado al bot y actualiza data/vocal_ranking.json.
  3. Elige el "Talento del Dia SingVoz" (la mejor puntuacion recibida en las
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
    "es": "Base y letra originales propiedad de Community16 LLC (SingVoz). "
          "Licencia gratuita para usarla en redes sociales (TikTok, Reels, Shorts, etc.) "
          "mencionando a SingVoz. Prohibida su venta o registro por terceros.",
    "en": "Original beat and lyrics owned by Community16 LLC (SingVoz). "
          "Free licence to use it on social media (TikTok, Reels, Shorts, etc.) "
          "crediting SingVoz. Resale or registration by third parties is prohibited.",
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

# Letras completas ORIGINALES por tema (estrofas, estribillos y puentes).
# Cada cancion combina 2 estrofas, 1 estribillo y 1 puente de su tema.
# Orden al cantar: estrofa 1, estribillo, estrofa 2, estribillo, puente, estribillo.
SHEET_ORDER = ["v1", "ch", "v2", "ch", "br", "ch"]
SHEETS = [
    {  # 0 libertad / freedom
        "v": [
            {"es": ["Rompí las cadenas que yo mismo até", "dejé la ventana abierta de par en par", "el viento me llama y no sé por qué", "pero esta noche me toca volar"],
             "en": ["I broke the chains I tied around myself", "I left the window open wide", "the wind keeps calling, I can't tell why", "but tonight it's my turn to fly"]},
            {"es": ["Nadie me dice por dónde pisar", "tengo un mapa dibujado en la piel", "si me equivoco, me vuelvo a levantar", "y lo amargo hoy me sabe a miel"],
             "en": ["No one tells me where to go", "there's a map drawn on my skin", "if I stumble, I rise again", "and the bitter turns to sweet within"]},
            {"es": ["Dejé en la puerta todo lo que pesa", "las dudas viejas, el qué dirán", "mi corazón ya no pide promesas", "solo un camino y ganas de cantar"],
             "en": ["I left the heavy things outside the door", "the old doubts and what people say", "my heart won't beg for promises anymore", "just one road and a song to play"]},
        ],
        "c": [
            {"es": ["Soy libre, libre como el mar", "nadie me puede parar", "grito mi nombre al cielo azul", "soy libre, igual que tú"],
             "en": ["I'm free, free like the sea", "nobody can stop me", "I shout my name into the sky", "I'm free, and so are you tonight"]},
            {"es": ["Abre las alas, no mires atrás", "hoy el miedo se queda sin voz", "abre las alas y vuela un poco más", "que el cielo es nuestro, de los dos"],
             "en": ["Spread your wings, don't look behind", "today the fear has lost its voice", "spread your wings and fly a little higher", "the sky is ours, it's our choice"]},
        ],
        "b": [
            {"es": ["Y si me caigo, que sea volando", "y si me pierdo, que sea cantando", "no hay frontera, no hay final", "solo mi voz y la verdad"],
             "en": ["And if I fall, let it be while flying", "and if I'm lost, let it be while singing", "there's no border, there's no end", "just my voice and what is real"]},
            {"es": ["Cierro los ojos, respiro hondo", "siento la tierra latir conmigo", "ya no hay muros, ya no hay fondo", "solo el horizonte como testigo"],
             "en": ["I close my eyes and breathe in deep", "I feel the earth beat next to me", "no more walls and no more floor", "just the horizon watching me soar"]},
        ],
    },
    {  # 1 verano / summer
        "v": [
            {"es": ["Huele a sal y a crema de sol", "las calles arden al mediodía", "tu risa suena como el mar", "y el reloj se olvida del día"],
             "en": ["It smells like salt and summer sun", "the streets are burning in the noon", "your laugh is like the ocean's song", "and time forgets to end so soon"]},
            {"es": ["Bailamos descalzos sobre la arena", "la luna nos guarda el secreto", "una guitarra, una noche buena", "y el mundo entero en un momento"],
             "en": ["We're dancing barefoot on the sand", "the moon is keeping our secret tight", "a guitar playing in your hand", "the whole world fits in one night"]},
            {"es": ["Helado de fresa en tu boca", "postales que nunca enviamos", "el sol de agosto nos provoca", "y en cada ola nos buscamos"],
             "en": ["Strawberry ice cream on your lips", "the postcards that we never sent", "the August sun, the lazy trips", "in every wave a day well spent"]},
        ],
        "c": [
            {"es": ["Que no se acabe este verano", "que el sol se quede un poco más", "dame la mano, dame la mano", "y vamos juntos hasta el mar"],
             "en": ["Don't let this summer fade away", "let the sun stay a little more", "just take my hand, just take my hand", "and run with me down to the shore"]},
            {"es": ["Verano, verano, quédate aquí", "pinta de oro cada rincón", "verano, verano, contigo y sin fin", "enciende fuerte esta canción"],
             "en": ["Summer, summer, stay right here", "paint every corner gold and bright", "summer, summer, the sky is clear", "turn the music up tonight"]},
        ],
        "b": [
            {"es": ["Y cuando llegue septiembre", "guardaré este sol en mi piel", "para que el frío no me encuentre", "sin un recuerdo de miel"],
             "en": ["And when September comes around", "I'll keep this sunlight on my skin", "so when the cold winds come to town", "I'll have a warm place deep within"]},
            {"es": ["Una hoguera en la orilla", "mil estrellas sobre ti", "la vida es tan sencilla", "cuando estamos aquí"],
             "en": ["A bonfire burning by the shore", "a thousand stars above your head", "life is easy, nothing more", "with every word that we have said"]},
        ],
    },
    {  # 2 segunda oportunidad / second chance
        "v": [
            {"es": ["Me equivoqué, lo sé muy bien", "perdí el norte y el compás", "pero hoy despierto otra vez", "con ganas de empezar de verdad"],
             "en": ["I made mistakes, I know it's true", "I lost my rhythm and my way", "but now I'm waking up brand new", "with the will to start today"]},
            {"es": ["Guardé en un cajón los errores", "y aprendí a mirarlos de frente", "no hay tormenta sin colores", "ni caída que no te haga fuerte"],
             "en": ["I put my failures in a drawer", "and learned to look them in the eye", "no storm without a rainbow's door", "no fall that doesn't teach to fly"]},
            {"es": ["Pedí perdón al espejo", "y el espejo me sonrió", "ya no cargo con lo viejo", "la noche oscura ya pasó"],
             "en": ["I said I'm sorry to the mirror", "and the mirror smiled at me", "the old weight is getting lighter", "the darkest night has set me free"]},
        ],
        "c": [
            {"es": ["Otra vez, otra vez", "me levanto y vuelvo a creer", "cada día es un nuevo amanecer", "otra vez, otra vez"],
             "en": ["Once again, once again", "I get up and I believe again", "every day's a new sunrise", "once again, once again"]},
            {"es": ["Dame una oportunidad", "y verás quién soy en realidad", "no soy lo que perdí", "soy lo que queda en mí"],
             "en": ["Give me one more chance", "and you'll see who I really am", "I'm not what I have lost", "I'm what's left, whatever the cost"]},
        ],
        "b": [
            {"es": ["Las cicatrices cuentan historias", "de las batallas que gané", "no borraré ninguna memoria", "porque de todas me levanté"],
             "en": ["These scars are telling stories", "of every battle that I won", "I won't erase a single memory", "I rose from every single one"]},
            {"es": ["Respira, todo va a estar bien", "el sol no pide perdón al salir", "respira, vuelve a nacer", "tienes la vida para seguir"],
             "en": ["Breathe in, it's gonna be alright", "the sun won't say sorry when it's rising", "breathe in, you're born tonight", "a whole new life is still arriving"]},
        ],
    },
    {  # 3 noche en la ciudad / city night
        "v": [
            {"es": ["Luces de neón en el asfalto", "taxis que cruzan sin mirar", "la ciudad respira en lo alto", "y yo me dejo llevar"],
             "en": ["Neon lights across the pavement", "taxis passing in a blur", "the city's breathing high above me", "and I let it take me far"]},
            {"es": ["Un bar pequeño en la esquina", "una canción que no conocía", "tu mirada me ilumina", "y la noche se vuelve mía"],
             "en": ["A tiny bar around the corner", "a song I'd never heard before", "your eyes light up the darkness", "and the night is mine once more"]},
            {"es": ["Desde la azotea se ve todo", "mil ventanas, mil historias", "la ciudad me abraza a su modo", "y esta noche escribe mi memoria"],
             "en": ["From the rooftop I see it all", "a thousand windows, thousand lives", "the city holds me, big and tall", "and tonight my story comes alive"]},
        ],
        "c": [
            {"es": ["Esta ciudad no duerme", "y yo tampoco quiero dormir", "bajo las luces de la noche", "aprendo por fin a vivir"],
             "en": ["This city never sleeps", "and I don't wanna sleep tonight", "under all the city lights", "I'm finally feeling alive"]},
            {"es": ["Brilla, ciudad, brilla por mí", "que mi voz se pierda en tu ruido", "brilla, ciudad, que estoy aquí", "con el corazón encendido"],
             "en": ["Shine, city, shine for me", "let my voice get lost inside your sound", "shine, city, can't you see", "my heart is burning all around"]},
        ],
        "b": [
            {"es": ["Las tres de la mañana", "y el metro ya cerró", "caminamos sin prisa", "hasta que el cielo aclaró"],
             "en": ["It's three o'clock in the morning", "the subway closed an hour ago", "we walk along without a warning", "until the sky begins to glow"]},
            {"es": ["Sirenas a lo lejos", "un saxo en el portal", "la luna en los reflejos", "de un charco de cristal"],
             "en": ["Sirens somewhere far away", "a saxophone behind a door", "the moon is caught in the display", "of puddles on the city floor"]},
        ],
    },
    {  # 4 amor propio / self-love
        "v": [
            {"es": ["Me miro al espejo sin miedo", "y por fin me sé querer", "ya no busco en otros cielos", "lo que llevo dentro de mi ser"],
             "en": ["I look into the mirror unafraid", "and finally I love what I see", "I'm not searching other skies", "for what was always inside of me"]},
            {"es": ["Dejé de pedir permiso", "para ocupar mi lugar", "mi voz no es un compromiso", "es mi forma de brillar"],
             "en": ["I stopped asking for permission", "to take up space and stand my ground", "my voice is not an imposition", "it's how I shine and make a sound"]},
            {"es": ["Abrazo mis imperfecciones", "como quien abraza el sol", "no necesito explicaciones", "para saber quién soy yo"],
             "en": ["I hold my imperfections close", "the way you hold the morning sun", "I don't need to explain to those", "who never knew who I've become"]},
        ],
        "c": [
            {"es": ["Yo me quiero, yo me cuido", "yo me elijo una y otra vez", "y si el mundo hace ruido", "yo bailo sobre mis pies"],
             "en": ["I love me, I take care of me", "I choose myself again and again", "and if the world gets loud", "I keep on dancing till the end"]},
            {"es": ["Soy suficiente tal como soy", "no me hace falta brillar por ti", "soy suficiente, aquí estoy", "con todo lo que vive en mí"],
             "en": ["I'm enough just as I am", "I don't need to shine for you", "I'm enough, here I stand", "with everything I'm going through"]},
        ],
        "b": [
            {"es": ["A mi yo de ayer le digo", "que lo hicimos bastante bien", "que el miedo ya no va conmigo", "que hoy empieza otra vez"],
             "en": ["To the kid I used to be I say", "we did better than we thought", "the fear is gone, it's out of the way", "and today is all we've got"]},
            {"es": ["Mírate bien, eres luz", "no la apagues por nadie", "mírate bien, eres tú", "la canción que nadie más sabe"],
             "en": ["Take a look, you are the light", "don't you dim it for anyone", "take a look, you're shining bright", "you're the song that no one else has sung"]},
        ],
    },
    {  # 5 volver a casa / coming home
        "v": [
            {"es": ["Huele a pan recién hecho", "la calle donde aprendí a andar", "llevé el mundo sobre el pecho", "pero hoy vuelvo a mi hogar"],
             "en": ["It smells like bread fresh from the oven", "the street where I learned how to walk", "I carried the whole world on my back", "but today I'm finally coming back"]},
            {"es": ["Mi madre en la ventana", "la radio sonando igual", "las sábanas a lavanda", "y risas en el portal"],
             "en": ["My mother waiting by the window", "the radio still plays the same", "the sheets that smell of lavender", "and laughter calling out my name"]},
            {"es": ["Recorrí mil carreteras", "dormí lejos de mi rincón", "pero ninguna frontera", "me robó este corazón"],
             "en": ["I travelled down a thousand highways", "I slept so far from where I'm from", "but not a single border", "could ever steal my heart, my home"]},
        ],
        "c": [
            {"es": ["Vuelvo a casa, vuelvo a ti", "donde todo empezó a latir", "vuelvo a casa, sé que es aquí", "donde quiero vivir"],
             "en": ["I'm coming home, coming back to you", "where my heart began to beat", "I'm coming home, I know it's true", "this is where my life's complete"]},
            {"es": ["Hogar, hogar, mi lugar", "donde siempre hay una luz", "hogar, hogar, para descansar", "y ese abrazo eres tú"],
             "en": ["Home, home, my place to be", "where a light is always on", "home, home, waiting for me", "in your arms is where I belong"]},
        ],
        "b": [
            {"es": ["Las fotos en la nevera", "los nombres en la pared", "el tiempo nunca me espera", "pero aquí lo puedo detener"],
             "en": ["The photos on the fridge door", "the names carved on the wall", "time never waits for me anymore", "but here it doesn't move at all"]},
            {"es": ["No importa cuánto tarde", "ni lo lejos que me vaya", "siempre habrá quien me guarde", "un sitio en esta casa"],
             "en": ["It doesn't matter if I'm late", "or how far away I roam", "there's always someone who will wait", "and save a place for me at home"]},
        ],
    },
]


# Estrofas ORIGINALES nuevas (18/12/2026) en data/letras_extra.json: se suman a cada tema para que
# las 1000 canciones de la biblioteca puedan tener cada una su letra (6 estrofas x 4 estribillos x 4 puentes por tema).
try:
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "letras_extra.json"), encoding="utf-8") as _f:
        for _bank, _extra in zip(SHEETS, json.load(_f)):
            for _k in ("v", "c", "b"):
                _bank[_k] = _bank[_k] + [x for x in _extra.get(_k, []) if x not in _bank[_k]]
except (FileNotFoundError, ValueError):
    pass


def make_sheet(rng, th):
    """Letra completa: [{p:'v1'|'ch'|'v2'|'br', es:[...], en:[...]}]."""
    bank = SHEETS[th % len(SHEETS)]
    v1, v2 = rng.sample(bank["v"], 2)
    ch, br = rng.choice(bank["c"]), rng.choice(bank["b"])
    return [{"p": "v1", **v1}, {"p": "ch", **ch}, {"p": "v2", **v2}, {"p": "br", **br}]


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


# Títulos que casan con la letra: un título no puede contradecir el tema de su letra
# (p. ej. «Estrella de medianoche» con letra de verano, o «Luz de verano» con letra de volver a casa).
def titulo_choca(texto, th):
    t = (texto or "").lower()
    verano = "verano" in t or "summer" in t
    if th == 1:  # verano
        return "invierno" in t or "winter" in t or (not verano and any(w in t for w in ("medianoche", "midnight", "noche", "night")))
    return verano


def make_title(rng):
    noun, gender = rng.choice(LYRICS["es"]["title_a"])
    adj = rng.choice(LYRICS["es"]["title_b"])
    if isinstance(adj, tuple):
        adj = adj[1] if gender == "f" else adj[0]
    return {"es": f"{noun} {adj}", "en": f'{rng.choice(LYRICS["en"]["title_a"])} {rng.choice(LYRICS["en"]["title_b"])}'}


# Vocabulario amplio para cuando los títulos cortos ya están usados (la biblioteca de 1000 canciones gasta casi
# todos los de LYRICS): así una canción diaria nunca repite el título de otra página.
NOMBRES_AMPLIOS_ES = [("Luz", "f"), ("Eco", "m"), ("Latido", "m"), ("Ciudad", "f"), ("Fuego", "m"), ("Marea", "f"), ("Neón", "m"),
                      ("Horizonte", "m"), ("Reflejo", "m"), ("Brillo", "m"), ("Lluvia", "f"), ("Estrella", "f"), ("Noche", "f"),
                      ("Verano", "m"), ("Camino", "m"), ("Sueño", "m"), ("Corazón", "m"), ("Tormenta", "f"), ("Promesa", "f"),
                      ("Viento", "m"), ("Luna", "f"), ("Mar", "m"), ("Ritmo", "m"), ("Calle", "f"), ("Llama", "f"), ("Ola", "f"),
                      ("Cielo", "m"), ("Destino", "m"), ("Aurora", "f"), ("Silencio", "m"), ("Huella", "f"), ("Puerta", "f"),
                      ("Frontera", "f"), ("Abrazo", "m"), ("Secreto", "m"), ("Canción", "f"), ("Mirada", "f"), ("Instante", "m"),
                      ("Pulso", "m"), ("Rumbo", "m"), ("Faro", "m"), ("Brújula", "f"), ("Raíz", "f"), ("Vuelo", "m"), ("Chispa", "f"),
                      ("Orilla", "f"), ("Refugio", "m"), ("Alba", "f"), ("Bruma", "f"), ("Cometa", "m"), ("Jardín", "m"), ("Río", "m"),
                      ("Isla", "f"), ("Espejo", "m"), ("Nube", "f"), ("Sendero", "m"), ("Ventana", "f"), ("Melodía", "f"),
                      ("Eclipse", "m"), ("Latitud", "f")]
MODOS_AMPLIOS_ES = ["de medianoche", "sin miedo", "en mi voz", "de verano", ("infinito", "infinita"), ("dorado", "dorada"), "en calma",
                    "salvaje", "de cristal", ("eterno", "eterna"), "de neón", "en la piel", "al amanecer", ("perdido", "perdida"),
                    "de fuego", ("nuevo", "nueva"), "sin final", "de papel", "bajo la lluvia", ("encendido", "encendida"), "de plata",
                    "en el aire", ("sincero", "sincera"), "del sur", "de invierno", "libre", "a contraluz", "sin frenos",
                    "de terciopelo", "brillante"]
ADJ_AMPLIOS_EN = ["Midnight", "Fearless", "Golden", "Wild", "Endless", "Neon", "Quiet", "Electric", "Burning", "Bright", "Crystal",
                  "Northern", "Silver", "Velvet", "Restless", "Broken", "Sacred", "Electric Blue", "Lost", "Sweet", "Rising", "Faded",
                  "Secret", "Summer", "Winter", "Hidden", "Fearless Little", "Paper", "Wildfire", "Starlit"]
NOMBRES_AMPLIOS_EN = ["Light", "Echo", "Heartbeat", "City", "Fire", "Tide", "Horizon", "Reflection", "Voice", "Glow", "Rain", "Star",
                      "Night", "Road", "Dream", "Storm", "Promise", "Wind", "Moon", "Ocean", "Rhythm", "Street", "Flame", "Wave", "Sky",
                      "Sunrise", "Silence", "Door", "Border", "Secret", "Song", "Pulse", "Heart", "Lights", "Skyline", "Runaway",
                      "Paradise", "Signal", "Mirror", "Satellite", "Lighthouse", "Compass", "Roots", "Flight", "Spark", "Shore",
                      "Harbor", "Dawn", "Mist", "Comet", "Garden", "River", "Island", "Cloud", "Trail", "Window", "Melody", "Eclipse",
                      "Anthem", "Ember"]


def titulo_libre(rng, lang, used_titles, th):
    """Un título que nadie usa todavía y que no choca con el tema de la letra (o None si no queda ninguno)."""
    if lang == "es":
        todos = [f"{n} {a[1] if (isinstance(a, tuple) and g == 'f') else (a[0] if isinstance(a, tuple) else a)}"
                 for n, g in NOMBRES_AMPLIOS_ES for a in MODOS_AMPLIOS_ES]
    else:
        todos = [f"{a} {n}" for a in ADJ_AMPLIOS_EN for n in NOMBRES_AMPLIOS_EN]
    libres = sorted(t for t in set(todos) if t not in used_titles and not titulo_choca(t, th))
    return rng.choice(libres) if libres else None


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
    sheet = make_sheet(random.Random(seed + 3), th)
    title = make_title(rng)
    for _ in range(30):  # sin titulos repetidos en el catalogo
        if (title["es"] not in used_titles and title["en"] not in used_titles
                and not titulo_choca(title["es"], th) and not titulo_choca(title["en"], th)):
            break
        title = make_title(rng)
    for lang in ("es", "en"):  # si los 30 intentos no bastan, se busca en el vocabulario amplio
        if title[lang] in used_titles or titulo_choca(title[lang], th):
            title[lang] = titulo_libre(random.Random(seed + 7 + len(lang)), lang, used_titles, th) or title[lang]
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
        "sheet": sheet,
        "lyrics": {"es": sheet[0]["es"], "en": sheet[0]["en"]},
        "license": LICENSE,
    }


def update_catalog(today):
    data = load_json(SONGS_FILE, {"songs": []})
    songs = [s for s in data.get("songs", []) if s.get("date")]
    for s in songs:  # canciones antiguas: letra completa y licencia al dia
        s["license"] = LICENSE
        if "sheet" not in s:
            th = next((i for i, x in enumerate(LYRICS["es"]["theme"]) if x == s.get("theme", {}).get("es")), 0)
            sheet = make_sheet(random.Random(int(hashlib.sha256(("sheet-" + s["id"]).encode()).hexdigest(), 16)), th)
            s["sheet"] = sheet
            s["lyrics"] = {"es": sheet[0]["es"], "en": sheet[0]["en"]}
    have = {s["id"] for s in songs}
    used = {t for s in songs for t in s["title"].values()}
    # tampoco repetir un título de la biblioteca ni del archivo (Google ve dos páginas con el mismo título)
    for extra in (os.path.join(DATA, "library", "index.json"), os.path.join(DATA, "song_archive.json")):
        used.update(t for s in load_json(extra, {"songs": []}).get("songs", []) for t in (s.get("title") or {}).values())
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
                                           "allowed_updates": '["message", "callback_query"]'})
    except Exception as e:  # noqa: BLE001
        print("Aviso: no se pudo leer Telegram:", e)
        return 0
    # Los botones «No publicar» (callback_query) se guardan en data/vetos.json ANTES de confirmar mensajes.
    try:
        from c16_vetos import guardar_vetos
        guardar_vetos(res.get("result", []))
    except Exception as ex:  # noqa: BLE001
        print("Aviso: no se pudieron guardar los vetos; no se confirman mensajes:", ex)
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
                txt = ("✅ ¡Puntuación recibida! Aparecerás en el ranking de SingVoz en la próxima actualización."
                       if lang == "es" else
                       "✅ Score received! You will appear in the SingVoz ranking in the next update.")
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
