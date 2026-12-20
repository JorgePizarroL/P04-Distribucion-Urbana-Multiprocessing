import tkinter as tk

from tkinter import ttk, messagebox
from pathlib import Path
from time import perf_counter

from src.configuracion import Configuracion
from src.modelos import CasoDistribucion
from src.secuencial import EjecucionSecuencial
from src.paralelo import EjecucionParalela
from src.resultados import Resultados


RUTA_JSON = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "caso_distribucion.json"
)


class Interfaz:

    def __init__(self, ventana):

        self.ventana = ventana

        self.ventana.title(
            "P04 - Simulacion de Distribucion Urbana"
        )

        self.ventana.geometry("850x700")

        self.ventana.minsize(750, 600)

        self.dias = tk.StringVar(value="10000")
        self.semilla = tk.StringVar(value="2026")
        self.trabajadores = tk.StringVar(value="2")
        self.lote = tk.StringVar(value="100")
        self.probabilidad = tk.StringVar(value="0.10")
        self.demora = tk.StringVar(value="20")

        self.estado = tk.StringVar(value="Pendiente")

        self.progreso = tk.DoubleVar(value=0)

        self.caso = None
        self.ejecucion = None
        self.resultados = None
        self.generador = None
        self.modo = None
        self.ejecutando = False
        self.cancelacion = False
        self.inicio = 0
        self.cerrando = False
        self.historial = {}
        self.parametros = None

        self.crear_interfaz()

        self.boton_secuencial.config(
            command=self.iniciar_secuencial
        )

        self.boton_paralelo.config(
            command=self.iniciar_paralelo
        )

        self.boton_cancelar.config(
            command=self.cancelar
        )

        self.ventana.protocol(
            "WM_DELETE_WINDOW",
            self.cerrar_ventana
        )

    def crear_interfaz(self):

        titulo = ttk.Label(
            self.ventana,
            text="Simulacion de Distribucion Urbana",
            font=("Arial", 18, "bold")
        )

        titulo.pack(pady=15)

        configuracion = ttk.LabelFrame(
            self.ventana,
            text="Configuracion de la simulacion",
            padding=15
        )

        configuracion.pack(
            fill="x",
            padx=20,
            pady=5
        )

        campos = [
            ("Numero de jornadas", self.dias),
            ("Semilla base", self.semilla),
            ("Trabajadores", self.trabajadores),
            ("Tamano del lote", self.lote),
            ("Probabilidad de incidente", self.probabilidad),
            ("Demora por incidente (min)", self.demora)
        ]

        self.entradas = []

        for fila, (nombre, variable) in enumerate(campos):

            ttk.Label(
                configuracion,
                text=nombre
            ).grid(
                row=fila,
                column=0,
                sticky="w",
                padx=10,
                pady=4
            )

            entrada = ttk.Entry(
                configuracion,
                textvariable=variable,
                width=25
            )

            entrada.grid(
                row=fila,
                column=1,
                padx=10,
                pady=4
            )

            self.entradas.append(entrada)

        botones = ttk.Frame(self.ventana)

        botones.pack(pady=15)

        self.boton_secuencial = ttk.Button(
            botones,
            text="Ejecutar secuencial"
        )

        self.boton_secuencial.grid(
            row=0,
            column=0,
            padx=5
        )

        self.boton_paralelo = ttk.Button(
            botones,
            text="Ejecutar paralelo"
        )

        self.boton_paralelo.grid(
            row=0,
            column=1,
            padx=5
        )

        self.boton_cancelar = ttk.Button(
            botones,
            text="Cancelar",
            state="disabled"
        )

        self.boton_cancelar.grid(
            row=0,
            column=2,
            padx=5
        )

        self.barra = ttk.Progressbar(
            self.ventana,
            variable=self.progreso,
            maximum=100
        )

        self.barra.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ttk.Label(
            self.ventana,
            textvariable=self.estado
        ).pack(pady=5)

        panel = ttk.LabelFrame(
            self.ventana,
            text="Resultados",
            padding=10
        )

        panel.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.texto_resultados = tk.Text(
            panel,
            height=12,
            state="disabled"
        )

        desplazamiento = ttk.Scrollbar(
            panel,
            orient="vertical",
            command=self.texto_resultados.yview
        )

        desplazamiento.pack(
            side="right",
            fill="y"
        )

        self.texto_resultados.config(
            yscrollcommand=desplazamiento.set
        )

        self.texto_resultados.pack(
            side="left",
            fill="both",
            expand=True
        )

    def leer_entero(self, variable, nombre):

        texto = variable.get().strip()

        try:
            return int(texto)

        except ValueError:
            raise ValueError(
                f"{nombre} debe ser un numero entero"
            )

    def leer_decimal(self, variable, nombre):

        texto = variable.get().strip().replace(",", ".")

        try:
            return float(texto)

        except ValueError:
            raise ValueError(
                f"{nombre} debe ser un numero, por ejemplo 0.10"
            )

    def validar_campos(self, modo):

        dias = self.leer_entero(self.dias, "Las jornadas")

        semilla = self.leer_entero(self.semilla, "La semilla")

        lote = self.leer_entero(self.lote, "El lote")

        probabilidad = self.leer_decimal(
            self.probabilidad,
            "La probabilidad"
        )

        demora = self.leer_entero(self.demora, "La demora")

        trabajadores = 1

        if modo == "paralelo":

            trabajadores = self.leer_entero(
                self.trabajadores,
                "Los trabajadores"
            )

        if dias < 1:
            raise ValueError("Las jornadas deben ser mayores a cero")

        if semilla < 0:
            raise ValueError("La semilla no puede ser negativa")

        if trabajadores < 1:
            raise ValueError("Debe existir al menos un trabajador")

        if lote < 1:
            raise ValueError("El lote debe ser mayor a cero")

        if not 0 <= probabilidad <= 1:
            raise ValueError("La probabilidad debe estar entre 0 y 1")

        if demora < 0:
            raise ValueError("La demora no puede ser negativa")

        return (
            dias,
            semilla,
            trabajadores,
            lote,
            probabilidad,
            demora
        )


    def crear_caso(self, modo):

        valores = self.validar_campos(modo)

        configuracion = Configuracion(RUTA_JSON)

        caso = CasoDistribucion(configuracion)

        caso.dias = valores[0]
        caso.semilla_base = valores[1]
        caso.trabajadores = valores[2]
        caso.tamano_lote = valores[3]
        caso.probabilidad_incidente = valores[4]
        caso.demora_incidente_minutos = valores[5]

        self.parametros = valores

        return caso

    def controlar_botones(self, activo):

        if activo:
            estado = "disabled"
            cancelar = "normal"
        else:
            estado = "normal"
            cancelar = "disabled"

        self.boton_secuencial.config(state=estado)
        self.boton_paralelo.config(state=estado)
        self.boton_cancelar.config(state=cancelar)

        for entrada in self.entradas:
            entrada.config(state=estado)

    def preparar_ejecucion(self, modo):

        if self.ejecutando:
            return False

        try:
            self.caso = self.crear_caso(modo)

        except Exception as error:

            messagebox.showerror(
                "Configuracion invalida",
                str(error)
            )

            return False

        self.modo = modo
        self.resultados = None
        self.cancelacion = False
        self.ejecutando = True

        self.progreso.set(0)

        self.controlar_botones(True)
        self.actualizar_seguimiento()
        self.inicio = perf_counter()

        return True

    def actualizar_progreso(self):

        if self.resultados is None or self.caso is None:
            return

        porcentaje = (
            self.resultados.dias_completados / self.caso.dias
        ) * 100

        self.progreso.set(porcentaje)

        if self.ejecutando and not self.cancelacion:
            self.actualizar_seguimiento()

    def actualizar_seguimiento(self):

        trabajadores = "No aplica"

        if self.modo == "paralelo":
            trabajadores = self.caso.trabajadores

        completados = 0

        if self.resultados is not None:
            completados = self.resultados.dias_completados

        self.estado.set(
            f"Ejecutando | Modo: {self.modo} | "
            f"Trabajadores: {trabajadores} | "
            f"Jornadas: {completados} de {self.caso.dias}"
        )

    def cancelar(self):

        if not self.ejecutando:
            return

        self.cancelacion = True

        self.estado.set("Cancelando...")

        if self.modo == "paralelo" and self.ejecucion is not None:
            self.ejecucion.cancelar()

    def iniciar_secuencial(self):

        if not self.preparar_ejecucion("secuencial"):
            return

        self.resultados = Resultados(self.caso)

        self.ejecucion = EjecucionSecuencial(self.caso)

        self.generador = iter(self.ejecucion.ejecutar())

        self.ventana.after(1, self.actualizar_secuencial)

    def actualizar_secuencial(self):

        if self.cancelacion:

            self.finalizar_ejecucion("cancelada")

            return

        try:

            for _ in range(100):

                jornada = next(self.generador)

                self.resultados.agregar_jornada(jornada)

        except StopIteration:

            self.finalizar_ejecucion("completada")

            return

        except Exception as error:

            self.finalizar_ejecucion("fallida", [str(error)])

            return

        self.actualizar_progreso()

        self.ventana.after(1, self.actualizar_secuencial)

    def iniciar_paralelo(self):

        if not self.preparar_ejecucion("paralelo"):
            return

        try:

            self.ejecucion = EjecucionParalela(self.caso)

            self.resultados = self.ejecucion.resultados

            self.ejecucion.iniciar()

        except Exception as error:

            self.finalizar_ejecucion("fallida", [str(error)])

            return

        self.ventana.after(10, self.actualizar_paralelo)

    def actualizar_paralelo(self):

        self.ejecucion.actualizar()

        self.resultados = self.ejecucion.resultados

        self.actualizar_progreso()

        if self.ejecucion.estado == "ejecutando":

            self.ventana.after(10, self.actualizar_paralelo)

        else:

            self.finalizar_ejecucion(
                self.ejecucion.estado,
                self.ejecucion.errores
            )

    def mostrar_resultados(self, estado, tiempo):

        indicadores = None

        if self.resultados is not None:

            indicadores = (
                self.resultados.obtener_indicadores()
            )

        trabajadores = "No aplica"

        if self.modo == "paralelo":

            trabajadores = self.caso.trabajadores

        completados = self.resultados.dias_completados

        pendientes = self.caso.dias - completados

        texto = (
            f"Modo: {self.modo}\n"
            f"Estado: {estado}\n"
            f"Jornadas solicitadas: {self.caso.dias}\n"
            f"Jornadas completadas: {completados}\n"
            f"Jornadas no completadas: {pendientes}\n"
            f"Trabajadores: {trabajadores}\n"
            f"Tamano del lote: {self.caso.tamano_lote}\n"
            f"Semilla: {self.parametros[1]}\n"
            f"Tiempo: {tiempo:.4f} segundos\n\n"
        )

        if indicadores is None:

            texto += "No existen jornadas completadas.\n"

        else:

            texto += (
                f"Total de entregas: "
                f"{indicadores['total_entregas']}\n"

                f"Entregas puntuales: "
                f"{indicadores['entregas_puntuales']}\n"

                f"Entregas tardias: "
                f"{indicadores['entregas_tardias']}\n"

                f"Porcentaje de entregas puntuales: "
                f"{indicadores['porcentaje_entregas_puntuales']:.2f}%\n"

                f"Jornadas totalmente puntuales: "
                f"{indicadores['porcentaje_jornadas_puntuales']:.2f}%\n"

                f"Retraso promedio: "
                f"{indicadores['retraso_promedio']:.2f} minutos\n"

                f"Costo promedio diario: "
                f"${indicadores['costo_promedio']:.2f}\n"
            )

            if estado == "completada":

                if indicadores["cumple_meta"]:

                    texto += "Meta empresarial: Cumplida\n"

                else:

                    texto += "Meta empresarial: No cumplida\n"

            else:

                texto += (
                    "Meta empresarial: No evaluada\n"
                )

            texto += "\nRESULTADOS POR RUTA\n"

            for vehiculo, datos in indicadores["rutas"].items():

                texto += (
                    f"{vehiculo}: "
                    f"{datos['porcentaje_puntuales']:.2f}% puntuales, "
                    f"{datos['entregas_tardias']} tardias\n"
                )

        self.texto_resultados.config(
            state="normal"
        )

        self.texto_resultados.delete(
            "1.0",
            tk.END
        )

        self.texto_resultados.insert(
            tk.END,
            texto
        )

        self.texto_resultados.config(
            state="disabled"
        )

    def guardar_resultado(self, estado, tiempo):

        if estado != "completada":
            return

        indicadores = self.resultados.obtener_indicadores()

        if indicadores is None:
            return

        dias, semilla, trabajadores, lote, probabilidad, demora = (
            self.parametros
        )

        clave = (
            dias,
            semilla,
            lote,
            probabilidad,
            demora
        )

        if clave not in self.historial:

            self.historial[clave] = {}

        self.historial[clave][self.modo] = {
            "tiempo": tiempo,
            "trabajadores": trabajadores,
            "indicadores": indicadores
        }

        comparacion = self.historial[clave]

        if (
            "secuencial" in comparacion
            and "paralelo" in comparacion
        ):

            tiempo_sec = comparacion["secuencial"]["tiempo"]

            tiempo_par = comparacion["paralelo"]["tiempo"]

            procesos = comparacion["paralelo"]["trabajadores"]

            if tiempo_par > 0:

                speedup = tiempo_sec / tiempo_par

                eficiencia = speedup / procesos

                self.texto_resultados.config(
                    state="normal"
                )

                self.texto_resultados.insert(
                    tk.END,
                    "\nCOMPARACION DE EJECUCIONES\n"
                    f"Tiempo secuencial: {tiempo_sec:.4f} s\n"
                    f"Tiempo paralelo: {tiempo_par:.4f} s\n"
                    f"Speedup: {speedup:.4f}\n"
                    f"Eficiencia: {eficiencia * 100:.2f}%\n"
                )

                self.texto_resultados.config(
                    state="disabled"
                )

    def cerrar_ventana(self):

        if self.ejecutando:

            confirmar = messagebox.askyesno(
                "Cerrar aplicacion",
                "Existe una simulacion activa. "
                "Desea cancelarla y cerrar?"
            )

            if confirmar:

                self.cerrando = True

                self.cancelar()

        else:

            self.ventana.destroy()

    def finalizar_ejecucion(self, estado, errores=None):

        tiempo = perf_counter() - self.inicio

        self.ejecutando = False

        if self.resultados is not None:

            self.actualizar_progreso()

            self.mostrar_resultados(
                estado,
                tiempo
            )

            self.guardar_resultado(
                estado,
                tiempo
            )

        self.estado.set(
            f"Ejecucion {estado} | "
            f"Tiempo: {tiempo:.4f} segundos"
        )

        self.controlar_botones(False)

        if errores:

            messagebox.showerror(
                "Error de ejecucion",
                "\n".join(errores)
            )

        if self.cerrando:

            self.ventana.destroy()