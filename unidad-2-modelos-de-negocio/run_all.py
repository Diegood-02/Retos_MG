"""
Ejecuta los scripts de la Unidad II y guarda cada salida en salidas/ (para tomar capturas y comparar).

  python run_all.py                 # todo: integrador + retos + casos
  python run_all.py --solo retos    # solo un bloque (integrador, retos o casos)
  python run_all.py --lista         # muestra los scripts sin ejecutarlos

Los scripts se ejecutan con salidas/ como carpeta de trabajo: ahi caen tambien las graficas
(PNG) y los CSV que generan algunos scripts. Codigo de salida distinto de 0 si algun script falla.
"""
import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SALIDAS = RAIZ / "salidas"
BLOQUES = ("integrador_refaccionaria_reyes", "retos", "casos")
ALIAS = {"integrador": "integrador_refaccionaria_reyes"}


def scripts(bloque):
    return sorted((RAIZ / bloque).glob("*.py"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solo", choices=["integrador", "retos", "casos"], help="ejecutar solo un bloque")
    ap.add_argument("--lista", action="store_true", help="solo listar")
    a = ap.parse_args()
    bloques = [ALIAS.get(a.solo, a.solo)] if a.solo else list(BLOQUES)
    SALIDAS.mkdir(exist_ok=True)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1", "MPLBACKEND": "Agg"}
    resultados = []
    for b in bloques:
        for s in scripts(b):
            if a.lista:
                print(f"{b}/{s.name}")
                continue
            t0 = time.time()
            p = subprocess.run([sys.executable, str(s)], cwd=SALIDAS, env=env, capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=300)
            salida = SALIDAS / f"{b.split('_')[0]}__{s.stem}.txt"
            salida.write_text(p.stdout + (("\n[stderr]\n" + p.stderr) if p.stderr.strip() else ""), encoding="utf-8")
            estado = "OK" if p.returncode == 0 else "ERROR"
            resultados.append((b, s.name, estado, time.time() - t0))
            print(f"[{estado:<5}] {b}/{s.name} ({time.time() - t0:.1f}s)")
            if p.returncode != 0:
                print("        " + (p.stderr.strip().splitlines() or ["(sin detalle)"])[-1])
    if not a.lista:
        fallas = [r for r in resultados if r[2] != "OK"]
        print(f"\n{len(resultados) - len(fallas)}/{len(resultados)} scripts OK. Salidas en: {SALIDAS}")
        sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
