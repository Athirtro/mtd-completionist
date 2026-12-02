"""Pruebas de la generación de combinaciones y de los cálculos de avance."""

import unittest
from unittest import mock

import config
import logica


class TestCombinaciones(unittest.TestCase):
    def test_total_es_6864(self):
        self.assertEqual(logica.total_combinaciones(), 6864)
        self.assertEqual(13 * 11 * 3 * 16, 6864)

    def test_cantidad_y_unicidad(self):
        combinaciones = list(logica.generar_combinaciones())

        self.assertEqual(len(combinaciones), 6864)
        self.assertEqual(len(set(combinaciones)), 6864)
        self.assertEqual({c[0] for c in combinaciones}, set(config.PERSONAJES))
        self.assertEqual({c[1] for c in combinaciones}, set(config.ARMAS))
        self.assertEqual({c[2] for c in combinaciones}, set(config.MAPAS))
        self.assertEqual({c[3] for c in combinaciones}, set(config.DIFICULTADES))

    def test_orden_del_producto_cartesiano(self):
        combinaciones = list(logica.generar_combinaciones())

        primera = combinaciones[0]
        ultima = combinaciones[-1]
        self.assertEqual(primera, ("Shana", "Revolver", "Bosque", 0))
        self.assertEqual(ultima, ("Raven", "Pistola de riego", "Huerto de calabazas", 15))

    def test_clave_legible(self):
        self.assertEqual(
            logica.clave("Shana", "Revolver", "Bosque", 0),
            "Shana|Revolver|Bosque|0",
        )

    def test_arbol_cubre_las_mismas_combinaciones(self):
        vistos = set()
        cantidad = 0

        for personaje in logica.arbol():
            for arma in personaje["armas"]:
                for mapa in arma["mapas"]:
                    for dificultad in mapa["dificultades"]:
                        vistos.add(
                            (
                                personaje["personaje"],
                                arma["arma"],
                                mapa["mapa"],
                                dificultad,
                            )
                        )
                        cantidad += 1

        self.assertEqual(cantidad, 6864)
        self.assertEqual(vistos, set(logica.generar_combinaciones()))

    def test_las_listas_se_pueden_modificar(self):
        with (
            mock.patch.object(config, "PERSONAJES", ["A", "B"]),
            mock.patch.object(config, "ARMAS", ["Arma 1", "Arma 2"]),
            mock.patch.object(config, "MAPAS", ["Mapa 1", "Mapa 2"]),
            mock.patch.object(config, "DIFICULTADES", [0, 1, 2]),
        ):
            self.assertEqual(logica.total_combinaciones(), 2 * 2 * 2 * 3)
            self.assertEqual(len(list(logica.generar_combinaciones())), 24)


class TestPorcentaje(unittest.TestCase):
    def test_porcentaje_numerico(self):
        self.assertEqual(logica.porcentaje(0, 6864), 0.0)
        self.assertEqual(logica.porcentaje(123, 6864), 1.8)
        self.assertEqual(logica.porcentaje(3432, 6864), 50.0)
        self.assertEqual(logica.porcentaje(6864, 6864), 100.0)

    def test_porcentaje_con_formato_español(self):
        self.assertEqual(logica.formatear_porcentaje(0, 6864), "0 %")
        self.assertEqual(logica.formatear_porcentaje(1, 6864), "< 0,1 %")
        self.assertEqual(logica.formatear_porcentaje(123, 6864), "1,8 %")
        self.assertEqual(logica.formatear_porcentaje(3432, 6864), "50 %")
        self.assertEqual(logica.formatear_porcentaje(6863, 6864), "> 99,9 %")
        self.assertEqual(logica.formatear_porcentaje(6864, 6864), "100 %")

    def test_separador_de_miles(self):
        self.assertEqual(logica.formatear_numero(0), "0")
        self.assertEqual(logica.formatear_numero(123), "123")
        self.assertEqual(logica.formatear_numero(6864), "6.864")

    def test_resumen_completo(self):
        self.assertEqual(
            logica.formatear_resumen(123, 6864),
            "123 de 6.864 — 1,8 %",
        )
        self.assertEqual(
            logica.formatear_resumen(6864, 6864),
            "6.864 de 6.864 — 100 %",
        )


if __name__ == "__main__":
    unittest.main()
