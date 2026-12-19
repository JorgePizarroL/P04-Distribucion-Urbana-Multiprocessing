import time

import unittest
from unittest.mock import patch
from pathlib import Path

from src.configuracion import Configuracion
from src.modelos import CasoDistribucion

from src.paralelo import generar_lotes
from src.paralelo import EjecucionParalela
from src.secuencial import EjecucionSecuencial
from src.resultados import Resultados


RUTA_JSON = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "caso_distribucion.json"
)


class TestParalelo(unittest.TestCase):

    def test_lotes_exactos(self):

        lotes = generar_lotes(100, 25)

        self.assertEqual(len(lotes), 4)

        self.assertEqual(lotes[0], (0, 0, 25))

        self.assertEqual(lotes[3], (3, 75, 100))

    def test_lote_incompleto(self):

        lotes = generar_lotes(23, 10)

        self.assertEqual(
            lotes,
            [
                (0, 0, 10),
                (1, 10, 20),
                (2, 20, 23)
            ]
        )

    def test_un_solo_lote(self):

        lotes = generar_lotes(5, 100)

        self.assertEqual(lotes, [(0, 0, 5)])

    def test_identificadores_jornadas(self):

        lotes = generar_lotes(23, 10)

        identificadores = []

        for lote_id, inicio, fin in lotes:

            for dia_id in range(inicio, fin):

                identificadores.append(dia_id)

        self.assertEqual(
            identificadores,
            list(range(23))
        )

    def test_contexto_spawn(self):

        configuracion = Configuracion(RUTA_JSON)

        caso = CasoDistribucion(configuracion)

        paralelo = EjecucionParalela(caso)

        try:

            self.assertEqual(
                paralelo.contexto.get_start_method(),
                "spawn"
            )

            self.assertEqual(len(paralelo.procesos), 0)

            self.assertFalse(
                paralelo.evento_cancelar.is_set()
            )

        finally:

            paralelo.cola_tareas.close()
            paralelo.cola_tareas.join_thread()

            paralelo.cola_resultados.close()
            paralelo.cola_resultados.join_thread()



    def crear_caso(self, trabajadores):

        configuracion = Configuracion(RUTA_JSON)

        caso = CasoDistribucion(configuracion)

        caso.dias = 23
        caso.tamano_lote = 10
        caso.trabajadores = trabajadores

        return caso

    def ejecutar_secuencial(self, caso):

        resultados = Resultados(caso)

        secuencial = EjecucionSecuencial(caso)

        for jornada in secuencial.ejecutar():

            resultados.agregar_jornada(jornada)

        return resultados

    def ejecutar_paralelo(self, caso):

        paralelo = EjecucionParalela(caso)

        try:

            paralelo.iniciar()

            limite = time.perf_counter() + 30

            while paralelo.estado == "ejecutando":

                paralelo.actualizar()

                if time.perf_counter() > limite:

                    self.fail(
                        "Tiempo de espera agotado"
                    )

                # Espera de consulta de la prueba
                time.sleep(0.01)

            self.assertEqual(
                paralelo.estado,
                "completada",
                str(paralelo.errores)
            )

            return paralelo

        finally:

            if paralelo.estado == "ejecutando":

                paralelo.cancelar()

                limite = time.perf_counter() + 5

                while paralelo.estado == "ejecutando":

                    paralelo.actualizar()

                    if time.perf_counter() > limite:

                        # Limpieza de emergencia de la prueba
                        for proceso in paralelo.procesos:

                            if proceso.is_alive():
                                proceso.terminate()

                        for proceso in paralelo.procesos:
                            proceso.join(timeout=2)

                        paralelo.cola_tareas.cancel_join_thread()
                        paralelo.cola_tareas.close()
                        paralelo.cola_resultados.close()

                        break

                    time.sleep(0.01)

    def comparar_resultados(self, trabajadores):

        caso = self.crear_caso(trabajadores)

        secuencial = self.ejecutar_secuencial(caso)

        paralelo = self.ejecutar_paralelo(caso)

        self.assertEqual(
            secuencial.obtener_acumulados(),
            paralelo.resultados.obtener_acumulados()
        )

        indicadores_sec = secuencial.obtener_indicadores()

        indicadores_par = (
            paralelo.resultados.obtener_indicadores()
        )

        campos = [
            "porcentaje_entregas_puntuales",
            "porcentaje_jornadas_puntuales",
            "retraso_promedio",
            "costo_promedio"
        ]

        for campo in campos:

            self.assertAlmostEqual(
                indicadores_sec[campo],
                indicadores_par[campo],
                delta=0.000000001
            )

        self.assertEqual(
            indicadores_sec["cumple_meta"],
            indicadores_par["cumple_meta"]
        )

        return paralelo

    def test_equivalencia_un_trabajador(self):

        self.comparar_resultados(1)

    def test_equivalencia_dos_trabajadores(self):

        self.comparar_resultados(2)

    def test_jornadas_y_entregas_paralelas(self):

        caso = self.crear_caso(2)

        paralelo = self.ejecutar_paralelo(caso)

        self.assertEqual(
            paralelo.resultados.dias_completados,
            23
        )

        self.assertEqual(
            paralelo.resultados.total_entregas(),
            276
        )

    def test_lotes_recibidos(self):

        caso = self.crear_caso(2)

        paralelo = self.ejecutar_paralelo(caso)

        self.assertEqual(
            paralelo.lotes_recibidos,
            {0, 1, 2}
        )

    def test_cierre_trabajadores(self):

        caso = self.crear_caso(2)

        paralelo = self.ejecutar_paralelo(caso)

        self.assertEqual(len(paralelo.obtener_pids()), 2)

        self.assertEqual(
            len(set(paralelo.obtener_pids())),
            2
        )

        self.assertEqual(
            paralelo.trabajadores_finalizados,
            set(paralelo.obtener_pids())
        )

        for proceso in paralelo.procesos:

            self.assertFalse(proceso.is_alive())

            self.assertEqual(proceso.exitcode, 0)

    def test_cancelacion_cooperativa(self):

        caso = self.crear_caso(2)

        caso.dias = 100000
        caso.tamano_lote = 100

        paralelo = EjecucionParalela(caso)

        try:

            paralelo.iniciar()

            limite = time.perf_counter() + 30

            # Esperar hasta recibir jornadas completadas
            while paralelo.resultados.dias_completados == 0:

                paralelo.actualizar()

                if paralelo.estado != "ejecutando":
                    self.fail("Finalizacion inesperada")

                if time.perf_counter() > limite:
                    self.fail("Tiempo de espera agotado")

                time.sleep(0.01)

            # Solicitar cancelacion
            paralelo.cancelar()

            lotes_enviados = paralelo.siguiente_lote

            limite = time.perf_counter() + 10

            while paralelo.estado == "ejecutando":

                paralelo.actualizar()

                if time.perf_counter() > limite:
                    self.fail("La cancelacion no finalizo")

                time.sleep(0.01)

            self.assertEqual(
                paralelo.estado,
                "cancelada"
            )

            self.assertEqual(
                paralelo.siguiente_lote,
                lotes_enviados
            )

            completados = paralelo.resultados.dias_completados

            self.assertGreater(completados, 0)

            self.assertLess(completados, caso.dias)

            self.assertEqual(
                paralelo.resultados.total_entregas(),
                completados * 12
            )

            self.assertEqual(
                paralelo.jornadas_pendientes(),
                caso.dias - completados
            )

            for proceso in paralelo.procesos:

                self.assertFalse(proceso.is_alive())

                self.assertEqual(proceso.exitcode, 0)

        finally:

            if paralelo.estado == "ejecutando":

                paralelo.cancelar()

                limite = time.perf_counter() + 5

                while paralelo.estado == "ejecutando":

                    paralelo.actualizar()

                    if time.perf_counter() > limite:

                        # Limpieza de emergencia de la prueba
                        for proceso in paralelo.procesos:

                            if proceso.is_alive():
                                proceso.terminate()

                        for proceso in paralelo.procesos:
                            proceso.join(timeout=2)

                        paralelo.cola_tareas.cancel_join_thread()
                        paralelo.cola_tareas.close()
                        paralelo.cola_resultados.close()

                        break

                    time.sleep(0.01)

    def test_cancelar_ejecucion_completada(self):

        caso = self.crear_caso(2)

        paralelo = self.ejecutar_paralelo(caso)

        paralelo.cancelar()

        self.assertEqual(
            paralelo.estado,
            "completada"
        )

        self.assertFalse(
            paralelo.evento_cancelar.is_set()
        )

        self.assertEqual(
            paralelo.jornadas_pendientes(),
            0
        )

    def test_registro_error(self):

        caso = self.crear_caso(2)

        paralelo = EjecucionParalela(caso)

        try:

            paralelo.registrar_error("Error de prueba")

            self.assertTrue(
                paralelo.evento_cancelar.is_set()
            )

            self.assertEqual(
                paralelo.errores,
                ["Error de prueba"]
            )

        finally:

            paralelo.cola_tareas.close()
            paralelo.cola_tareas.join_thread()

            paralelo.cola_resultados.close()
            paralelo.cola_resultados.join_thread()

    def test_error_no_duplicado(self):

        caso = self.crear_caso(2)

        paralelo = EjecucionParalela(caso)

        try:

            paralelo.registrar_error("Error de prueba")

            paralelo.registrar_error("Error de prueba")

            self.assertEqual(
                len(paralelo.errores),
                1
            )

        finally:

            paralelo.cola_tareas.close()
            paralelo.cola_tareas.join_thread()

            paralelo.cola_resultados.close()
            paralelo.cola_resultados.join_thread()


    def test_fallo_trabajador(self):

        caso = self.crear_caso(2)

        paralelo = EjecucionParalela(caso)

        # Provocar un error dentro de los trabajadores
        caso.rutas = None

        try:

            paralelo.iniciar()

            limite = time.perf_counter() + 30

            while paralelo.estado == "ejecutando":

                paralelo.actualizar()

                if time.perf_counter() > limite:
                    self.fail("El fallo no fue controlado")

                time.sleep(0.01)

            self.assertEqual(
                paralelo.estado,
                "fallida"
            )

            self.assertGreater(
                len(paralelo.errores),
                0
            )

            self.assertTrue(
                paralelo.evento_cancelar.is_set()
            )

            for proceso in paralelo.procesos:

                self.assertFalse(proceso.is_alive())

            self.assertTrue(
                any(
                    proceso.exitcode != 0
                    for proceso in paralelo.procesos
                )
            )

        finally:

            if paralelo.estado == "ejecutando":

                paralelo.cancelar()

                limite = time.perf_counter() + 5

                while paralelo.estado == "ejecutando":

                    paralelo.actualizar()

                    if time.perf_counter() > limite:

                        for proceso in paralelo.procesos:

                            if proceso.is_alive():
                                proceso.terminate()

                        for proceso in paralelo.procesos:
                            proceso.join(timeout=2)

                        paralelo.cola_tareas.cancel_join_thread()
                        paralelo.cola_tareas.close()
                        paralelo.cola_resultados.close()

                        break

                    time.sleep(0.01)

    def test_error_inicio_procesos(self):

        caso = self.crear_caso(2)

        paralelo = EjecucionParalela(caso)

        with patch.object(
            paralelo.contexto,
            "Process",
            side_effect=RuntimeError("Error de inicio")
        ):

            paralelo.iniciar()

        self.assertEqual(
            paralelo.estado,
            "fallida"
        )

        self.assertEqual(
            len(paralelo.procesos),
            0
        )

        self.assertTrue(
            paralelo.evento_cancelar.is_set()
        )

        self.assertGreater(
            len(paralelo.errores),
            0
        )

    def test_cancelacion_inmediata(self):

        caso = self.crear_caso(2)

        ejecucion = EjecucionParalela(caso)

        ejecucion.iniciar()

        ejecucion.cancelar()

        limite = time.perf_counter() + 10

        while ejecucion.estado == "ejecutando":

            ejecucion.actualizar()

            if time.perf_counter() > limite:
                self.fail("La cancelacion no finalizo")

            time.sleep(0.01)

        self.assertEqual(
            ejecucion.estado,
            "cancelada"
        )

        self.assertEqual(
            ejecucion.resultados.dias_completados,
            0
        )

        self.assertEqual(
            ejecucion.siguiente_lote,
            0
        )

        self.assertEqual(
            ejecucion.jornadas_pendientes(),
            caso.dias
        )

        for proceso in ejecucion.procesos:

            self.assertFalse(proceso.is_alive())

            self.assertEqual(proceso.exitcode, 0)

    def test_cancelacion_tareas_pendientes(self):

        caso = self.crear_caso(2)

        caso.dias = 100000

        caso.tamano_lote = 100

        ejecucion = EjecucionParalela(caso)

        ejecucion.iniciar()

        ejecucion.despachar_tareas()

        lotes_enviados = ejecucion.siguiente_lote

        ejecucion.cancelar()

        limite = time.perf_counter() + 10

        while ejecucion.estado == "ejecutando":

            ejecucion.actualizar()

            if time.perf_counter() > limite:
                self.fail("No se liberaron los recursos")

            time.sleep(0.01)

        self.assertGreater(lotes_enviados, 0)

        self.assertEqual(
            ejecucion.estado,
            "cancelada"
        )

        self.assertEqual(
            ejecucion.siguiente_lote,
            lotes_enviados
        )

        self.assertLess(
            ejecucion.resultados.dias_completados,
            caso.dias
        )

        self.assertEqual(
            ejecucion.resultados.total_entregas(),
            ejecucion.resultados.dias_completados * 12
        )

        for proceso in ejecucion.procesos:

            self.assertFalse(proceso.is_alive())

            self.assertEqual(proceso.exitcode, 0)

        with self.assertRaises(ValueError):

            ejecucion.cola_tareas.put_nowait(None)

        with self.assertRaises(ValueError):

            ejecucion.cola_resultados.get_nowait()

    def test_reinicio_durante_ejecucion(self):

        caso = self.crear_caso(2)

        ejecucion = EjecucionParalela(caso)

        ejecucion.iniciar()

        pids_originales = ejecucion.obtener_pids()

        ejecucion.iniciar()

        pids_actuales = ejecucion.obtener_pids()

        ejecucion.cancelar()

        limite = time.perf_counter() + 10

        while ejecucion.estado == "ejecutando":

            ejecucion.actualizar()

            if time.perf_counter() > limite:
                self.fail("Los trabajadores no finalizaron")

            time.sleep(0.01)

        self.assertEqual(
            pids_originales,
            pids_actuales
        )

        self.assertEqual(
            len(ejecucion.procesos),
            2
        )

        for proceso in ejecucion.procesos:

            self.assertFalse(proceso.is_alive())

    def test_reinicio_despues_de_finalizar(self):

        caso = self.crear_caso(2)

        ejecucion = EjecucionParalela(caso)

        ejecucion.iniciar()

        limite = time.perf_counter() + 10

        while ejecucion.estado == "ejecutando":

            ejecucion.actualizar()

            if time.perf_counter() > limite:
                self.fail("La ejecucion no finalizo")

            time.sleep(0.01)

        self.assertEqual(
            ejecucion.estado,
            "completada"
        )

        pids_originales = ejecucion.obtener_pids()

        ejecucion.iniciar()

        self.assertEqual(
            ejecucion.estado,
            "completada"
        )

        self.assertEqual(
            ejecucion.obtener_pids(),
            pids_originales
        )

        self.assertEqual(
            ejecucion.resultados.dias_completados,
            caso.dias
        )

        for proceso in ejecucion.procesos:

            self.assertFalse(proceso.is_alive())

    def test_finalizacion_repetida(self):

        caso = self.crear_caso(2)

        ejecucion = EjecucionParalela(caso)

        ejecucion.iniciar()

        limite = time.perf_counter() + 10

        while ejecucion.estado == "ejecutando":

            ejecucion.actualizar()

            if time.perf_counter() > limite:
                self.fail("La ejecucion no finalizo")

            time.sleep(0.01)

        self.assertEqual(
            ejecucion.estado,
            "completada"
        )

        acumulados = (
            ejecucion.resultados.obtener_acumulados()
        )

        self.assertTrue(ejecucion.finalizar())

        self.assertTrue(ejecucion.finalizar())

        self.assertEqual(
            ejecucion.resultados.obtener_acumulados(),
            acumulados
        )

        self.assertEqual(
            ejecucion.estado,
            "completada"
        )

    def test_salida_inesperada_trabajador(self):

        caso = self.crear_caso(2)

        ejecucion = EjecucionParalela(caso)

        ejecucion.iniciar()

        try:

            # Provocar una salida inesperada
            proceso = ejecucion.procesos[0]

            proceso.terminate()

            proceso.join(timeout=5)

            limite = time.perf_counter() + 10

            while ejecucion.estado == "ejecutando":

                ejecucion.actualizar()

                if time.perf_counter() > limite:
                    self.fail("La salida inesperada no fue controlada")

                time.sleep(0.01)

            self.assertEqual(
                ejecucion.estado,
                "fallida"
            )

            self.assertTrue(
                ejecucion.evento_cancelar.is_set()
            )

            self.assertGreater(
                len(ejecucion.errores),
                0
            )

            for proceso in ejecucion.procesos:

                self.assertFalse(proceso.is_alive())

        finally:

            if ejecucion.estado == "ejecutando":

                ejecucion.cancelar()

                limite = time.perf_counter() + 5

                while ejecucion.estado == "ejecutando":

                    ejecucion.actualizar()

                    if time.perf_counter() > limite:
                        break

                    time.sleep(0.01)

if __name__ == "__main__":
    unittest.main()
