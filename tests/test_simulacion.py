
import unittest
from pathlib import Path

from src.configuracion import Configuracion
from src.modelos import CasoDistribucion
from src.simulacion import Simulacion
from src.secuencial import EjecucionSecuencial


RUTA_JSON = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "caso_distribucion.json"
)


class TestSimulacion(unittest.TestCase):

    def setUp(self):
        configuracion = Configuracion(RUTA_JSON)
        self.caso = CasoDistribucion(configuracion)
        self.simulacion = Simulacion(self.caso)

    def test_total_entregas(self):
        resultado = self.simulacion.simular_jornada(0)

        total = resultado["puntuales"] + resultado["tardias"]

        self.assertEqual(total, 12)

    def test_reproducibilidad(self):
        resultado1 = self.simulacion.simular_jornada(0)
        resultado2 = self.simulacion.simular_jornada(0)

        self.assertEqual(resultado1, resultado2)

    def test_costo_diario(self):
        resultado = self.simulacion.simular_jornada(0)

        costo_esperado = (
            self.caso.costo_base_diario()
            + resultado["tardias"]
            * self.caso.penalizacion_entrega_tardia_usd
        )

        self.assertEqual(resultado["costo"], costo_esperado)

    def test_resultados_rutas(self):
        resultado = self.simulacion.simular_jornada(0)

        self.assertEqual(len(resultado["rutas"]), 2)

        for ruta in resultado["rutas"]:
            total = ruta["puntuales"] + ruta["tardias"]

            self.assertEqual(total, 6)

    def test_probabilidad_cero_y_uno(self):

        self.caso.probabilidad_incidente = 0
        resultado_sin = self.simulacion.simular_jornada(0)

        self.caso.probabilidad_incidente = 1
        resultado_con = self.simulacion.simular_jornada(0)

        for ruta_sin, ruta_con in zip(
            resultado_sin["rutas"],
            resultado_con["rutas"]
        ):
            demora_esperada = (
                6 * self.caso.demora_incidente_minutos
            )

            self.assertEqual(
                ruta_con["hora_fin"] - ruta_sin["hora_fin"],
                demora_esperada
            )

    def test_entrega_hora_limite(self):

        self.caso.probabilidad_incidente = 0
        self.caso.descarga_min_minutos = 20
        self.caso.descarga_max_minutos = 20

        for ruta in self.caso.rutas:
            for parada in ruta.paradas:
                parada.viaje_min_minutos = 20
                parada.viaje_max_minutos = 20

        resultado = self.simulacion.simular_jornada(0)

        self.assertEqual(resultado["puntuales"], 12)
        self.assertEqual(resultado["tardias"], 0)
        self.assertEqual(resultado["retraso_total"], 0)
        self.assertEqual(resultado["costo"], 120)
        self.assertTrue(resultado["jornada_puntual"])

        for ruta in resultado["rutas"]:
            self.assertEqual(ruta["hora_fin"], 720)

    def test_entrega_tardia(self):

        self.caso.probabilidad_incidente = 0
        self.caso.descarga_min_minutos = 20
        self.caso.descarga_max_minutos = 20

        for ruta in self.caso.rutas:
            for parada in ruta.paradas:
                parada.viaje_min_minutos = 21
                parada.viaje_max_minutos = 21

        resultado = self.simulacion.simular_jornada(0)

        self.assertEqual(resultado["puntuales"], 10)
        self.assertEqual(resultado["tardias"], 2)
        self.assertEqual(resultado["retraso_total"], 12)
        self.assertEqual(resultado["costo"], 150)
        self.assertFalse(resultado["jornada_puntual"])

        for ruta in resultado["rutas"]:
            self.assertEqual(ruta["hora_fin"], 726)

    def test_ejecucion_secuencial(self):

        self.caso.dias = 23
        secuencial = EjecucionSecuencial(self.caso)

        resultados = list(secuencial.ejecutar())

        self.assertEqual(len(resultados), 23)

        entregas = 0
        identificadores = []

        for resultado in resultados:
            entregas += (
                resultado["puntuales"]
                + resultado["tardias"]
            )

            identificadores.append(resultado["dia_id"])

        self.assertEqual(entregas, 276)
        self.assertEqual(identificadores, list(range(23)))


if __name__ == "__main__":
    unittest.main()
