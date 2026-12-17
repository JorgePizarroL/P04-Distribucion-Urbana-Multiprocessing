import unittest
from pathlib import Path

from src.configuracion import Configuracion
from src.modelos import CasoDistribucion
from src.simulacion import Simulacion
from src.secuencial import EjecucionSecuencial
from src.resultados import Resultados


RUTA_JSON = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "caso_distribucion.json"
)


class TestResultados(unittest.TestCase):

    def setUp(self):

        configuracion = Configuracion(RUTA_JSON)

        self.caso = CasoDistribucion(configuracion)
        self.simulacion = Simulacion(self.caso)
        self.resultados = Resultados(self.caso)

    def generar_jornada_controlada(self, viaje):

        self.caso.probabilidad_incidente = 0

        self.caso.descarga_min_minutos = 20
        self.caso.descarga_max_minutos = 20

        for ruta in self.caso.rutas:
            for parada in ruta.paradas:

                parada.viaje_min_minutos = viaje
                parada.viaje_max_minutos = viaje

        return self.simulacion.simular_jornada(0)

    def test_sin_datos(self):

        self.assertEqual(self.resultados.dias_completados, 0)
        self.assertEqual(self.resultados.total_entregas(), 0)
        self.assertIsNone(self.resultados.obtener_indicadores())

    def test_agregar_jornada(self):

        jornada = self.simulacion.simular_jornada(0)

        self.resultados.agregar_jornada(jornada)

        self.assertEqual(self.resultados.dias_completados, 1)
        self.assertEqual(self.resultados.total_entregas(), 12)

        self.assertEqual(
            self.resultados.costo_total,
            jornada["costo"]
        )

    def test_jornada_puntual(self):

        jornada = self.generar_jornada_controlada(20)

        self.resultados.agregar_jornada(jornada)

        indicadores = self.resultados.obtener_indicadores()

        self.assertEqual(
            indicadores["porcentaje_entregas_puntuales"], 100
        )

        self.assertEqual(
            indicadores["porcentaje_jornadas_puntuales"], 100
        )

        self.assertEqual(indicadores["retraso_promedio"], 0)
        self.assertEqual(indicadores["costo_promedio"], 120)
        self.assertTrue(indicadores["cumple_meta"])

    def test_jornada_tardia(self):

        jornada = self.generar_jornada_controlada(21)

        self.resultados.agregar_jornada(jornada)

        indicadores = self.resultados.obtener_indicadores()

        self.assertEqual(indicadores["entregas_puntuales"], 10)
        self.assertEqual(indicadores["entregas_tardias"], 2)

        self.assertAlmostEqual(
            indicadores["porcentaje_entregas_puntuales"],
            83.3333333333
        )

        self.assertEqual(
            indicadores["porcentaje_jornadas_puntuales"], 0
        )

        self.assertEqual(indicadores["retraso_promedio"], 1)
        self.assertEqual(indicadores["costo_promedio"], 150)
        self.assertFalse(indicadores["cumple_meta"])

    def test_resultados_por_ruta(self):

        jornada = self.generar_jornada_controlada(21)

        self.resultados.agregar_jornada(jornada)

        indicadores = self.resultados.obtener_indicadores()

        for vehiculo in ["V1", "V2"]:

            ruta = indicadores["rutas"][vehiculo]

            self.assertEqual(ruta["entregas_tardias"], 1)

            self.assertAlmostEqual(
                ruta["porcentaje_puntuales"],
                83.3333333333
            )

    def test_acumulacion_varias_jornadas(self):

        jornada1 = self.generar_jornada_controlada(20)
        jornada2 = self.generar_jornada_controlada(21)

        jornada2["dia_id"] = 1

        self.resultados.agregar_jornada(jornada1)
        self.resultados.agregar_jornada(jornada2)

        indicadores = self.resultados.obtener_indicadores()

        self.assertEqual(indicadores["dias_completados"], 2)
        self.assertEqual(indicadores["total_entregas"], 24)
        self.assertEqual(indicadores["entregas_puntuales"], 22)
        self.assertEqual(indicadores["entregas_tardias"], 2)

        self.assertEqual(
            indicadores["porcentaje_jornadas_puntuales"], 50
        )

        self.assertEqual(indicadores["retraso_promedio"], 0.5)
        self.assertEqual(indicadores["costo_promedio"], 135)

    def test_combinar_acumulados(self):

        parcial1 = Resultados(self.caso)
        parcial2 = Resultados(self.caso)

        for dia_id in range(10):

            jornada = self.simulacion.simular_jornada(dia_id)

            self.resultados.agregar_jornada(jornada)

            if dia_id < 5:
                parcial1.agregar_jornada(jornada)
            else:
                parcial2.agregar_jornada(jornada)

        combinado = Resultados(self.caso)

        combinado.combinar_acumulados(
            parcial1.obtener_acumulados()
        )

        combinado.combinar_acumulados(
            parcial2.obtener_acumulados()
        )

        self.assertEqual(
            self.resultados.obtener_acumulados(),
            combinado.obtener_acumulados()
        )

    def test_integracion_secuencial(self):

        self.caso.dias = 23

        secuencial = EjecucionSecuencial(self.caso)

        for jornada in secuencial.ejecutar():
            self.resultados.agregar_jornada(jornada)

        self.assertEqual(self.resultados.dias_completados, 23)
        self.assertEqual(self.resultados.total_entregas(), 276)


if __name__ == "__main__":
    unittest.main()
