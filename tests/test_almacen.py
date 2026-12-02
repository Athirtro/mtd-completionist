"""Pruebas de lectura, guardado y recuperación del archivo JSON."""

import json
import tempfile
import unittest
from pathlib import Path

from almacen import Almacen


class TestAlmacen(unittest.TestCase):
    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.addCleanup(self.carpeta.cleanup)
        self.ruta = Path(self.carpeta.name) / "progreso.json"

    def test_crea_el_archivo_en_la_primera_ejecucion(self):
        completadas, avisos = Almacen(self.ruta).cargar()

        self.assertEqual(completadas, set())
        self.assertEqual(avisos, [])
        self.assertTrue(self.ruta.exists())

        datos = json.loads(self.ruta.read_text(encoding="utf-8"))
        self.assertIn("_formato", datos)
        self.assertEqual(datos["completadas"], [])
        self.assertEqual(list(self.ruta.parent.glob("*.tmp")), [])

    def test_guarda_y_carga_entre_instancias(self):
        claves = {
            "Shana|Revolver|Bosque|0",
            "Hina|Escopeta|Templo|15",
        }

        guardado, error = Almacen(self.ruta).guardar(claves)
        self.assertTrue(guardado)
        self.assertIsNone(error)

        # Una instancia nueva simula volver a abrir la aplicación.
        completadas, avisos = Almacen(self.ruta).cargar()
        self.assertEqual(completadas, claves)
        self.assertEqual(avisos, [])

    def test_desmarcar_tambien_persiste(self):
        almacen = Almacen(self.ruta)
        almacen.guardar({"Shana|Revolver|Bosque|0"})
        almacen.guardar(set())

        completadas, avisos = Almacen(self.ruta).cargar()
        self.assertEqual(completadas, set())
        self.assertEqual(avisos, [])

    def test_el_archivo_tiene_claves_ordenadas(self):
        Almacen(self.ruta).guardar(
            {
                "Raven|Pistola de riego|Huerto de calabazas|15",
                "Shana|Revolver|Bosque|0",
            }
        )

        datos = json.loads(self.ruta.read_text(encoding="utf-8"))
        self.assertEqual(datos["completadas"], sorted(datos["completadas"]))

    def test_json_danado_se_respalda_y_no_rompe_la_app(self):
        contenido_original = "{esto no es JSON válido"
        self.ruta.write_text(contenido_original, encoding="utf-8")

        completadas, avisos = Almacen(self.ruta).cargar()

        self.assertEqual(completadas, set())
        self.assertEqual(len(avisos), 1)
        self.assertEqual(avisos[0]["tipo"], "error")
        self.assertIn("dañado", avisos[0]["mensaje"])

        respaldos = list(self.ruta.parent.glob("progreso.json.dañado-*"))
        self.assertEqual(len(respaldos), 1)
        self.assertEqual(
            respaldos[0].read_text(encoding="utf-8"), contenido_original
        )

        # Debe quedar un archivo nuevo y válido para seguir usando la app.
        datos = json.loads(self.ruta.read_text(encoding="utf-8"))
        self.assertEqual(datos["completadas"], [])

    def test_estructura_invalida_se_respalda(self):
        for contenido in (
            '{"completadas": "no es una lista"}',
            '{"completadas": [1, 2, 3]}',
            '["no", "es", "un", "objeto"]',
        ):
            with self.subTest(contenido=contenido):
                self.ruta.write_text(contenido, encoding="utf-8")

                completadas, avisos = Almacen(self.ruta).cargar()

                self.assertEqual(completadas, set())
                self.assertTrue(avisos)
                self.assertEqual(avisos[0]["tipo"], "error")

                respaldos = list(self.ruta.parent.glob("progreso.json.dañado-*"))
                self.assertTrue(respaldos)

                # Limpiamos para la siguiente variante del subTest.
                for respaldo in respaldos:
                    respaldo.unlink()

    def test_archivo_inexistente_se_crea_al_cargar(self):
        Almacen(self.ruta).guardar({"Hina|Escopeta|Templo|15"})

        self.ruta.unlink()
        completadas, _avisos = Almacen(self.ruta).cargar()

        self.assertEqual(completadas, set())
        self.assertTrue(self.ruta.exists())


if __name__ == "__main__":
    unittest.main()
