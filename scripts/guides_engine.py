#!/usr/bin/env python3
"""
SingVoz - Paginas de busqueda (guias) en ingles y espanol.

Crea guias utiles para lo que la gente busca en EE. UU. y Espana
(rango vocal, tipo de voz, karaoke gratis, canciones sin copyright,
autoafinado, como cantar mejor, enviar maqueta). Cada guia:
- responde de verdad a la pregunta (sin cifras ni opiniones inventadas),
- lleva a la herramienta gratis de la web y a PRO,
- tiene su pareja en el otro idioma (hreflang) y preguntas frecuentes
  con datos para Google (FAQPage).
Salida: guides/<slug>.html (ingles), guias/<slug>.html (espanol) e indices.
Solo libreria estandar.
"""
import html
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = (os.environ.get("SITE_URL") or "https://singvoz.com/").rstrip("/") + "/"
E = html.escape

LOGO = ('<svg viewBox="0 0 64 64" width="34" height="34" aria-hidden="true"><defs><linearGradient id="sg" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#ff2e7e"/><stop offset=".5" stop-color="#a855f7"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs>'
        '<rect width="64" height="64" rx="15" fill="#0b0e14"/><rect x="24" y="11" width="16" height="26" rx="8" fill="url(#sg)"/>'
        '<path d="M17 29c0 9 6.7 15 15 15s15-6 15-15" fill="none" stroke="#e8edf5" stroke-width="3.2" stroke-linecap="round"/>'
        '<path d="M32 44v8M25 53h14" stroke="#e8edf5" stroke-width="3.2" stroke-linecap="round"/>'
        '<path d="M10 24c-2 4-2 8 0 12M54 24c2 4 2 8 0 12" fill="none" stroke="url(#sg)" stroke-width="3" stroke-linecap="round"/></svg>')

CSS = """*{box-sizing:border-box;margin:0;padding:0}body{background:#07080b;color:#e8edf5;font:17px/1.7 ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
a{color:#22d3ee;text-decoration:none}header{position:sticky;top:0;z-index:5;background:rgba(7,8,11,.92);backdrop-filter:blur(10px);border-bottom:1px solid #222a36}
.bar{padding:0 4vw;height:64px;display:flex;align-items:center;gap:12px}.brand{display:flex;align-items:center;gap:10px;font-weight:800;color:#fff;font-size:19px}.sp{flex:1}
.btn{display:inline-flex;align-items:center;gap:8px;padding:12px 20px;border-radius:999px;font-weight:700;border:1px solid #2d3746;color:#fff}.btn.p{background:linear-gradient(135deg,#ff2e7e,#a855f7 50%,#22d3ee);border:0}
main{padding:48px 4vw 80px;display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:36px}@media(max-width:960px){main{grid-template-columns:1fr}}
h1{font-size:clamp(32px,4.6vw,56px);line-height:1.08;margin:8px 0 16px;letter-spacing:-.02em}h2{font-size:26px;margin:34px 0 10px}h3{font-size:19px;margin:18px 0 6px}
.grad{background:linear-gradient(135deg,#ff2e7e,#a855f7 50%,#22d3ee);-webkit-background-clip:text;background-clip:text;color:transparent}
.tag{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#ff2e7e}.lead{font-size:20px;color:#c9d1dc}p{margin:10px 0}ul,ol{margin:10px 0 10px 22px}li{margin:4px 0}
table{width:100%;border-collapse:collapse;margin:14px 0;font-size:16px}th,td{text-align:left;padding:10px 12px;border-bottom:1px solid #222a36}th{color:#9aa4b2;font-weight:700}
aside .box{position:sticky;top:88px;background:#0e1117;border:1px solid #2d3746;border-radius:20px;padding:24px}aside .price{font-size:34px;font-weight:800;margin:6px 0}
aside ul{margin-left:18px;color:#c9d1dc;font-size:15px}.cta{display:flex;flex-wrap:wrap;gap:12px;margin:22px 0}
details{background:#0e1117;border:1px solid #222a36;border-radius:14px;padding:14px 18px;margin:10px 0}summary{cursor:pointer;font-weight:700}
.muted{color:#9aa4b2;font-size:14px}footer{border-top:1px solid #222a36;padding:28px 4vw;color:#9aa4b2;font-size:14px;display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between}
.more{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px;margin-top:14px}@media(max-width:560px){.bar{gap:8px}.bar .btn{padding:8px 12px;font-size:14px}.bar .sp+.btn{display:none}.brand span{font-size:17px}}
.more a{display:block;background:#0e1117;border:1px solid #222a36;border-radius:14px;padding:14px;color:#e8edf5}"""

