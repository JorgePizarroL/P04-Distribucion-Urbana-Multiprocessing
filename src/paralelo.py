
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

        self.resultados = Resultados(caso)

        self.lotes_recibidos = set()
        self.trabajadores_finalizados = set()

        self.errores = []
        self.estado = "pendiente"
       

    def iniciar(self):

        if self.estado != "pendiente":
            return

        self.estado = "ejecutando"

        try:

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

        except Exception as error:

            self.registrar_error(
                f"Error al iniciar trabajadores: {error}"
            )

            if not self.procesos:

                self.estado = "fallida"

                self.cerrar_colas()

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

        if self.estado == "ejecutando":

            self.evento_cancelar.set()

    def jornadas_pendientes(self):

        return (
            self.caso.dias
            - self.resultados.dias_completados
        )

    
    def registrar_error(self, mensaje):

        if mensaje not in self.errores:
            self.errores.append(mensaje)
        self.evento_cancelar.set()

    def procesar_mensaje(self, mensaje):

        tipo = mensaje["tipo"]
        pid = mensaje["pid"]

        if pid not in self.obtener_pids():

            self.registrar_error(
                f"Trabajador desconocido: {pid}"
            )

            return

        if tipo == "resultado":

            lote_id = mensaje["lote_id"]

            if lote_id in self.lotes_recibidos:

                self.registrar_error(
                    f"Lote duplicado: {lote_id}"
                )

                return

            if not 0 <= lote_id < self.siguiente_lote:

                self.registrar_error(
                    f"Lote invalido: {lote_id}"
                )

                return

            datos = mensaje["datos"]

            _, inicio, fin = self.lotes[lote_id]

            completados = datos["dias_completados"]

            if not 0 <= completados <= fin - inicio:

                self.registrar_error(
                    f"Cantidad invalida en lote {lote_id}"
                )

                return

            if completados != fin - inicio:

                if not self.evento_cancelar.is_set():

                    self.registrar_error(
                        f"Lote incompleto: {lote_id}"
                    )

                    return

            self.resultados.combinar_acumulados(datos)

            self.lotes_recibidos.add(lote_id)

        elif tipo == "error":

            self.registrar_error(
                f"Error en proceso {pid}: "
                f"{mensaje['mensaje']}"
            )

        elif tipo == "salida":

            self.trabajadores_finalizados.add(pid)

        else:

            self.registrar_error(
                f"Mensaje desconocido: {tipo}"
            )

    def recibir_resultados(self):

        for _ in range(100):

            try:

                mensaje = self.cola_resultados.get_nowait()

            except Empty:
                break

            self.procesar_mensaje(mensaje)

    def verificar_procesos(self):

        for proceso in self.procesos:

            if proceso.exitcode is not None:

                if proceso.exitcode != 0:

                    self.registrar_error(
                        f"Proceso {proceso.pid} finalizo "
                        f"con codigo {proceso.exitcode}"
                    )
                    
    def han_finalizado(self):

        if not self.procesos:
            return False

        for proceso in self.procesos:

            if proceso.is_alive():
                return False

        return True

    def cerrar_colas(self):

        # Descartar tareas pendientes si hubo cancelacion
        if self.evento_cancelar.is_set():

            while True:

                try:

                    self.cola_tareas.get_nowait()

                except Empty:
                    break

            self.cola_tareas.cancel_join_thread()

        self.cola_tareas.close()
        self.cola_tareas.join_thread()

        self.cola_resultados.close()
        self.cola_resultados.join_thread()    

    def finalizar(self):

        if self.estado in (
            "completada",
            "cancelada",
            "fallida"
        ):
            return True

        if not self.han_finalizado():
            return False

        # Recibir los mensajes pendientes
        while True:

            try:

                mensaje = self.cola_resultados.get_nowait()

            except Empty:
                break

            self.procesar_mensaje(mensaje)

        self.verificar_procesos()

        for proceso in self.procesos:

            proceso.join()

            if proceso.pid not in self.trabajadores_finalizados:

                self.registrar_error(
                    f"Proceso {proceso.pid} sin "
                    "confirmacion de salida"
                )

        if self.errores:

            self.estado = "fallida"

        elif self.evento_cancelar.is_set():

            self.estado = "cancelada"

        elif self.lotes_recibidos != set(range(len(self.lotes))):

            self.registrar_error(
                "Existen lotes faltantes"
            )

            self.estado = "fallida"

        elif self.resultados.dias_completados != self.caso.dias:

            self.registrar_error(
                "Cantidad incorrecta de jornadas"
            )

            self.estado = "fallida"

        else:

            self.estado = "completada"

        # Liberar las colas
        self.cerrar_colas()

        return True

    def actualizar(self):

        if self.estado != "ejecutando":
            return

        self.recibir_resultados()

        self.verificar_procesos()

        self.despachar_tareas()

        if self.han_finalizado():

            self.finalizar()
