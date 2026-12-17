
import multiprocessing
import os

from queue import Empty, Full

from src.simulacion import Simulacion
from src.resultados import Resultados


def trabajador(caso, cola_tareas, cola_resultados, evento_cancelar):

    pid = os.getpid()

    try:

        simulacion = Simulacion(caso)

        while not evento_cancelar.is_set():

            try:
                tarea = cola_tareas.get(timeout=0.1)

            except Empty:
                continue

            # Mensaje centinela
            if tarea is None:
                break

            lote_id, inicio, fin = tarea

            acumulador = Resultados(caso)

            for dia_id in range(inicio, fin):

                if evento_cancelar.is_set():
                    break

                jornada = simulacion.simular_jornada(dia_id)

                acumulador.agregar_jornada(jornada)

            cola_resultados.put({
                "tipo": "resultado",
                "pid": pid,
                "lote_id": lote_id,
                "datos": acumulador.obtener_acumulados()
            })

    except Exception as error:

        cola_resultados.put({
            "tipo": "error",
            "pid": pid,
            "mensaje": str(error)
        })

        evento_cancelar.set()

        raise

    finally:

        cola_resultados.put({
            "tipo": "salida",
            "pid": pid
        })


def generar_lotes(dias, tamano_lote):

    lotes = []

    lote_id = 0

    for inicio in range(0, dias, tamano_lote):

        fin = min(inicio + tamano_lote, dias)

        lotes.append((lote_id, inicio, fin))

        lote_id += 1

    return lotes


class EjecucionParalela:

    def __init__(self, caso):

        self.caso = caso

        self.contexto = multiprocessing.get_context("spawn")

        self.cola_tareas = self.contexto.Queue(
            maxsize=caso.trabajadores * 2
        )

        self.cola_resultados = self.contexto.Queue()

        self.evento_cancelar = self.contexto.Event()

        self.procesos = []

        self.lotes = generar_lotes(
            caso.dias,
            caso.tamano_lote
        )

        self.siguiente_lote = 0
        self.centinelas_enviados = 0

    def iniciar(self):

        for numero in range(self.caso.trabajadores):

            proceso = self.contexto.Process(
                target=trabajador,
                args=(
                    self.caso,
                    self.cola_tareas,
                    self.cola_resultados,
                    self.evento_cancelar
                ),
                name=f"Trabajador-{numero + 1}"
            )

            proceso.start()

            self.procesos.append(proceso)

    def despachar_tareas(self):

        if self.evento_cancelar.is_set():
            return

        while self.siguiente_lote < len(self.lotes):

            lote = self.lotes[self.siguiente_lote]

            try:

                self.cola_tareas.put_nowait(lote)

                self.siguiente_lote += 1

            except Full:
                return

        while self.centinelas_enviados < len(self.procesos):

            try:

                self.cola_tareas.put_nowait(None)

                self.centinelas_enviados += 1

            except Full:
                return

    def obtener_pids(self):

        pids = []

        for proceso in self.procesos:
            pids.append(proceso.pid)

        return pids

    def cancelar(self):

        self.evento_cancelar.set()