T = {
    "en": {"home": "Home", "guides": "Guides", "free": "Start free", "pro": "Go PRO", "box": "SingVoz in your browser",
           "boxl": ["Free voice scanner and vocal range test", "Free karaoke with full lyrics", "Auto-tune and mix, audio or vertical video",
                    "PRO: 1000+ original songs, full-length songs, clean downloads"],
           "price": "PRO €2.99/month", "billing": "Billed in euros through Stripe (card, Apple Pay or Google Pay); your bank converts it. Cancel any time.",
           "faq": "Frequently asked questions", "moreG": "More guides", "foot": "Community16 LLC · Albuquerque, New Mexico, USA",
           "legal": "Legal & privacy", "dir": "guides", "other": "guias", "lang": "en", "idx": "Singing guides: vocal range, voice type, karaoke and more",
           "idxd": "Free singing guides from SingVoz: test your vocal range, find your voice type, sing karaoke with lyrics, tune your voice and send your demo."},
    "es": {"home": "Inicio", "guides": "Guías", "free": "Empezar gratis", "pro": "Hazte PRO", "box": "SingVoz en tu navegador",
           "boxl": ["Escáner de voz y prueba de rango vocal gratis", "Karaoke gratis con letra completa", "Autoafinado y mezcla, en audio o vídeo vertical",
                    "PRO: 1000+ canciones originales, canción entera y descargas sin marca"],
           "price": "PRO 2,99 €/mes", "billing": "Pago seguro con Stripe (tarjeta, Apple Pay o Google Pay). Cancela cuando quieras.",
           "faq": "Preguntas frecuentes", "moreG": "Más guías", "foot": "Community16 LLC · Albuquerque, Nuevo México, EE. UU.",
           "legal": "Aviso legal y privacidad", "dir": "guias", "other": "guides", "lang": "es", "idx": "Guías de canto: rango vocal, tipo de voz, karaoke y más",
           "idxd": "Guías gratis de SingVoz: mide tu rango vocal, descubre tu tipo de voz, canta karaoke con letra, afina tu voz y envía tu maqueta."},
}

RANGES = {
    "en": [("Bass", "E2 – E4"), ("Baritone", "A2 – A4"), ("Tenor", "C3 – C5"), ("Contralto", "F3 – F5"), ("Mezzo-soprano", "A3 – A5"), ("Soprano", "C4 – C6")],
    "es": [("Bajo", "Mi2 – Mi4"), ("Barítono", "La2 – La4"), ("Tenor", "Do3 – Do5"), ("Contralto", "Fa3 – Fa5"), ("Mezzosoprano", "La3 – La5"), ("Soprano", "Do4 – Do6")],
}


def range_table(lang):
    h = ("Voice type", "Typical range") if lang == "en" else ("Tipo de voz", "Rango habitual")
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in RANGES[lang])
    note = ("Approximate ranges used in classical voice classification; every voice is different and trained singers often go beyond them."
            if lang == "en" else "Rangos aproximados de la clasificación vocal clásica; cada voz es distinta y con entrenamiento se suelen superar.")
    return f"<table><tr><th>{h[0]}</th><th>{h[1]}</th></tr>{rows}</table><p class='muted'>{note}</p>"


