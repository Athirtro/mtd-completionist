"""Generación de combinaciones y cálculos de avance.

No contiene datos del juego: todo se toma de ``config.py``.
"""

from __future__ import annotations

from typing import Iterator

import config

SEPARADOR = "|"


def clave(personaje: str, arma: str, mapa: str, dificultad: int) -> str:
    """Identificador legible y estable de una combinación."""
    return SEPARADOR.join((personaje, arma, mapa, str(dificultad)))


def generar_combinaciones() -> Iterator[tuple[str, str, str, int]]:
    """Recorre el producto cartesiano personajes × armas × mapas × dificultades."""
    for personaje in config.PERSONAJES:
        for arma in config.ARMAS:
            for mapa in config.MAPAS:
                for dificultad in config.DIFICULTADES:
                    yield personaje, arma, mapa, dificultad


def total_combinaciones() -> int:
    return (
        len(config.PERSONAJES)
        * len(config.ARMAS)
        * len(config.MAPAS)
        * len(config.DIFICULTADES)
    )


def claves_validas() -> set[str]:
    return {clave(*combinacion) for combinacion in generar_combinaciones()}


def arbol() -> list[dict]:
    """Agrupa las opciones para que la interfaz no tenga listas propias.

    La estructura tiene tres niveles (personaje → arma → mapa) y deja las
    dificultades como filas finales. El JavaScript solo recorre este árbol.
    """
    return [
        {
            "personaje": personaje,
            "armas": [
                {
                    "arma": arma,
                    "mapas": [
                        {"mapa": mapa, "dificultades": list(config.DIFICULTADES)}
                        for mapa in config.MAPAS
                    ],
                }
                for arma in config.ARMAS
            ],
        }
        for personaje in config.PERSONAJES
    ]


def porcentaje(completadas: int, total: int) -> float:
    """Porcentaje redondeado a un decimal (0.0 a 100.0)."""
    if total <= 0:
        return 0.0
    return round(completadas * 100 / total, 1)


def formatear_numero(valor: int) -> str:
    """Formato español con punto de miles: 6864 → «6.864»."""
    return f"{valor:,}".replace(",", ".")


def formatear_porcentaje(completadas: int, total: int) -> str:
    """Formato español con coma decimal: «1,8 %», «50 %», «100 %».

    Con casi 7.000 combinaciones, un solo avance redondea a 0,0 % y uno solo
    pendiente redondea a 100,0 %. Para no dar una impresión falsa de que no hay
    avance (o de que ya está todo), se usan los límites «< 0,1 %» y «> 99,9 %».
    """
    valor = porcentaje(completadas, total)
    if 0 < completadas < total:
        if valor == 0.0:
            return "< 0,1 %"
        if valor >= 100.0:
            return "> 99,9 %"

    texto = f"{valor:.1f}"
    if texto.endswith(".0"):
        texto = texto[:-2]
    return texto.replace(".", ",") + " %"


def formatear_resumen(completadas: int, total: int) -> str:
    return (
        f"{formatear_numero(completadas)} de {formatear_numero(total)}"
        f" — {formatear_porcentaje(completadas, total)}"
    )
