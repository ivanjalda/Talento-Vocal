# -*- coding: utf-8 -*-
"""INVENTARIO MEDIBLE DE LOS MOTORES DE SINGVOZ (diario).
Funcion: lee todos los workflows de .github/workflows y todos los scripts de scripts/*.py (y yarvis/director.py) y arma una lista
con una entrada por script: que hace (primera linea de su descripcion), en que workflow corre, cada cuanto, que archivo de data escribe
y la fecha de su ultima salida. Asi se cuenta el avance hacia la meta de motores.
Metrica: total_motores (scripts distintos), cuantos corren solos y cuantos no estan conectados a ningun workflow.
Escribe data/motores.json. Con --seco solo muestra. Siempre termina bien (exit 0)."""
import ast
import glob
import json
import os
import re
import sys
from datetime import datetime, timezone

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def primera_linea(src):
    try:
        d = ast.get_docstring(ast.parse(src)) or ""
    except Exception:
        return ""
    for l in d.splitlines():
        l = l.strip(" -*\t")
        if l:
            return l[:200]
    return ""


def leer_workflow(path):
    t = open(path, encoding="utf-8", errors="ignore").read()
    n = re.search(r"^name:\s*(.+)$", t, re.M)
    crons = re.findall(r"cron:\s*[\"']([^\"']+)[\"']", t)
    disp = "workflow_dispatch" in t
    scripts = re.findall(r"python3?\s+((?:scripts|yarvis)/[A-Za-z0-9_]+\.py)", t)
    return {"archivo": os.path.basename(path), "nombre": (n.group(1).strip().strip("\"'") if n else os.path.basename(path)),
            "crons": crons, "manual": disp, "scripts": scripts}


def frecuencia(cron):
    p = cron.split()
    if len(p) != 5:
        return cron
    m, h, dom, mon, dow = p
    dias = {"1": "lunes", "2": "martes", "3": "miercoles", "4": "jueves", "5": "viernes", "6": "sabado", "0": "domingo", "7": "domingo"}
    if m.startswith("*/"):
        return "cada %s minutos" % m[2:]
    if h.startswith("*/"):
        return "cada %s horas" % h[2:]
    if dow in dias and dom == "*":
        return "semanal (%s %s:%s UTC)" % (dias[dow], h.zfill(2), m.zfill(2))
    if dom == "*" and dow == "*" and h.isdigit():
        return "diario (%s:%s UTC)" % (h.zfill(2), m.zfill(2))
    return cron


def fecha_de(path):
    """Busca una fecha dentro del archivo de datos; si no hay, None."""
    try:
        d = json.load(open(path, encoding="utf-8"))
    except Exception:
        return None
    cand = []
    if isinstance(d, dict):
        for k in ("fecha", "actualizado", "updated", "generated", "generado", "fecha_actualizacion", "last_run", "ultima_ejecucion", "date", "last_update"):
            if isinstance(d.get(k), str):
                cand.append(d[k])
        h = d.get("historial")
        if isinstance(h, list) and h and isinstance(h[-1], dict) and isinstance(h[-1].get("fecha"), str):
            cand.append(h[-1]["fecha"])
    return cand[0][:25] if cand else None


def salidas(src):
    pat = re.findall(r"""["'](data/[A-Za-z0-9_\-/\.]+\.(?:json|txt|csv))["']""", src)
    # rutas armadas con os.path.join(..., "data", "x.json")
    for m in re.finditer(r"""["']data["']\s*,\s*((?:["'][A-Za-z0-9_\-\.]+["']\s*,\s*)*["'][A-Za-z0-9_\-\.]+\.(?:json|txt|csv)["'])""", src):
        partes = re.findall(r"""["']([^"']+)["']""", m.group(1))
        pat.append("data/" + "/".join(partes))
    out = []
    for p in pat:
        if p not in out:
            out.append(p)
    return out


def escribe(src, ruta):
    """Heuristica: el archivo se ESCRIBE si su ruta (o la variable que la guarda) esta en una linea con dump/write/open(...'w')."""
    base = os.path.basename(ruta)
    nombres = {re.escape(base)}
    for m in re.finditer(r"^\s*([A-Za-z_]\w*)\s*=\s*[^\n]*" + re.escape(base), src, re.M):
        nombres.add(r"\b" + m.group(1) + r"\b")
    for linea in src.splitlines():
        if re.search(r"dump\(|write|\bopen\([^\n]*[\"']w[b]?[\"']|[\"']w[\"']", linea) and any(re.search(n, linea) for n in nombres):
            return True
    return False


def main():
    seco = "--seco" in sys.argv
    try:
        wfs = [leer_workflow(p) for p in sorted(glob.glob(os.path.join(RAIZ, ".github", "workflows", "*.yml")))]
        por_script = {}
        for w in wfs:
            for s in w["scripts"]:
                por_script.setdefault(s, [])
                if w not in por_script[s]:
                    por_script[s].append(w)
        scripts = sorted(glob.glob(os.path.join(RAIZ, "scripts", "*.py"))) + [os.path.join(RAIZ, "yarvis", "director.py")]
        motores = []
        for p in scripts:
            if not os.path.isfile(p):
                continue
            rel = os.path.relpath(p, RAIZ)
            src = open(p, encoding="utf-8", errors="ignore").read()
            ws = por_script.get(rel, [])
            freq = []
            for w in ws:
                for c in w["crons"]:
                    f = frecuencia(c)
                    if f not in freq:
                        freq.append(f)
            todas = salidas(src)
            esc = [s for s in todas if escribe(src, s)]
            seguro = bool(esc)
            if not esc:
                esc = [s for s in todas if not s.endswith("c16_config.json")]
            sal = esc[0] if esc else ("yarvis/estado.json" if rel.endswith("director.py") else None)
            ult = fecha_de(os.path.join(RAIZ, sal)) if sal else None
            motores.append({"script": rel, "funcion": primera_linea(src), "workflow": [w["nombre"] for w in ws] or None,
                            "frecuencia": freq or (["solo manual"] if ws else None), "salida": sal, "salida_segura": seguro, "otras_salidas": esc[1:6],
                            "ultima_salida": ult, "conectado_a_workflow": bool(ws)})
        sal = {"fecha": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "total_motores": len(motores),
               "con_workflow": sum(1 for m in motores if m["conectado_a_workflow"]),
               "sin_workflow": [m["script"] for m in motores if not m["conectado_a_workflow"]],
               "workflows": len(wfs), "motores": motores}
        print("Inventario: %d motores (%d con workflow) en %d workflows; sin workflow: %s" % (len(motores), sal["con_workflow"], len(wfs), sal["sin_workflow"]))
        if not seco:
            json.dump(sal, open(os.path.join(RAIZ, "data", "motores.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception as ex:
        print("Inventario: error controlado:", ex)


if __name__ == "__main__":
    main()
    sys.exit(0)
