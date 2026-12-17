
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
