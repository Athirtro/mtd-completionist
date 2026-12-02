"""Punto de entrada de la aplicación de escritorio.

Ejecuta:  python app.py
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

try:
    import webview
except ImportError:
    print(
        "No se encontró pywebview. Instálalo con:\n"
        "    pip install -r requirements.txt",
        file=sys.stderr,
    )
    raise SystemExit(1)

import config
from api import Api

CARPETA_BASE = Path(__file__).resolve().parent
ARCHIVO_PROGRESO = CARPETA_BASE / "progreso.json"
INTERFAZ = CARPETA_BASE / "ui" / "index.html"


def main() -> None:
    api = Api(ARCHIVO_PROGRESO)
    webview.create_window(
        f"{config.NOMBRE_JUEGO} — Registro de progreso",
        str(INTERFAZ),
        js_api=api,
        width=1180,
        height=880,
        min_size=(860, 600),
    )
    webview.start(debug=os.environ.get("MTD_DEBUG") == "1")


if __name__ == "__main__":
    main()
