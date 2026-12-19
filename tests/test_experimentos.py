import csv
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from src.configuracion import Configuracion
from src.modelos import CasoDistribucion
from src.secuencial import EjecucionSecuencial
from src.resultados import Resultados
from src.experimentos import RegistroExperimentos


RUTA_JSON = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "caso_distribucion.json"
)


class TestExperimentos(unittest.TestCase):

    def setUp(self):

        self.directorio = TemporaryDirectory()

        self.addCleanup(self.directorio.cleanup)

        self.ruta = (
            Path(self.directorio.name)
            / "experimentos.csv"
        )

        self.registro = RegistroExperimentos(self.ruta)

        configuracion = Configuracion(RUTA_JSON)

        self.caso = CasoDistribucion(configuracion)

        self.caso.dias = 23

        self.caso.tamano_lote = 10

        self.resultados = Resultados(self.caso)

    def generar_resultados(self):

        secuencial = EjecucionSecuencial(self.caso)

        for jornada in secuencial.ejecutar():

            self.resultados.agregar_jornada(jornada)

    def registrar_ejecucion(
        self,
        repeticion=1,
        estado="completada"
    ):

        self.registro.registrar(
            dias=23,
            modo="secuencial",
            trabajadores=1,
            lote=10,
            semilla=2026,
            probabilidad=0.10,
            demora=20,
            repeticion=repeticion,
            tiempo=0.5,
            estado=estado,
            resultados=self.resultados
        )

    def leer_csv(self):

        with self.ruta.open(
            encoding="utf-8",
            newline=""
        ) as archivo:

            return list(csv.DictReader(archivo))

    def test_creacion_csv(self):

        self.generar_resultados()

        self.registrar_ejecucion()

        self.assertTrue(self.ruta.exists())

    def test_encabezados_csv(self):

        self.generar_resultados()

        self.registrar_ejecucion()

        with self.ruta.open(
            encoding="utf-8",
            newline=""
        ) as archivo:

            lector = csv.DictReader(archivo)

            self.assertEqual(
                lector.fieldnames,
                self.registro.campos
            )

    def test_datos_registrados(self):

        self.generar_resultados()

        self.registrar_ejecucion()

        filas = self.leer_csv()

        self.assertEqual(len(filas), 1)

        fila = filas[0]

        self.assertEqual(
            fila["jornadas_solicitadas"],
            "23"
        )

        self.assertEqual(
            fila["jornadas_completadas"],
            "23"
        )

        self.assertEqual(
            fila["total_entregas"],
            "276"
        )

        self.assertEqual(
            fila["modo"],
            "secuencial"
        )

        self.assertEqual(
            fila["trabajadores"],
            "No aplica"
        )

        self.assertEqual(
            fila["estado"],
            "completada"
        )

    def test_registro_varias_ejecuciones(self):

        self.generar_resultados()

        self.registrar_ejecucion(repeticion=1)

        self.registrar_ejecucion(repeticion=2)

        filas = self.leer_csv()

        self.assertEqual(len(filas), 2)

        self.assertEqual(
            filas[0]["repeticion"],
            "1"
        )

        self.assertEqual(
            filas[1]["repeticion"],
            "2"
        )

    def test_registro_sin_resultados(self):

        self.registrar_ejecucion(
            estado="cancelada"
        )

        filas = self.leer_csv()

        fila = filas[0]

        self.assertEqual(
            fila["jornadas_completadas"],
            "0"
        )

        self.assertEqual(
            fila["cumple_meta"],
            "No evaluada"
        )

        self.assertEqual(
            fila["estado"],
            "cancelada"
        )

        self.assertEqual(
            fila["costo_promedio"],
            ""
        )

    def test_registro_por_rutas(self):

        self.generar_resultados()

        self.registrar_ejecucion()

        fila = self.leer_csv()[0]

        indicadores = (
            self.resultados.obtener_indicadores()
        )

        for vehiculo in ["V1", "V2"]:

            prefijo = vehiculo.lower()

            datos = indicadores["rutas"][vehiculo]

            self.assertAlmostEqual(
                float(
                    fila[f"{prefijo}_porcentaje_puntuales"]
                ),
                datos["porcentaje_puntuales"]
            )

            self.assertEqual(
                int(
                    fila[f"{prefijo}_entregas_tardias"]
                ),
                datos["entregas_tardias"]
            )


if __name__ == "__main__":

    unittest.main()
    