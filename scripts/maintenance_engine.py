#!/usr/bin/env python3
"""
Talento Vocal - Motor de mantenimiento automatico.

Se ejecuta solo cada pocas horas. Busca fallos y los corrige sin ayuda:
  1. Archivos estropeados (web o datos): vuelve a la ultima version buena.
  2. Datos desordenados: quita canciones repetidas o incompletas y
     puntuaciones imposibles del ranking.
  3. Procesos automaticos que fallaron: los vuelve a lanzar.
  4. Si hoy no hay canciones nuevas: lanza el motor de canciones.
  5. Si la web publicada no responde: vuelve a publicarla.
Guarda el resultado en data/health.json (lo ves en tu panel de dueno)
y, si ha corregido algo o algo necesita atencion, avisa por correo.
Solo libreria estandar.
"""

import datetime as dt
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.environ.get("GITHUB_REPOSITORY", "ivanjalda/Talento-Vocal")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
SITE = (os.environ.get("SITE_URL") or "https://ivanjalda.github.io/Talento-Vocal/").rstrip("/") + "/"
OWNER = os.environ.get("OWNER_EMAIL", "").strip() or "community16jalda@gmail.com"
NOW = dt.datetime.now(dt.timezone.utc)

checks, fixes, attention = [], [], []


def log_check(name, ok, note=""):
    checks.append({"name": name, "ok": bool(ok), "note": note})


def path(p):
    return os.path.join(ROOT, p)


# ---------------------------------------------------------------- validadores
REQUIRED_IDS = ["userBtn", "espacio", "favList", "adminBox", "authModal", "botPanel", "botBtn",
                "songList", "studio", "scanner", "planes", "proActivate"]


def valid_json(text):
    try:
        json.loads(text)
        return True
    except Exception:  # noqa: BLE001
        return False


def valid_index(text):
    if "</html>" not in text or len(text) < 50000:
        return False
    for i in REQUIRED_IDS:
        if f'id="{i}"' not in text:
            return False
    scripts = re.findall(r"<script>(.*?)</script>", text, re.S)
    if not scripts:
        return False
    js = max(scripts, key=len)
    try:
        es = set(re.findall(r'"([\w.]+)":', js[js.index(" es:{"):js.index(" en:{")]))
        en = set(re.findall(r'"([\w.]+)":', js[js.index(" en:{"):js.index("};\nlet LANG")]))
        if es != en or len(es) < 100:
            return False
    except ValueError:
        return False
    node = shutil.which("node")
    if node:
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(js)
            tmp = f.name
        ok = subprocess.run([node, "--check", tmp], capture_output=True).returncode == 0
        os.unlink(tmp)
        if not ok:
            return False
    return True


def valid_legal(text):
    return "</html>" in text and "Community16" in text and 'id="privacidad"' in text


FILES = {
    "index.html": valid_index,
    "legal.html": valid_legal,
    "manifest.json": valid_json,
    "data/generated_songs.json": lambda t: valid_json(t) and len(json.loads(t).get("songs", [])) >= 3,
    "data/vocal_ranking.json": lambda t: valid_json(t) and isinstance(json.loads(t).get("entries"), list),
    "data/premium.json": lambda t: valid_json(t) and isinstance(json.loads(t).get("hashes"), list),
}


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True).stdout


def repair_files():
    for rel, ok in FILES.items():
        try:
            with open(path(rel), encoding="utf-8") as f:
                cur = f.read()
        except FileNotFoundError:
            cur = ""
        if ok(cur):
            log_check(f"Archivo {rel}", True)
            continue
        restored = False
        for sha in git("log", "--format=%H", "-n", "40", "--", rel).split():
            old = git("show", f"{sha}:{rel}")
            if old and ok(old):
                with open(path(rel), "w", encoding="utf-8") as f:
                    f.write(old)
                fixes.append(f"{rel} tenía un fallo: recuperada la última versión buena ({sha[:7]}).")
                restored = True
                break
        log_check(f"Archivo {rel}", restored, "recuperado" if restored else "sin versión buena")
        if not restored:
            attention.append(f"{rel} tiene un fallo y no hay copia buena reciente.")


