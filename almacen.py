"""Lectura y escritura del archivo de progreso.

El progreso se guarda en un archivo JSON local. Las escrituras son atómicas
(se escribe un archivo temporal y luego se reemplaza el original), de modo que
un cierre inesperado no deje el progreso a medias.
"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

# JSON no admite comentarios. Documentamos el formato con este campo reservado.
DESCRIPCION_FORMATO = (
    "Combinaciones completadas. Clave: Personaje|Arma|Mapa|Dificultad. "
    "Este archivo lo gestiona la aplicación; no hace falta editarlo a mano."
)

VERSION = 1


class Almacen:
    """Carga y guarda el progreso en un archivo JSON."""

    def __init__(self, ruta: str | os.PathLike[str]) -> None:
        self.ruta = Path(ruta)

    def cargar(self) -> tuple[set[str], list[dict[str, str]]]:
        """Devuelve (claves completadas, avisos para mostrar en la interfaz).

        Nunca lanza una excepción por un archivo dañado o ilegible: el aviso
        correspondiente se devuelve en la lista para que la interfaz lo muestre.
        """
        avisos: list[dict[str, str]] = []

        if not self.ruta.exists():
            guardado, error = self.guardar(set())
            if not guardado and error:
                avisos.append({"tipo": "error", "mensaje": error})
            return set(), avisos

        try:
            texto = self.ruta.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            return self._recuperar_archivo_danado(avisos)
        except OSError as error:
            avisos.append(
                {
                    "tipo": "error",
                    "mensaje": (
                        f"No se pudo leer el archivo «{self.ruta.name}» "
                        f"({error.strerror or error}). Revisa los permisos de la "
                        "carpeta de la aplicación."
                    ),
                }
            )
            return set(), avisos

        try:
            datos = json.loads(texto)
        except json.JSONDecodeError:
            return self._recuperar_archivo_danado(avisos)

        if not self._estructura_valida(datos):
            return self._recuperar_archivo_danado(avisos)

        return set(datos["completadas"]), avisos

    def guardar(self, completadas: set[str] | list[str]) -> tuple[bool, str | None]:
        """Guarda el progreso. Devuelve (éxito, mensaje de error)."""
        datos = {
            "_formato": DESCRIPCION_FORMATO,
            "version": VERSION,
            "completadas": sorted(set(completadas)),
        }
        texto = json.dumps(datos, ensure_ascii=False, indent=2) + "\n"

        try:
            descriptor, ruta_temporal = tempfile.mkstemp(
                prefix=f"{self.ruta.name}.",
                suffix=".tmp",
                dir=self.ruta.parent,
            )
        except OSError as error:
            return False, self._mensaje_error_guardado(error)

        try:
            with os.fdopen(descriptor, "w", encoding="utf-8", newline="\n") as archivo:
                archivo.write(texto)
                archivo.flush()
                os.fsync(archivo.fileno())
            os.replace(ruta_temporal, self.ruta)
        except OSError as error:
            try:
                os.unlink(ruta_temporal)
            except OSError:
                pass
            return False, self._mensaje_error_guardado(error)

        return True, None

    def _estructura_valida(self, datos: object) -> bool:
        if not isinstance(datos, dict):
            return False
        completadas = datos.get("completadas")
        if not isinstance(completadas, list):
            return False
        return all(isinstance(clave, str) for clave in completadas)

    def _recuperar_archivo_danado(
        self, avisos: list[dict[str, str]]
    ) -> tuple[set[str], list[dict[str, str]]]:
        respaldo, error = self._crear_respaldo()

        if respaldo is None:
            avisos.append(
                {
                    "tipo": "error",
                    "mensaje": (
                        "El archivo de progreso está dañado y no se pudo crear una "
                        "copia de seguridad"
                        + (f" ({error})" if error else "")
                        + ". Se muestra el avance vacío. Revisa los permisos de la "
                        "carpeta antes de seguir."
                    ),
                }
            )
            return set(), avisos

        avisos.append(
            {
                "tipo": "error",
                "mensaje": (
                    "El archivo de progreso estaba dañado y no se pudo leer. "
                    f"Se guardó una copia en «{respaldo.name}» y se empezó con el "
                    "progreso vacío."
                ),
            }
        )

        guardado, error_guardado = self.guardar(set())
        if not guardado and error_guardado:
            avisos.append({"tipo": "error", "mensaje": error_guardado})

        return set(), avisos

    def _crear_respaldo(self) -> tuple[Path | None, str | None]:
        marca = datetime.now().strftime("%Y%m%d-%H%M%S")
        destino = self.ruta.with_name(f"{self.ruta.name}.dañado-{marca}")
        contador = 2
        while destino.exists():
            destino = self.ruta.with_name(f"{self.ruta.name}.dañado-{marca}-{contador}")
            contador += 1

        try:
            os.replace(self.ruta, destino)
        except OSError as error:
            return None, error.strerror or str(error)
        return destino, None

    def _mensaje_error_guardado(self, error: OSError) -> str:
        detalle = error.strerror or str(error)
        return (
            f"No se pudo guardar el progreso en «{self.ruta.name}» ({detalle}). "
            "Asegúrate de que la carpeta de la aplicación no sea de solo lectura "
            "e inténtalo de nuevo."
        )
