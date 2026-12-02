"""Puente entre la interfaz web y el progreso guardado.

pywebview expone una instancia de ``Api`` a JavaScript. Cada método público
puede llamarse desde la interfaz y devuelve datos simples (diccionarios,
listas, números y textos) que pywebview convierte a JSON automáticamente.
"""

from __future__ import annotations

import threading
from pathlib import Path

import config
import logica
from almacen import Almacen


class Api:
    def __init__(self, ruta_progreso: str | Path) -> None:
        self._almacen = Almacen(ruta_progreso)
        self._candado = threading.Lock()
        self._claves_validas = logica.claves_validas()

        completadas, avisos = self._almacen.cargar()
        ignoradas = len(completadas - self._claves_validas)
        self._completadas = completadas & self._claves_validas
        if ignoradas:
            avisos.append(
                {
                    "tipo": "info",
                    "mensaje": (
                        f"Se ignoraron {logica.formatear_numero(ignoradas)} registro(s) "
                        "de progreso que ya no corresponden a ninguna combinación "
                        "actual. Se descartarán al guardar el próximo cambio."
                    ),
                }
            )
        self._avisos = avisos

    # ------------------------------------------------------------------
    # Métodos que usa la interfaz
    # ------------------------------------------------------------------
    def obtener_estado(self) -> dict:
        """Estado inicial completo: opciones, progreso y avisos."""
        with self._candado:
            estado = self._resumen()
            estado.update(
                {
                    "juego": config.NOMBRE_JUEGO,
                    "arbol": logica.arbol(),
                    "claves_completadas": sorted(self._completadas),
                    "avisos": list(self._avisos),
                }
            )
            return estado

    def marcar(self, clave: str, completada: bool) -> dict:
        """Marca o desmarca una combinación y guarda el cambio al instante."""
        if not isinstance(clave, str) or not isinstance(completada, bool):
            return self._respuesta_error(
                "La aplicación recibió datos no válidos. Inténtalo de nuevo."
            )

        if clave not in self._claves_validas:
            return self._respuesta_error(
                "Esa combinación ya no existe en la lista actual. "
                "Cierra y vuelve a abrir la aplicación para actualizarla."
            )

        with self._candado:
            antes = set(self._completadas)
            if completada:
                self._completadas.add(clave)
            else:
                self._completadas.discard(clave)

            guardado, error = self._almacen.guardar(self._completadas)
            if not guardado:
                self._completadas = antes
                return self._respuesta_error(error or "No se pudo guardar el progreso.")

            return self._respuesta_ok()

    def reiniciar(self) -> dict:
        """Borra todo el progreso, pidiendo confirmación desde la interfaz."""
        with self._candado:
            antes = set(self._completadas)
            self._completadas.clear()
            guardado, error = self._almacen.guardar(self._completadas)
            if not guardado:
                self._completadas = antes
                return self._respuesta_error(error or "No se pudo borrar el progreso.")

            return self._respuesta_ok()

    def reintentar_guardado(self) -> dict:
        """Vuelve a escribir el progreso actual (por ejemplo, tras un error)."""
        with self._candado:
            guardado, error = self._almacen.guardar(self._completadas)
            if not guardado:
                return self._respuesta_error(error or "No se pudo guardar el progreso.")
            return self._respuesta_ok()

    # ------------------------------------------------------------------
    # Utilidades internas
    # ------------------------------------------------------------------
    def _resumen(self) -> dict:
        total = logica.total_combinaciones()
        completadas = len(self._completadas)
        return {
            "total": total,
            "completadas": completadas,
            "porcentaje": logica.porcentaje(completadas, total),
            "porcentaje_texto": logica.formatear_porcentaje(completadas, total),
            "resumen_texto": logica.formatear_resumen(completadas, total),
        }

    def _respuesta_ok(self) -> dict:
        return {"ok": True, "error": None, **self._resumen()}

    def _respuesta_error(self, mensaje: str) -> dict:
        return {"ok": False, "error": mensaje, **self._resumen()}