# ---------------------------------------------------------------- datos
SONG_KEYS = ("id", "date", "title", "bpm", "tonic", "mode", "chords", "drums", "melody", "lyrics", "license")


def clean_data():
    p = path("data/generated_songs.json")
    with open(p, encoding="utf-8") as f:
        data = json.load(f)
    songs, seen, out = data.get("songs", []), set(), []
    for s in songs:
        if s.get("id") in seen or any(k not in s for k in SONG_KEYS):
            continue
        if not (40 <= s.get("bpm", 0) <= 200) or not s.get("melody"):
            continue
        if not all(s.get("title", {}).get(l) and s.get("lyrics", {}).get(l) for l in ("es", "en")):
            continue
        seen.add(s["id"])
        out.append(s)
    out.sort(key=lambda s: (s["date"], s["id"]), reverse=True)
    if len(out) != len(songs) or out != songs:
        if len(out) >= 3:
            data["songs"], data["total"] = out, len(out)
            with open(p, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=1)
            fixes.append(f"Catálogo ordenado y limpio: {len(songs) - len(out)} canciones repetidas o incompletas quitadas.")
    log_check("Catálogo de canciones", len(out) >= 3, f"{len(out)} canciones")

    p = path("data/vocal_ranking.json")
    with open(p, encoding="utf-8") as f:
        rk = json.load(f)
    ent = rk.get("entries", [])
    good = [e for e in ent if isinstance(e.get("score"), (int, float)) and 0 <= e["score"] <= 100]
    if len(good) != len(ent):
        rk["entries"] = good
        with open(p, "w", encoding="utf-8") as f:
            json.dump(rk, f, ensure_ascii=False, indent=1)
        fixes.append(f"Ranking limpio: {len(ent) - len(good)} puntuaciones imposibles quitadas.")
    log_check("Ranking", True, f"{len(good)} voces")
    return out


