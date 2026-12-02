"""Pruebas del puente que usa la interfaz (sin abrir la ventana)."""

import itertools
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import logica
from almacen import Almacen
from api import Api


class TestApi(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(self.carpeta.cleanup)
        self.ruta = Path(self.carpeta.name) / "progreso.json"

    def crear_api(self):
        return Api(self.ruta)

    def test_estado_inicial(self):
        estado = self.crear_api().obtener_estado()

        self.assertEqual(estado["juego"], "20 Minutes Till Dawn")
        self.assertEqual(estado["total"], 6864)
        self.assertEqual(estado["completadas"], 0)
        self.assertEqual(estado["resumen_texto"], "0 de 6.864 — 0 %")
        self.assertEqual(estado["claves_completadas"], [])
        self.assertEqual(estado["avisos"], [])
        self.assertTrue(self.ruta.exists())
        self.assertEqual(len(estado["arbol"]), 13)
        self.assertEqual(len(estado["arbol"][0]["armas"]), 11)
        self.assertEqual(len(estado["arbol"][0]["armas"][0]["mapas"]), 3)
        self.assertEqual(
            len(estado["arbol"][0]["armas"][0]["mapas"][0]["dificultades"]), 16
        )

    def test_marcar_y_desmarcar_persiste_entre_ejecuciones(self):
        clave = "Shana|Revolver|Bosque|0"

        respuesta = self.crear_api().marcar(clave, True)
        self.assertTrue(respuesta["ok"])
        self.assertEqual(respuesta["completadas"], 1)

        # Nueva instancia = volver a abrir la aplicación.
        segundo_arranque = self.crear_api().obtener_estado()
        self.assertIn(clave, segundo_arranque["claves_completadas"])
        self.assertEqual(segundo_arranque["completadas"], 1)

        respuesta = self.crear_api().marcar(clave, False)
        self.assertTrue(respuesta["ok"])
        self.assertEqual(respuesta["completadas"], 0)

        tercer_arranque = self.crear_api().obtener_estado()
        self.assertEqual(tercer_arranque["claves_completadas"], [])

    def test_porcentaje_con_123_completadas(self):
        claves = [
            logica.clave(*combinacion)
            for combinacion in itertools.islice(logica.generar_combinaciones(), 123)
        ]
        Almacen(self.ruta).guardar(claves)

        estado = self.crear_api().obtener_estado()

        self.assertEqual(estado["completadas"], 123)
        self.assertEqual(estado["porcentaje"], 1.8)
        self.assertEqual(estado["resumen_texto"], "123 de 6.864 — 1,8 %")

    def test_reiniciar_borra_el_progreso_guardado(self):
        clave = "Hina|Escopeta|Templo|15"
        api = self.crear_api()
        api.marcar(clave, True)

        respuesta = api.reiniciar()

        self.assertTrue(respuesta["ok"])
        self.assertEqual(respuesta["completadas"], 0)

        datos = json.loads(self.ruta.read_text(encoding="utf-8"))
        self.assertEqual(datos["completadas"], [])

        estado = self.crear_api().obtener_estado()
        self.assertEqual(estado["completadas"], 0)

    def test_clave_inexistente_no_se_guarda(self):
        api = self.crear_api()

        respuesta = api.marcar("Nadie|Nada|Ningún lado|99", True)

        self.assertFalse(respuesta["ok"])
        self.assertIn("ya no existe", respuesta["error"])
        self.assertEqual(api.obtener_estado()["completadas"], 0)

    def test_tipos_invalidos_no_se_guardan(self):
        api = self.crear_api()

        respuesta = api.marcar("Shana|Revolver|Bosque|0", "sí")

        self.assertFalse(respuesta["ok"])
        self.assertEqual(api.obtener_estado()["completadas"], 0)

    def test_registros_de_combinaciones_inexistentes_se_ignoran(self):
        valida = "Shana|Revolver|Bosque|0"
        obsoleta = "Personaje viejo|Arma vieja|Mapa viejo|0"
        Almacen(self.ruta).guardar([valida, obsoleta])

        api = self.crear_api()
        estado = api.obtener_estado()

        self.assertEqual(estado["completadas"], 1)
        self.assertEqual(estado["claves_completadas"], [valida])
        self.assertTrue(
            any(aviso["tipo"] == "info" for aviso in estado["avisos"])
        )

        # El siguiente guardado descarta la clave obsoleta.
        api.marcar("Hina|Escopeta|Templo|15", True)
        guardadas = set(
            json.loads(self.ruta.read_text(encoding="utf-8"))["completadas"]
        )
        self.assertEqual(guardadas, {valida, "Hina|Escopeta|Templo|15"})

    def test_si_falla_el_guardado_el_progreso_no_cambia(self):
        api = self.crear_api()
        clave = "Shana|Revolver|Bosque|0"

        with mock.patch.object(
            api._almacen, "guardar", return_value=(False, "No hay permisos")
        ):
            respuesta = api.marcar(clave, True)

        self.assertFalse(respuesta["ok"])
        self.assertEqual(respuesta["error"], "No hay permisos")
        self.assertEqual(api.obtener_estado()["completadas"], 0)

    def test_reintentar_guardado(self):
        respuesta = self.crear_api().reintentar_guardado()

        self.assertTrue(respuesta["ok"])
        self.assertEqual(respuesta["completadas"], 0)


if __name__ == "__main__":
    unittest.main()