# Cada guia: slug en, slug es, y contenido por idioma.
# body: lista de (tipo, contenido) con tipo en p | h2 | ul | ol | table_ranges ; cta: ancla de la herramienta
GUIDES = [
    {"en": "vocal-range-test", "es": "prueba-rango-vocal", "cta": "#scanner",
     "c": {
        "en": {"t": "Vocal Range Test Online (Free): Find Your Lowest and Highest Note",
               "d": "Test your vocal range free in your browser in 15 seconds. See your lowest and highest note, your voice type and a 0–100 vocal score.",
               "h": "Free <span class='grad'>vocal range test</span> in 15 seconds",
               "lead": "Sing into your phone or computer microphone and SingVoz measures your lowest and highest comfortable note, your voice type and how steady your pitch is.",
               "b": [("h2", "How to test your vocal range"),
                     ("ol", ["Open the voice scanner and allow the microphone.", "Warm up gently for a minute (humming is enough).",
                             "Sing from your lowest comfortable note up to your highest, then hold a note for a few seconds.",
                             "Read your range, voice type and score. Repeat it every week to track progress."]),
                     ("h2", "Typical vocal ranges"), ("table_ranges", ""),
                     ("h2", "Tips for an accurate result"),
                     ("ul", ["Use headphones or a quiet room so the microphone hears only your voice.", "Don't force the highest notes: comfortable notes are what count.",
                             "If the scanner doesn't hear you, press “Microphone” and choose the right input."])],
               "faq": [("Is the vocal range test free?", "Yes. The scanner, your range and your voice type are free forever."),
                       ("Does my voice get uploaded?", "No. The analysis runs in your browser; your recording stays on your device."),
                       ("Can my vocal range grow?", "Yes, with regular warm-ups and gentle practice most singers extend their comfortable range little by little.")]},
        "es": {"t": "Prueba de rango vocal online gratis: tu nota más grave y más aguda",
               "d": "Mide tu rango vocal gratis en el navegador en 15 segundos. Descubre tu nota más grave y más aguda, tu tipo de voz y tu puntuación vocal.",
               "h": "<span class='grad'>Prueba de rango vocal</span> gratis en 15 segundos",
               "lead": "Canta al micrófono de tu móvil u ordenador y SingVoz mide tu nota más grave y más aguda cómoda, tu tipo de voz y lo estable que es tu afinación.",
               "b": [("h2", "Cómo medir tu rango vocal"),
                     ("ol", ["Abre el escáner de voz y permite el micrófono.", "Calienta un minuto con suavidad (basta con tararear).",
                             "Canta desde tu nota más grave cómoda hasta la más aguda y mantén una nota unos segundos.",
                             "Mira tu rango, tu tipo de voz y tu puntuación. Repítelo cada semana para ver tu progreso."]),
                     ("h2", "Rangos vocales habituales"), ("table_ranges", ""),
                     ("h2", "Consejos para un resultado fiable"),
                     ("ul", ["Usa auriculares o una habitación tranquila para que el micrófono oiga solo tu voz.", "No fuerces los agudos: cuentan las notas cómodas.",
                             "Si el escáner no te oye, pulsa «Micrófono» y elige la entrada correcta."])],
               "faq": [("¿La prueba de rango vocal es gratis?", "Sí. El escáner, tu rango y tu tipo de voz son gratis para siempre."),
                       ("¿Se sube mi voz a internet?", "No. El análisis se hace en tu navegador; tu grabación se queda en tu dispositivo."),
                       ("¿Puedo ampliar mi rango?", "Sí: con calentamientos y práctica suave, la mayoría de cantantes amplía poco a poco su rango cómodo.")]}}},
    {"en": "voice-type-test", "es": "que-tipo-de-voz-tengo", "cta": "#scanner",
     "c": {
        "en": {"t": "What Is My Voice Type? Free Test: Soprano, Alto, Tenor, Baritone or Bass",
               "d": "Find your voice type free: soprano, mezzo, alto, tenor, baritone or bass. Sing for 15 seconds and SingVoz classifies your voice.",
               "h": "What is my <span class='grad'>voice type</span>?",
               "lead": "Your voice type depends mostly on where your voice feels comfortable (your tessitura), not only on the highest note you can reach.",
               "b": [("h2", "The six main voice types"), ("table_ranges", ""),
                     ("h2", "How SingVoz finds your voice type"),
                     ("p", "The scanner listens to the notes you sing, finds your comfortable low and high notes and the center of your voice, and compares them with these ranges. You also get scores for pitch, stability, range and tone purity."),
                     ("h2", "Why it matters"),
                     ("ul", ["You pick songs in a key that suits you.", "You avoid straining your voice on notes outside your range.",
                             "Your vocal coach plan adapts to your weak point."])],
               "faq": [("Can my voice type change?", "It can shift slightly with training and age, so retake the test from time to time."),
                       ("Is it accurate on a phone?", "Yes for most singers, as long as the room is quiet and the right microphone is selected.")]},
        "es": {"t": "¿Qué tipo de voz tengo? Test gratis: soprano, contralto, tenor, barítono o bajo",
               "d": "Descubre gratis tu tipo de voz: soprano, mezzosoprano, contralto, tenor, barítono o bajo. Canta 15 segundos y SingVoz clasifica tu voz.",
               "h": "¿Qué <span class='grad'>tipo de voz</span> tengo?",
               "lead": "Tu tipo de voz depende sobre todo de dónde se siente cómoda tu voz (tu tesitura), no solo de la nota más aguda que alcanzas.",
               "b": [("h2", "Los seis tipos de voz principales"), ("table_ranges", ""),
                     ("h2", "Cómo lo calcula SingVoz"),
                     ("p", "El escáner escucha las notas que cantas, encuentra tus notas cómodas más grave y más aguda y el centro de tu voz, y las compara con estos rangos. Además te da puntuaciones de afinación, estabilidad, rango y pureza."),
                     ("h2", "Para qué sirve saberlo"),
                     ("ul", ["Eliges canciones en un tono que te favorece.", "Evitas forzar la voz fuera de tu rango.",
                             "Tu plan del coach vocal se adapta a tu punto débil."])],
               "faq": [("¿Puede cambiar mi tipo de voz?", "Puede variar un poco con el entrenamiento y la edad: repite el test de vez en cuando."),
                       ("¿Funciona bien en el móvil?", "Sí para la mayoría de cantantes, en un sitio tranquilo y con el micrófono correcto elegido.")]}}},
    {"en": "royalty-free-songs-for-tiktok", "es": "canciones-sin-copyright-para-tiktok", "cta": "#songs",
     "c": {
        "en": {"t": "Royalty-Free Songs to Sing on TikTok, Reels and Shorts",
               "d": "Original royalty-free songs with full lyrics to sing and post on TikTok, Instagram Reels and YouTube Shorts. New songs every day, free license.",
               "h": "<span class='grad'>Royalty-free songs</span> to sing on TikTok",
               "lead": "Covering famous songs can get your video muted or blocked. SingVoz gives you original songs, with beat and full lyrics, that you can sing and post.",
               "b": [("h2", "What you get"),
                     ("ul", ["New original songs every day in pop, ballad, R&B, Latin urban, lo-fi and dance.", "Full lyrics in English and Spanish: verse, chorus and bridge.",
                             "A free license to post your version on social media crediting SingVoz.", "A vertical video with lyrics ready for TikTok, Reels and Shorts."]),
                     ("h2", "How to post your first song"),
                     ("ol", ["Pick a song and press “Sing this”.", "Record your voice over the beat; it's tuned and mixed automatically.",
                             "Download the vertical video and post it with #SingVoz."]),
                     ("p", "The songs belong to Community16 LLC: you can't sell them or register them as your own, but you can sing and share them.")],
               "faq": [("Will TikTok mute my video?", "These songs are original works of SingVoz, not copies of commercial songs, and your license lets you post them crediting SingVoz."),
                       ("What does PRO add?", "The full library of 1000+ songs, full-length songs and downloads without the SingVoz sound tag.")]},
        "es": {"t": "Canciones sin copyright para cantar en TikTok, Reels y Shorts",
               "d": "Canciones originales libres de derechos con letra completa para cantar y subir a TikTok, Reels y Shorts. Nuevas cada día, licencia gratis.",
               "h": "<span class='grad'>Canciones sin copyright</span> para cantar en TikTok",
               "lead": "Versionar canciones famosas puede hacer que silencien o bloqueen tu vídeo. SingVoz te da canciones originales, con base y letra completa, para cantarlas y publicarlas.",
               "b": [("h2", "Qué tienes"),
                     ("ul", ["Canciones originales nuevas cada día: pop, balada, R&B, urbano latino, lo-fi y dance.", "Letra completa en español e inglés: estrofas, estribillo y puente.",
                             "Licencia gratis para publicar tu versión en redes mencionando a SingVoz.", "Vídeo vertical con la letra listo para TikTok, Reels y Shorts."]),
                     ("h2", "Cómo publicar tu primera canción"),
                     ("ol", ["Elige una canción y pulsa «Cantar esta».", "Graba tu voz sobre la base: se afina y se mezcla sola.",
                             "Descarga el vídeo vertical y súbelo con #SingVoz."]),
                     ("p", "Las canciones son de Community16 LLC: no puedes venderlas ni registrarlas como tuyas, pero sí cantarlas y compartirlas.")],
               "faq": [("¿TikTok silenciará mi vídeo?", "Son obras originales de SingVoz, no copias de canciones comerciales, y tu licencia te permite publicarlas mencionando a SingVoz."),
                       ("¿Qué añade PRO?", "La biblioteca completa de más de 1000 canciones, la canción entera y descargas sin la firma sonora de SingVoz.")]}}},
    {"en": "free-online-karaoke", "es": "karaoke-gratis-online", "cta": "#letras",
     "c": {
        "en": {"t": "Free Online Karaoke with Lyrics — No App, No Download",
               "d": "Sing karaoke free in your browser with scrolling lyrics, original songs and auto-tune. Record yourself and download audio or video.",
               "h": "Free <span class='grad'>online karaoke</span> with lyrics",
               "lead": "No app to install: open SingVoz, choose a song and the lyrics light up line by line while the beat plays.",
               "b": [("h2", "How it works"),
                     ("ol", ["Choose a song in “Lyrics” and press “Sing with these lyrics”.", "Pick the language of the lyrics: English or Spanish.",
                             "Press record: the lyrics scroll like karaoke while you sing.", "Listen back, tune it and download it."]),
                     ("h2", "Extras you won't find in a basic karaoke"),
                     ("ul", ["Automatic tuning to the song's key.", "Guided warm-up in your own range.", "DJ mode to change the beat and add effects."])],
               "faq": [("Do I need headphones?", "They help: the beat won't leak into your recording."),
                       ("Are the songs covers?", "No, they are original songs written for SingVoz, so you can post your version.")]},
        "es": {"t": "Karaoke gratis online con letra: sin app y sin descargar nada",
               "d": "Canta karaoke gratis en el navegador con la letra en pantalla, canciones originales y autoafinado. Grábate y descarga audio o vídeo.",
               "h": "<span class='grad'>Karaoke gratis</span> online con letra",
               "lead": "Sin instalar nada: abre SingVoz, elige una canción y la letra se ilumina línea a línea mientras suena la base.",
               "b": [("h2", "Cómo funciona"),
                     ("ol", ["Elige una canción en «Letras» y pulsa «Cantar con esta letra».", "Elige el idioma de la letra: español o inglés.",
                             "Pulsa grabar: la letra avanza como en un karaoke mientras cantas.", "Escúchate, afina y descárgalo."]),
                     ("h2", "Lo que no tiene un karaoke normal"),
                     ("ul", ["Afinación automática al tono de la canción.", "Calentamiento guiado en tu propio rango.", "Modo DJ para cambiar el ritmo y añadir efectos."])],
               "faq": [("¿Necesito auriculares?", "Ayudan: así la base no se cuela en tu grabación."),
                       ("¿Son versiones de canciones famosas?", "No, son canciones originales escritas para SingVoz, por eso puedes publicar tu versión.")]}}},
    {"en": "free-online-autotune", "es": "autotune-gratis-online", "cta": "#studio",
     "c": {
        "en": {"t": "Free Online Auto-Tune for Your Voice (Browser, No Install)",
               "d": "Tune your singing voice free in the browser. SingVoz corrects pitch to the song's key, mixes it with the beat and exports audio or vertical video.",
               "h": "Free <span class='grad'>online auto-tune</span> for your voice",
               "lead": "Record over a beat and SingVoz corrects your pitch to the song's scale, adds EQ and reverb and syncs it with the music.",
               "b": [("h2", "Natural or strong effect"),
                     ("p", "Gentle tuning keeps your voice natural; a stronger setting gives the classic auto-tune sound used in urban and pop music."),
                     ("h2", "Steps"),
                     ("ol", ["Open the Studio and choose a song.", "Record your voice.", "Choose how strong the tuning is and listen.", "Download WAV audio or a vertical video."])],
               "faq": [("Is my voice uploaded to a server?", "No. All the processing happens in your browser."),
                       ("Is there a watermark?", "Free downloads carry a short SingVoz sound tag; PRO downloads are clean.")]},
        "es": {"t": "Autotune gratis online para tu voz (en el navegador, sin instalar)",
               "d": "Afina tu voz gratis en el navegador. SingVoz corrige la afinación al tono de la canción, la mezcla con la base y exporta audio o vídeo vertical.",
               "h": "<span class='grad'>Autotune gratis</span> online para tu voz",
               "lead": "Graba sobre una base y SingVoz corrige tu afinación a la escala de la canción, ecualiza, añade reverberación y lo sincroniza con la música.",
               "b": [("h2", "Efecto natural o marcado"),
                     ("p", "El afinado suave mantiene tu voz natural; el ajuste fuerte da el sonido clásico de autotune del urbano y el pop."),
                     ("h2", "Pasos"),
                     ("ol", ["Abre el Estudio y elige una canción.", "Graba tu voz.", "Elige la fuerza del afinado y escúchate.", "Descarga el audio WAV o el vídeo vertical."])],
               "faq": [("¿Se sube mi voz a un servidor?", "No. Todo el proceso se hace en tu navegador."),
                       ("¿Lleva marca de agua?", "Las descargas gratis llevan una breve firma sonora de SingVoz; las de PRO salen limpias.")]}}},
    {"en": "how-to-sing-better", "es": "como-cantar-mejor", "cta": "#coach",
     "c": {
        "en": {"t": "How to Sing Better: A 12-Minute Daily Vocal Routine",
               "d": "A simple 12-minute daily routine to sing better: warm-up, breathing, long notes and pitch practice, adapted to your voice by SingVoz's vocal coach.",
               "h": "How to <span class='grad'>sing better</span>: 12 minutes a day",
               "lead": "Short, regular practice beats long, occasional sessions. This routine is the base of SingVoz's free vocal coach.",
               "b": [("h2", "The routine"),
                     ("ol", ["Warm-up (3 min): gentle scales in your range.", "Breathing (2 min): breathe in 4 s, hold 4 s, release on “sss” for 8 s.",
                             "Long notes (2 min): hold a note 8 seconds without shaking.", "Pitch (3 min): sing a verse following the guide melody.",
                             "Song (2 min): sing the chorus of today's song."]),
                     ("h2", "Look after your voice"),
                     ("ul", ["Drink water through the day.", "Don't shout or clear your throat constantly.", "Rest your voice one day a week.",
                             "If you're hoarse for more than two weeks, see an ENT doctor or a speech therapist."])],
               "faq": [("How long until I notice progress?", "It varies by person; practising a little every day and re-taking the scanner weekly lets you see your own progress."),
                       ("Is the vocal coach free?", "Yes, the daily plan, exercises and voice-care tips are free.")]},
        "es": {"t": "Cómo cantar mejor: rutina vocal diaria de 12 minutos",
               "d": "Una rutina sencilla de 12 minutos al día para cantar mejor: calentamiento, respiración, notas largas y afinación, adaptada a tu voz por el coach de SingVoz.",
               "h": "Cómo <span class='grad'>cantar mejor</span>: 12 minutos al día",
               "lead": "Practicar poco pero cada día funciona mejor que sesiones largas de vez en cuando. Esta rutina es la base del coach vocal gratuito de SingVoz.",
               "b": [("h2", "La rutina"),
                     ("ol", ["Calentamiento (3 min): escalas suaves en tu rango.", "Respiración (2 min): inspira 4 s, aguanta 4 s y suelta con «sss» en 8 s.",
                             "Notas largas (2 min): mantén una nota 8 segundos sin que tiemble.", "Afinación (3 min): canta una estrofa siguiendo la melodía guía.",
                             "Canción (2 min): canta el estribillo de la canción del día."]),
                     ("h2", "Cuida tu voz"),
                     ("ul", ["Bebe agua durante el día.", "No grites ni carraspees continuamente.", "Descansa la voz un día a la semana.",
                             "Si notas ronquera más de dos semanas, consulta con un otorrino o un logopeda."])],
               "faq": [("¿Cuándo notaré la mejora?", "Depende de cada persona; practicar un poco cada día y repetir el escáner cada semana te deja ver tu propio progreso."),
                       ("¿El coach vocal es gratis?", "Sí: el plan diario, los ejercicios y los consejos de cuidado de la voz son gratis.")]}}},
    {"en": "how-to-send-a-demo-to-a-record-label", "es": "como-enviar-maqueta-discografica", "cta": "#sellos",
     "c": {
        "en": {"t": "How to Send a Demo to a Record Label (and Get Noticed)",
               "d": "How to prepare and send a singing demo to record labels: what to record, how to write the email, the artist dossier and how to stand out on social media.",
               "h": "How to send a <span class='grad'>demo to a record label</span>",
               "lead": "Major labels discover talent mostly through referrals and artists who already stand out online. A clean demo and a short, professional email give you the best chance.",
               "b": [("h2", "What to send"),
                     ("ul", ["One short recording of the song that suits your voice best.", "A one-page artist dossier: name, city, voice type, range and contact.",
                             "Links to your best social media videos."]),
                     ("h2", "The email"),
                     ("ul", ["Clear subject: “Demo – Name – Genre – City”.", "Two or three sentences about you.", "Only send through the label's official channels.",
                             "One polite follow-up after 3–4 weeks."]),
                     ("p", "SingVoz prepares the demo, the dossier and the email for you, and you send it from your own email.")],
               "faq": [("Do major labels accept unsolicited demos?", "Many prefer referrals; check each label's official website to see whether and how they accept demos."),
                       ("Is the dossier free?", "Yes, you can create and download it free in the Record labels section.")]},
        "es": {"t": "Cómo enviar una maqueta a una discográfica (y que te escuchen)",
               "d": "Cómo preparar y enviar una maqueta de canto a discográficas: qué grabar, cómo escribir el correo, el dossier de artista y cómo destacar en redes.",
               "h": "Cómo enviar una <span class='grad'>maqueta a una discográfica</span>",
               "lead": "Las grandes discográficas descubren talento sobre todo por recomendación y por artistas que ya destacan en redes. Una maqueta limpia y un correo breve y profesional te dan la mejor oportunidad.",
               "b": [("h2", "Qué enviar"),
                     ("ul", ["Una grabación corta de la canción que mejor va con tu voz.", "Un dossier de artista de una página: nombre, ciudad, tipo de voz, rango y contacto.",
                             "Enlaces a tus mejores vídeos en redes."]),
                     ("h2", "El correo"),
                     ("ul", ["Asunto claro: «Maqueta – Nombre – Género – Ciudad».", "Dos o tres frases sobre ti.", "Envíala solo por los canales oficiales del sello.",
                             "Un único recordatorio amable a las 3 o 4 semanas."]),
                     ("p", "SingVoz te prepara la maqueta, el dossier y el correo, y tú lo envías desde tu propio correo.")],
               "faq": [("¿Aceptan maquetas las grandes discográficas?", "Muchas prefieren recomendaciones; mira en la web oficial de cada sello si aceptan maquetas y cómo."),
                       ("¿El dossier es gratis?", "Sí, lo creas y lo descargas gratis en la sección Discográficas.")]}}},
]


