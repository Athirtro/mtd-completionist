"""Punto de entrada de la aplicación de escritorio.

Ejecuta:  python app.py

El mismo archivo sirve para la versión de código fuente y para el ejecutable
creado con PyInstaller en Windows.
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

EMPACADO = bool(getattr(sys, "frozen", False))


def _carpeta_recursos() -> Path:
    """Carpeta con la interfaz y los iconos (dentro del .exe si está empaquetado)."""
    if EMPACADO:
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    return Path(__file__).resolve().parent


def _carpeta_datos() -> Path:
    """Carpeta donde se guarda progreso.json.

    En el ejecutable se usa la carpeta donde está el .exe, para que el progreso
    quede junto al programa y no dentro de la carpeta temporal de PyInstaller.
    """
    if EMPACADO:
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


CARPETA_RECURSOS = _carpeta_recursos()
ARCHIVO_PROGRESO = _carpeta_datos() / "progreso.json"
INTERFAZ = CARPETA_RECURSOS / "ui" / "index.html"
ICONO = CARPETA_RECURSOS / "assets" / "icono.ico"


def _mostrar_error_fatal(mensaje: str) -> None:
    """Avisa con una ventana de Windows cuando no hay consola visible."""
    try:
        if sys.platform == "win32":
            import ctypes

            ctypes.windll.user32.MessageBoxW(
                0,
                mensaje,
                "No se pudo abrir el registro de progreso",
                0x10,
            )
        else:
            print(mensaje, file=sys.stderr)
    except Exception:
        print(mensaje, file=sys.stderr)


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
    webview.start(
        debug=os.environ.get("MTD_DEBUG") == "1",
        icon=str(ICONO) if ICONO.exists() else None,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        _mostrar_error_fatal(
            "La aplicación no pudo abrirse.\n\n"
            f"Detalle: {error}\n\n"
            "Comprueba que Windows tenga instalado WebView2 (viene incluido "
            "en Windows 10 y 11 actualizados)."
        )
        if EMPACADO:
            raise SystemExit(1)
        raise
