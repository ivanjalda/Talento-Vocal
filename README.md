# Talento Vocal

Descubre el ADN de tu voz · *Discover your vocal DNA*

Web bilingüe (español e inglés) de Community16 LLC:

1. **Escáner de potencial vocal**: canta 15 segundos y obtén tu tipo de voz, rango, afinación, estabilidad, pureza armónica y una puntuación de 0 a 100.
2. **Catálogo de canciones originales**: cada día el motor compone bases nuevas (acordes, ritmo, melodía guía y letra) propiedad de Community16 LLC, con licencia gratuita para redes sociales.
3. **Estudio**: graba tu voz sobre la base; se afina a la escala de la canción, se ecualiza, se le pone reverberación y se sincroniza.
4. **Mis creaciones**: todo lo grabado se guarda en el móvil del usuario y se descarga en audio (WAV) o en vídeo vertical para TikTok, Reels y Shorts.
5. **Planes**: Gratis y PRO (2,99 €/mes con Stripe). El código PRO llega por correo de forma automática.
6. **Ranking y Talento Vocal del Día**, con aviso diario en Telegram.

Todo el sonido se procesa en el navegador del usuario: la voz nunca sale de su dispositivo.

## Archivos

| Archivo | Para qué sirve |
|---|---|
| `index.html` | La web completa |
| `favicon.svg`, `manifest.json` | Logo e instalación como app en el móvil |
| `data/generated_songs.json` | Catálogo de canciones (lo escribe el motor) |
| `data/vocal_ranking.json` | Ranking (lo escribe el motor) |
| `data/premium.json` | Huellas cifradas de los códigos PRO activos |
| `scripts/music_catalog_engine.py` | Compone canciones y actualiza el ranking |
| `scripts/telegram_notifier.py` | Publica el resumen diario en Telegram |
| `scripts/stripe_sync.py` | Lee suscriptores de Stripe y envía los códigos PRO |
| `scripts/site_check.py` | Revisión automática diaria de la web |
| `.github/workflows/` | Automatización diaria y cada 15 minutos |

Solo usa la librería estándar de Python y servicios gratuitos (GitHub Pages, GitHub Actions, Telegram, Brevo).

## Al final (dominio, Telegram y cobros)

En **Settings → Secrets and variables → Actions**: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHANNEL_ES`, `TELEGRAM_CHANNEL_EN`, `STRIPE_SECRET_KEY`, `BREVO_API_KEY`.
En `index.html`, dentro de `CONFIG`: bot y canales de Telegram, enlace de pago y portal de Stripe, token de Cloudflare.

© Community16 LLC · Albuquerque, New Mexico, USA · community16jalda@gmail.com