def block(kind, content, lang):
    if kind == "p":
        return f"<p>{E(content)}</p>"
    if kind == "h2":
        return f"<h2>{E(content)}</h2>"
    if kind in ("ul", "ol"):
        return f"<{kind}>" + "".join(f"<li>{E(x)}</li>" for x in content) + f"</{kind}>"
    if kind == "table_ranges":
        return range_table(lang)
    return ""


def shell(lang, title, desc, path, alt_path, body, ld):
    L = T[lang]
    canon = SITE + path
    alt = SITE + alt_path if alt_path else None
    hre = (f'<link rel="alternate" hreflang="{lang}" href="{canon}"><link rel="alternate" hreflang="{"es" if lang == "en" else "en"}" href="{alt}">'
           f'<link rel="alternate" hreflang="x-default" href="{SITE + ("guides/" + path.split("/", 1)[1] if lang == "en" else alt_path)}">') if alt else ""
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} | SingVoz</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{canon}">{hre}
<meta property="og:type" content="article"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}og-image.png"><meta name="twitter:card" content="summary_large_image"><link rel="icon" href="../favicon.svg"><link rel="apple-touch-icon" href="../logo.png">
<meta name="theme-color" content="#07080b"><style>{CSS}</style><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script></head><body>
<header><div class="bar"><a class="brand" href="../">{LOGO}<span>Sing<span class="grad">Voz</span></span></a><span class="sp"></span>
<a class="btn" href="../{L['dir']}/">{L['guides']}</a><a class="btn" href="{'../' + alt_path if alt_path else '../' + L['other'] + '/'}">{'ES' if lang == 'en' else 'EN'}</a><a class="btn p" href="../#planes">⭐ {L['pro']}</a></div></header>
{body}
<footer><span>© 2026 {L['foot']}</span><span><a href="../legal.html">{L['legal']}</a> · <a href="mailto:hola@singvoz.com">hola@singvoz.com</a></span></footer>
</body></html>
"""


def aside(lang, cta):
    L = T[lang]
    return (f"<aside><div class='box'><span class='tag'>{L['box']}</span><div class='price'>{L['price']}</div>"
            f"<ul>{''.join(f'<li>{E(x)}</li>' for x in L['boxl'])}</ul>"
            f"<div class='cta'><a class='btn p' href='../#planes'>⭐ {L['pro']}</a><a class='btn' href='../{cta}'>{L['free']}</a></div>"
            f"<p class='muted'>{L['billing']}</p></div></aside>")


def main():
    made = []
    for lang in ("en", "es"):
        L = T[lang]
        os.makedirs(os.path.join(ROOT, L["dir"]), exist_ok=True)
        cards = []
        for g in GUIDES:
            c = g["c"][lang]
            path = f"{L['dir']}/{g[lang]}.html"
            alt_lang = "es" if lang == "en" else "en"
            alt_path = f"{T[alt_lang]['dir']}/{g[alt_lang]}.html"
            others = "".join(f"<a href='{o[lang]}.html'><b>{E(o['c'][lang]['t'])}</b></a>" for o in GUIDES if o is not g)
            body = (f"<main><article><span class='tag'>{L['guides']}</span><h1>{c['h']}</h1><p class='lead'>{E(c['lead'])}</p>"
                    f"<div class='cta'><a class='btn p' href='../{g['cta']}'>🎙️ {L['free']}</a><a class='btn' href='../#planes'>⭐ {L['pro']} · {L['price'].split(' ', 1)[1]}</a></div>"
                    + "".join(block(k, v, lang) for k, v in c["b"])
                    + f"<h2>{L['faq']}</h2>" + "".join(f"<details><summary>{E(q)}</summary><p>{E(a)}</p></details>" for q, a in c["faq"])
                    + f"<h2>{L['moreG']}</h2><div class='more'>{others}</div></article>{aside(lang, g['cta'])}</main>")
            ld = {"@context": "https://schema.org", "@graph": [
                {"@type": "Article", "headline": c["t"], "description": c["d"], "inLanguage": lang, "url": SITE + path,
                 "publisher": {"@type": "Organization", "name": "SingVoz", "logo": SITE + "logo.png"}},
                {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]}]}
            with open(os.path.join(ROOT, path), "w", encoding="utf-8") as f:
                f.write(shell(lang, c["t"], c["d"], path, alt_path, body, ld))
            made.append(path)
            cards.append(f"<a href='{g[lang]}.html'><b>{E(c['t'])}</b><br><span class='muted'>{E(c['d'])}</span></a>")
        idx_path = f"{L['dir']}/index.html"
        alt_idx = f"{T['es' if lang == 'en' else 'en']['dir']}/index.html"
        body = (f"<main style='grid-template-columns:1fr'><article><span class='tag'>{L['guides']}</span><h1>{E(L['idx'])}</h1><p class='lead'>{E(L['idxd'])}</p>"
                f"<div class='more'>{''.join(cards)}</div></article></main>")
        with open(os.path.join(ROOT, idx_path), "w", encoding="utf-8") as f:
            f.write(shell(lang, L["idx"], L["idxd"], idx_path, alt_idx, body, {"@context": "https://schema.org", "@type": "CollectionPage", "name": L["idx"], "url": SITE + idx_path}))
        made.append(idx_path)
    with open(os.path.join(ROOT, "data", "guides.json"), "w", encoding="utf-8") as f:
        json.dump({"pages": made}, f, ensure_ascii=False, indent=1)
    print(f"Guías creadas: {len(made)}")


if __name__ == "__main__":
    main()
