
import unittest
from pathlib import Path

from src.configuracion import Configuracion


RUTA_JSON = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "caso_distribucion.json"
)


class TestConfiguracion(unittest.TestCase):

    def setUp(self):
        self.configuracion = Configuracion(RUTA_JSON)

    def test_cargar_json(self):
        datos = self.configuracion.obtener_datos()

        self.assertEqual(datos["dias"], 10000)
        self.assertEqual(datos["semilla_base"], 2026)
        self.assertEqual(datos["trabajadores"], 2)
        self.assertEqual(datos["tamano_lote"], 100)

    def test_cantidad_rutas(self):
        datos = self.configuracion.obtener_datos()

        self.assertEqual(len(datos["rutas"]), 2)

        for ruta in datos["rutas"]:
            self.assertEqual(len(ruta["paradas"]), 6)

    def test_convertir_horarios(self):
        self.assertEqual(
            self.configuracion.convertir_minutos("08:00"), 480
        )

        self.assertEqual(
            self.configuracion.convertir_minutos("12:00"), 720
        )

    def test_dias_invalidos(self):
        self.configuracion.datos["dias"] = 0

        with self.assertRaises(ValueError):
            self.configuracion.validar()

    def test_probabilidad_invalida(self):
        self.configuracion.datos["probabilidad_incidente"] = 1.5

        with self.assertRaises(ValueError):
            self.configuracion.validar()

    def test_archivo_inexistente(self):
        with self.assertRaises(ValueError):
            Configuracion("archivo_inexistente.json")


if __name__ == "__main__":
    unittest.main()
