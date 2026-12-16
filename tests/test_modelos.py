import unittest
from pathlib import Path

from src.configuracion import Configuracion
from src.modelos import CasoDistribucion, Ruta, Parada


RUTA_JSON = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "caso_distribucion.json"
)


class TestModelos(unittest.TestCase):

    def setUp(self):
        configuracion = Configuracion(RUTA_JSON)
        self.caso = CasoDistribucion(configuracion)

    def test_cantidad_rutas(self):
        self.assertEqual(len(self.caso.rutas), 2)

    def test_identificadores_vehiculos(self):
        self.assertEqual(self.caso.rutas[0].vehiculo_id, "V1")
        self.assertEqual(self.caso.rutas[1].vehiculo_id, "V2")

    def test_cantidad_paradas(self):
        for ruta in self.caso.rutas:
            self.assertEqual(ruta.cantidad_paradas(), 6)

    def test_total_entregas(self):
        self.assertEqual(self.caso.total_entregas(), 12)

    def test_costo_base_diario(self):
        self.assertEqual(self.caso.costo_base_diario(), 120)

    def test_horarios(self):
        self.assertEqual(self.caso.hora_salida, 480)
        self.assertEqual(self.caso.hora_limite, 720)

    def test_tipos_objetos(self):
        for ruta in self.caso.rutas:
            self.assertIsInstance(ruta, Ruta)

            for parada in ruta.paradas:
                self.assertIsInstance(parada, Parada)

    def test_primera_parada(self):
        parada = self.caso.rutas[0].paradas[0]

        self.assertEqual(parada.cliente_id, "R01")
        self.assertEqual(parada.origen_id, "DEP")
        self.assertEqual(parada.viaje_min_minutos, 15)
        self.assertEqual(parada.viaje_max_minutos, 25)


if __name__ == "__main__":
    unittest.main()
