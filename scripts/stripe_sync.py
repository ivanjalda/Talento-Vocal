#!/usr/bin/env python3
"""
Talento Vocal - Sincronizacion de suscriptores PRO con Stripe.

Cada 15 minutos (GitHub Actions):
  1. Lee en Stripe las suscripciones activas (solo lectura).
  2. Calcula para cada cliente un codigo PRO personal (TVOC-XXXX-XXXX-XXXX).
  3. Publica en data/premium.json SOLO la huella cifrada de cada codigo
     (a partir de la huella nadie puede sacar el codigo).
  4. A cada suscriptor nuevo le envia su codigo por correo con Brevo.
  5. Si alguien cancela, su codigo deja de valer al acabar el periodo pagado.

Secretos de GitHub (se anaden al final, con el permiso del dueno):
  STRIPE_SECRET_KEY   clave restringida de Stripe, solo lectura
  BREVO_API_KEY       clave de la API de Brevo
  LICENSE_SECRET      (opcional) frase secreta para generar los codigos
Variables opcionales: SITE_URL, SENDER_EMAIL
Sin secretos, no hace nada y termina bien. Solo libreria estandar.
"""

import base64
import datetime as dt
import hashlib
import hmac
import json
import os
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREMIUM_FILE = os.path.join(ROOT, "data", "premium.json")
SENT_FILE = os.path.join(ROOT, "data", "licenses_sent.json")
ACTIVE = {"active", "trialing", "past_due"}
# Solo cuentan las suscripciones del producto "Talento Vocal PRO".
# La cuenta de Stripe es compartida con otras webs de Community16 y sus
# suscriptores nunca deben recibir codigos de Talento Vocal.
PRODUCT_ID = os.environ.get("TV_PRODUCT_ID", "").strip() or "prod_VhZNSWUGwzfCla"
PRICE_ID = os.environ.get("TV_PRICE_ID", "").strip()


def is_talento_vocal(sub):
    for item in (sub.get("items") or {}).get("data", []):
        price = item.get("price") or {}
        prod = price.get("product")
        prod = prod.get("id") if isinstance(prod, dict) else prod
        if prod == PRODUCT_ID:
            return True
    return False
DEFAULT_URL = "https://ivanjalda.github.io/Talento-Vocal/"


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def license_code(secret, customer_id):
    raw = hmac.new(secret.encode(), customer_id.encode(), hashlib.sha256).digest()
    b32 = base64.b32encode(raw).decode().replace("=", "").replace("O", "8").replace("I", "9")
    return f"TVOC-{b32[0:4]}-{b32[4:8]}-{b32[8:12]}"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def stripe_subscriptions(key):
    subs, after = [], None
    while True:
        params = [("status", "all"), ("limit", "100"), ("expand[]", "data.customer")]
        if PRICE_ID:
            params.append(("price", PRICE_ID))
        if after:
            params.append(("starting_after", after))
        req = urllib.request.Request("https://api.stripe.com/v1/subscriptions?" + urllib.parse.urlencode(params),
                                     headers={"Authorization": f"Bearer {key}"})
        with urllib.request.urlopen(req, timeout=40) as r:
            page = json.loads(r.read().decode())
        subs.extend(page.get("data", []))
        if not page.get("has_more") or not page.get("data"):
            return subs
        after = page["data"][-1]["id"]


def send_code(brevo_key, sender, email, name, code, site):
    link = f"{site}?pro={code}#planes"
    html = f"""<div style="font-family:Arial,sans-serif;background:#07080b;color:#e9eef6;padding:28px">
<div style="max-width:560px;margin:auto;background:#0e1117;border:1px solid #222a36;border-radius:16px;padding:28px">
<h1 style="margin:0 0 6px;font-size:24px">🎙️ Talento Vocal <span style="color:#ff2e7e">PRO</span></h1>
<p>¡Gracias por suscribirte! Este es tu código PRO personal:<br>
<span style="color:#8d97a9">Thank you for subscribing! This is your personal PRO code:</span></p>
<p style="font-size:26px;font-weight:bold;letter-spacing:2px;background:#141922;border-radius:12px;padding:14px;text-align:center">{code}</p>
<p><a href="{link}" style="display:inline-block;background:#ff2e7e;color:#fff;padding:12px 20px;border-radius:12px;text-decoration:none;font-weight:bold">Activar PRO · Activate PRO</a></p>
<p style="color:#8d97a9;font-size:13px">Guárdalo: activa PRO en cualquier móvil u ordenador (sección «Planes»).<br>
Keep it: it activates PRO on any phone or computer (“Plans” section).</p>
<p style="color:#5d6778;font-size:12px">Community16 LLC · Albuquerque, NM, USA · community16jalda@gmail.com</p>
</div></div>"""
    body = {"sender": {"name": "Talento Vocal", "email": sender},
            "to": [{"email": email, **({"name": name} if name else {})}],
            "subject": "Tu código PRO de Talento Vocal · Your PRO code", "htmlContent": html}
    req = urllib.request.Request("https://api.brevo.com/v3/smtp/email", data=json.dumps(body).encode(),
                                 headers={"api-key": brevo_key, "content-type": "application/json",
                                          "accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status < 300


def main():
    key = os.environ.get("STRIPE_SECRET_KEY", "").strip()
    if not key:
        print("Stripe se conecta al final (falta STRIPE_SECRET_KEY). Todo listo para entonces.")
        if not os.path.exists(PREMIUM_FILE):
            save(PREMIUM_FILE, {"updated": None, "hashes": []})
        return 0
    secret = os.environ.get("LICENSE_SECRET", "").strip() or sha("tvoc-license|" + key)
    brevo = os.environ.get("BREVO_API_KEY", "").strip()
    sender = os.environ.get("SENDER_EMAIL", "").strip() or "community16jalda@gmail.com"
    site = os.environ.get("SITE_URL", "").strip() or DEFAULT_URL
    try:
        subs = stripe_subscriptions(key)
    except Exception as e:  # noqa: BLE001
        print("ERROR leyendo Stripe:", e)
        return 1
    sent_set = set(load(SENT_FILE, {"sent": []}).get("sent", []))
    hashes, new_sent, errors = set(), 0, 0
    for s in subs:
        if s.get("status") not in ACTIVE or not is_talento_vocal(s):
            continue
        cust = s.get("customer") or {}
        cid = cust.get("id") if isinstance(cust, dict) else str(cust)
        if not cid:
            continue
        code = license_code(secret, cid)
        hashes.add(sha(code))
        marker = sha("sent|" + cid)
        if marker in sent_set:
            continue
        email = cust.get("email") if isinstance(cust, dict) else None
        if not (brevo and email):
            print("Suscriptor nuevo pendiente de correo; se reintenta en la siguiente vuelta.")
            continue
        try:
            if send_code(brevo, sender, email, cust.get("name"), code, site):
                sent_set.add(marker)
                new_sent += 1
        except Exception as e:  # noqa: BLE001
            errors += 1
            print("Aviso: no se pudo enviar un código:", e)
    new_hashes = sorted(hashes)
    if new_hashes != sorted(load(PREMIUM_FILE, {"hashes": []}).get("hashes", [])):
        save(PREMIUM_FILE, {"updated": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "hashes": new_hashes})
    save(SENT_FILE, {"sent": sorted(sent_set)})
    print(f"Suscriptores PRO activos: {len(new_hashes)} · códigos enviados ahora: {new_sent}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