# ---------------------------------------------------------------- GitHub
def gh(method, url, body=None):
    if not TOKEN:
        return None
    req = urllib.request.Request("https://api.github.com/repos/" + REPO + url, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + TOKEN, "Accept": "application/vnd.github+json",
                                          "User-Agent": "talento-vocal-mantenimiento"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except Exception as e:  # noqa: BLE001
        print("GitHub:", method, url, e)
        return None


WATCH = ["Motor diario Talento Vocal", "Motor de mejora diaria", "Suscriptores PRO (Stripe)", "pages build and deployment"]


def heal_workflows(songs):
    data = gh("GET", "/actions/runs?per_page=60")
    if data is None:
        log_check("Procesos automáticos", True, "sin acceso (se revisa en la próxima vuelta)")
        return
    runs = data.get("workflow_runs", [])
    for name in WATCH:
        done = [r for r in runs if r.get("name") == name and r.get("status") == "completed"]
        if not done:
            log_check(name, True, "aún sin ejecuciones")
            continue
        last = done[0]
        if last.get("conclusion") in ("success", "skipped", "neutral", "cancelled"):  # cancelado = sustituido por uno mas nuevo
            log_check(name, True)
        elif last.get("run_attempt", 1) < 3:
            ok = gh("POST", f"/actions/runs/{last['id']}/rerun-failed-jobs", {}) is not None
            log_check(name, ok, "relanzado")
            if ok:
                fixes.append(f"«{name}» había fallado: relanzado automáticamente.")
            else:
                attention.append(f"«{name}» ha fallado y no se pudo relanzar.")
        else:
            log_check(name, False, "falló 3 veces")
            attention.append(f"«{name}» ha fallado 3 veces seguidas.")

    today = NOW.date().isoformat()
    newest = songs[0]["date"] if songs else ""
    running = any(r.get("name") == WATCH[0] and r.get("status") != "completed" for r in runs)
    if newest != today and NOW.hour >= 9 and not running:
        ok = gh("POST", "/actions/workflows/music_update.yml/dispatches", {"ref": "main"}) is not None
        log_check("Canciones de hoy", ok, "motor lanzado")
        if ok:
            fixes.append("Hoy no había canciones nuevas: motor de canciones lanzado.")
    else:
        log_check("Canciones de hoy", True, newest)


def check_live():
    bad = []
    for u in ["", "legal.html", "data/generated_songs.json", "logo.png", "sitemap.xml"]:
        try:
            req = urllib.request.Request(SITE + u, headers={"User-Agent": "talento-vocal-mantenimiento"})
            with urllib.request.urlopen(req, timeout=30) as r:
                if r.status != 200:
                    bad.append(u or "inicio")
        except Exception:  # noqa: BLE001
            bad.append(u or "inicio")
    if bad:
        ok = gh("POST", "/pages/builds") is not None
        log_check("Web publicada", False, "republicada" if ok else "sin respuesta")
        if ok:
            fixes.append("La web publicada no respondía bien (" + ", ".join(bad) + "): publicada de nuevo.")
        else:
            attention.append("La web publicada no responde: " + ", ".join(bad))
    else:
        log_check("Web publicada", True)


# ---------------------------------------------------------------- informe
def send_mail():
    key = os.environ.get("BREVO_API_KEY", "").strip()
    if not key or not (fixes or attention):
        return
    sender = os.environ.get("SENDER_EMAIL", "").strip() or "community16jalda@gmail.com"
    items = "".join(f"<li>✅ {x}</li>" for x in fixes) + "".join(f"<li>👀 {x}</li>" for x in attention)
    html = (f"<div style='font-family:Arial,sans-serif;max-width:600px'>"
            f"<img src='{SITE}logo.png' width='64' alt='Talento Vocal'>"
            f"<h2>Mantenimiento automático de Talento Vocal</h2>"
            f"<p>El motor de mantenimiento ha revisado la web y esto es lo que ha hecho:</p><ul>{items}</ul>"
            f"<p>Puedes ver el estado completo en tu panel: <a href='{SITE}#espacio'>Mi espacio</a>.</p>"
            f"<p style='color:#888'>Community16 · Talento Vocal</p></div>")
    body = {"sender": {"name": "Talento Vocal", "email": sender}, "to": [{"email": OWNER}],
            "subject": ("Talento Vocal: " + (f"{len(fixes)} arreglo(s) automático(s)" if fixes else "revisa una cosa")),
            "htmlContent": html}
    try:
        req = urllib.request.Request("https://api.brevo.com/v3/smtp/email", data=json.dumps(body).encode(),
                                     headers={"api-key": key, "content-type": "application/json", "accept": "application/json"})
        urllib.request.urlopen(req, timeout=30).read()
    except Exception as e:  # noqa: BLE001
        print("Correo:", e)


def write_health():
    p = path("data/health.json")
    try:
        with open(p, encoding="utf-8") as f:
            old = json.load(f)
    except Exception:  # noqa: BLE001
        old = {}
    status = "attention" if attention else ("fixed" if fixes else "ok")
    hist = old.get("history", [])
    if fixes or attention:
        hist.insert(0, {"date": NOW.strftime("%Y-%m-%d %H:%M"), "fixes": fixes, "attention": attention})
    out = {"updated": NOW.strftime("%Y-%m-%dT%H:%M:%SZ"), "status": status, "checks": checks,
           "fixes": fixes, "attention": attention, "history": hist[:40],
           "total_fixes": old.get("total_fixes", 0) + len(fixes)}
    with open(p, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)


def main():
    repair_files()
    songs = clean_data()
    heal_workflows(songs)
    check_live()
    write_health()
    send_mail()
    print(f"Revisiones: {len(checks)} · arreglos: {len(fixes)} · atención: {len(attention)}")
    for x in fixes + attention:
        print(" -", x)


if __name__ == "__main__":
    main()
