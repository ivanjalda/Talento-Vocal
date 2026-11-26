#!/usr/bin/env python3
"""
Talento Vocal - Aviso diario en Telegram (canal en espanol y en ingles).

Secretos de GitHub: TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL_ES, TELEGRAM_CHANNEL_EN.
Variable opcional: SITE_URL. Si falta algo, termina bien sin enviar.
Solo libreria estandar.
"""

import json
import os
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DEFAULT_URL = "https://ivanjalda.github.io/Talento-Vocal/"


def load(name):
    with open(os.path.join(DATA, name), "r", encoding="utf-8") as f:
        return json.load(f)


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build(lang, songs, ranking, site):
    song = songs["songs"][0] if songs.get("songs") else None
    talent = ranking.get("talent_of_day")
    if lang == "es":
        out = ["🎙️ <b>Talento Vocal · Resumen del día</b>"]
        out.append(f"\n🏆 <b>Talento Vocal del Día:</b> {esc(talent['name'])}\nPuntuación: <b>{talent['score']}/100</b> · "
                   f"Voz: {esc(talent['voice_name']['es'])}" if talent else
                   "\n🏆 El Talento Vocal del Día está por descubrir. ¿Serás tú?")
        if song:
            out.append(f"\n🎵 <b>Base del día:</b> «{esc(song['title']['es'])}»\n{esc(song['genre_name']['es'])} · "
                       f"{song['bpm']} BPM · {song['key']} {'menor' if song['mode'] == 'minor' else 'mayor'}\n"
                       "Libre de derechos para tus redes (mencionando a Talento Vocal).")
        out.append(f"\n👉 Escanea tu voz gratis: {site}")
    else:
        out = ["🎙️ <b>Talento Vocal · Daily digest</b>"]
        out.append(f"\n🏆 <b>Vocal Talent of the Day:</b> {esc(talent['name'])}\nScore: <b>{talent['score']}/100</b> · "
                   f"Voice: {esc(talent['voice_name']['en'])}" if talent else
                   "\n🏆 Today's Vocal Talent is waiting to be discovered. Will it be you?")
        if song:
            out.append(f"\n🎵 <b>Beat of the day:</b> “{esc(song['title']['en'])}”\n{esc(song['genre_name']['en'])} · "
                       f"{song['bpm']} BPM · {song['key']} {song['mode']}\nRoyalty-free for your socials (credit Talento Vocal).")
        out.append(f"\n👉 Scan your voice for free: {site}?lang=en")
    return "\n".join(out)


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    site = os.environ.get("SITE_URL", "").strip() or DEFAULT_URL
    channels = {"es": os.environ.get("TELEGRAM_CHANNEL_ES", "").strip(),
                "en": os.environ.get("TELEGRAM_CHANNEL_EN", "").strip()}
    songs, ranking = load("generated_songs.json"), load("vocal_ranking.json")
    for lang in ("es", "en"):
        text = build(lang, songs, ranking, site)
        if not token or not channels[lang]:
            print(f"[{lang}] Telegram se conecta al final. Mensaje preparado:\n{text}\n")
            continue
        body = urllib.parse.urlencode({"chat_id": channels[lang], "text": text, "parse_mode": "HTML"}).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(
                    f"https://api.telegram.org/bot{token}/sendMessage", data=body), timeout=30) as r:
                print(f"[{lang}] enviado:", json.loads(r.read().decode()).get("ok"))
        except Exception as e:  # noqa: BLE001
            print(f"[{lang}] ERROR al enviar:", e)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
