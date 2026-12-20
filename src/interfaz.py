import tkinter as tk

from tkinter import ttk, messagebox
from pathlib import Path
from time import perf_counter

from src.configuracion import Configuracion
from src.modelos import CasoDistribucion
from src.secuencial import EjecucionSecuencial
from src.paralelo import EjecucionParalela
from src.resultados import Resultados
from src.experimentos import RegistroExperimentos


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

        self.ventana.geometry("900x820")

        self.ventana.minsize(800, 720)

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
        self.columnas = {}
        self.comparacion = None
        self.registro = RegistroExperimentos()
        self.repeticiones = {}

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

   
    def configurar_estilos(self):

        fondo = "#F4F6F8"

        self.ventana.configure(bg=fondo)

        estilo = ttk.Style(self.ventana)

        estilo.theme_use("clam")

        estilo.configure("TFrame", background=fondo)
        estilo.configure("TLabel", background=fondo)
        estilo.configure("TLabelframe", background=fondo)

        estilo.configure(
            "TLabelframe.Label",
            background=fondo,
            foreground="#1F3A5F",
            font=("Arial", 11, "bold")
        )

        estilo.configure(
            "Ejecutar.TButton",
            background="#2E7D32",
            foreground="white",
            padding=(12, 6)
        )

        estilo.map(
            "Ejecutar.TButton",
            background=[("disabled", "#B0B0B0"), ("active", "#1B5E20")],
            foreground=[("disabled", "#EEEEEE")]
        )
        
        estilo.configure(
            "Paralelo.TButton",
            background="#FF6347",
            foreground="white",
            padding=(12, 6)
        )

        estilo.map(
            "Paralelo.TButton",
            background=[("disabled", "#B0B0B0"), ("active", "#E5533D")],
            foreground=[("disabled", "#EEEEEE")]
        )

        estilo.configure(
            "Cancelar.TButton",
            background="#C62828",
            foreground="white",
            padding=(12, 6)
        )

        estilo.map(
            "Cancelar.TButton",
            background=[("disabled", "#B0B0B0"), ("active", "#8E0000")],
            foreground=[("disabled", "#EEEEEE")]
        )

        estilo.configure(
            "Verde.Horizontal.TProgressbar",
            background="#2E7D32",
            troughcolor="#DDE3EA"
        )

        estilo.configure(
            "Estado.TLabel",
            foreground="#1F3A5F",
            font=("Arial", 10, "bold")
        )

        estilo.configure(
            "Treeview",
            rowheight=22,
            font=("Arial", 10)
        )

        estilo.configure(
            "Treeview.Heading",
            background="#1F3A5F",
            foreground="white",
            font=("Arial", 10, "bold")
        )

        estilo.map(
            "Treeview.Heading",
            background=[("active", "#2C5282")]
        )

    def crear_interfaz(self):

        self.configurar_estilos()

        encabezado = tk.Frame(
            self.ventana,
            bg="#1F3A5F"
        )

        encabezado.pack(fill="x")

        tk.Label(
            encabezado,
            text="Simulacion de Distribucion Urbana",
            font=("Arial", 18, "bold"),
            bg="#1F3A5F",
            fg="white"
        ).pack(pady=(12, 0))

        tk.Label(
            encabezado,
            text="Modo secuencial y multiproceso",
            font=("Arial", 10),
            bg="#1F3A5F",
            fg="#C9D6E8"
        ).pack(pady=(0, 12))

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
            text="Ejecutar secuencial",
            style="Ejecutar.TButton"
        )

        self.boton_secuencial.grid(
            row=0,
            column=0,
            padx=5
        )

        self.boton_paralelo = ttk.Button(
            botones,
            text="Ejecutar paralelo",
            style="Paralelo.TButton"
        )

        self.boton_paralelo.grid(
            row=0,
            column=1,
            padx=5
        )

        self.boton_cancelar = ttk.Button(
            botones,
            text="Cancelar",
            style="Cancelar.TButton",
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
            maximum=100,
            style="Verde.Horizontal.TProgressbar"
        )

        self.barra.pack(
            fill="x",
            padx=20,
            pady=10
        )

        ttk.Label(
            self.ventana,
            textvariable=self.estado,
            style="Estado.TLabel"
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

        self.tabla = ttk.Treeview(
            panel,
            columns=("indicador", "secuencial", "paralelo"),
            show="headings",
            height=14
        )

        self.tabla.heading("indicador", text="Indicador")
        self.tabla.heading("secuencial", text="Secuencial")
        self.tabla.heading("paralelo", text="Paralelo")

        self.tabla.column("indicador", width=280, anchor="w")
        self.tabla.column("secuencial", width=220, anchor="center")
        self.tabla.column("paralelo", width=220, anchor="center")

        self.tabla.tag_configure("par", background="#EEF2F7")
        self.tabla.tag_configure("impar", background="white")

        self.tabla.tag_configure(
            "seccion",
            background="#DDE3EA",
            font=("Arial", 10, "bold")
        )

        self.tabla.tag_configure(
            "destacado",
            background="#E8F5E9",
            font=("Arial", 10, "bold")
        )

        desplazamiento = ttk.Scrollbar(
            panel,
            orient="vertical",
            command=self.tabla.yview
        )

        desplazamiento.pack(
            side="right",
            fill="y"
        )

        self.tabla.config(
            yscrollcommand=desplazamiento.set
        )

        self.tabla.pack(
            side="left",
            fill="both",
            expand=True
        )

        self.refrescar_tabla()

    def leer_entero(self, variable, nombre):

        texto = variable.get().strip()

        try:
            return int(texto)

        except ValueError:
            raise ValueError(
                f"{nombre}: ingrese un numero entero"
            )

    def leer_decimal(self, variable, nombre):

        texto = variable.get().strip().replace(",", ".")

        try:
            return float(texto)

        except ValueError:
            raise ValueError(
                f"{nombre}: ingrese un numero, por ejemplo 0.10"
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

        dias, semilla, _, lote, probabilidad, demora = self.parametros

        valores = {
            "Estado": estado,
            "Jornadas solicitadas": dias,
            "Jornadas completadas": self.resultados.dias_completados,
            "Jornadas no completadas": (
                dias - self.resultados.dias_completados
            ),
            "Trabajadores": trabajadores,
            "Tamano del lote": lote,
            "Semilla": semilla,
            "Probabilidad de incidente": probabilidad,
            "Demora por incidente (min)": demora,
            "Tiempo (s)": f"{tiempo:.4f}",
            "indicadores": indicadores,
            "estado": estado
        }

        self.columnas[self.modo] = valores

    def guardar_resultado(self, estado, tiempo):

        self.comparacion = None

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

        clave_repeticion = (
            clave,
            self.modo,
            trabajadores if self.modo == "paralelo" else 0
        )

        repeticion = (
            self.repeticiones.get(clave_repeticion, 0) + 1
        )

        try:

            self.registro.registrar(
                dias=dias,
                modo=self.modo,
                trabajadores=trabajadores,
                lote=lote,
                semilla=semilla,
                probabilidad=probabilidad,
                demora=demora,
                repeticion=repeticion,
                tiempo=tiempo,
                estado=estado,
                resultados=self.resultados
            )

            self.repeticiones[clave_repeticion] = repeticion

        except OSError as error:

            messagebox.showerror(
                "Error al guardar CSV",
                str(error)
            )

        if estado != "completada":
            return

        indicadores = self.resultados.obtener_indicadores()

        if indicadores is None:
            return

        if clave not in self.historial:

            self.historial[clave] = {}

        self.historial[clave][self.modo] = {
            "tiempo": tiempo,
            "trabajadores": trabajadores,
            "indicadores": indicadores
        }

        secuencial = self.columnas.get("secuencial")
        paralelo = self.columnas.get("paralelo")

        if secuencial is None or paralelo is None:
            return

        if (
            secuencial["estado"] != "completada"
            or paralelo["estado"] != "completada"
        ):
            return

        campos = [
            "Jornadas solicitadas",
            "Tamano del lote",
            "Semilla",
            "Probabilidad de incidente",
            "Demora por incidente (min)"
        ]

        for campo in campos:

            if secuencial[campo] != paralelo[campo]:
                return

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

                self.comparacion = (speedup, eficiencia)

    def texto_indicador(self, modo, nombre):

        datos = self.columnas.get(modo)

        if datos is None:
            return "-"

        if nombre in datos:
            return datos[nombre]

        indicadores = datos["indicadores"]

        if indicadores is None:
            return "Sin datos"

        formatos = {
            "Total de entregas":
                f"{indicadores['total_entregas']}",
            "Entregas puntuales":
                f"{indicadores['entregas_puntuales']}",
            "Entregas tardias":
                f"{indicadores['entregas_tardias']}",
            "Entregas puntuales (%)":
                f"{indicadores['porcentaje_entregas_puntuales']:.2f}%",
            "Jornadas totalmente puntuales (%)":
                f"{indicadores['porcentaje_jornadas_puntuales']:.2f}%",
            "Retraso promedio (min)":
                f"{indicadores['retraso_promedio']:.2f}",
            "Costo promedio diario":
                f"${indicadores['costo_promedio']:.2f}"
        }

        if nombre in formatos:
            return formatos[nombre]

        if nombre == "Meta 95% jornadas puntuales":

            if datos["estado"] != "completada":
                return "No evaluada"

            if indicadores["cumple_meta"]:
                return "Cumplida"

            return "No cumplida"

        for vehiculo, ruta in indicadores["rutas"].items():

            if nombre == f"{vehiculo} - puntuales (%)":
                return f"{ruta['porcentaje_puntuales']:.2f}%"

            if nombre == f"{vehiculo} - entregas tardias":
                return f"{ruta['entregas_tardias']}"

        return "-"

    def refrescar_tabla(self):

        for fila in self.tabla.get_children():
            self.tabla.delete(fila)

        secciones = [
            ("EJECUCION", [
                "Estado",
                "Jornadas solicitadas",
                "Jornadas completadas",
                "Jornadas no completadas",
                "Trabajadores",
                "Tamano del lote",
                "Semilla",
                "Probabilidad de incidente",
                "Demora por incidente (min)",
                "Tiempo (s)"
            ]),
            ("INDICADORES EMPRESARIALES", [
                "Total de entregas",
                "Entregas puntuales",
                "Entregas tardias",
                "Entregas puntuales (%)",
                "Jornadas totalmente puntuales (%)",
                "Retraso promedio (min)",
                "Costo promedio diario",
                "Meta 95% jornadas puntuales"
            ])
        ]

        vehiculos = []

        for datos in self.columnas.values():

            if datos["indicadores"] is not None:

                for vehiculo in datos["indicadores"]["rutas"]:

                    if vehiculo not in vehiculos:
                        vehiculos.append(vehiculo)

        rutas = []

        for vehiculo in vehiculos:
            rutas.append(f"{vehiculo} - puntuales (%)")
            rutas.append(f"{vehiculo} - entregas tardias")

        if rutas:
            secciones.append(("RESULTADOS POR RUTA", rutas))

        for titulo, nombres in secciones:

            self.tabla.insert(
                "",
                tk.END,
                values=(titulo, "", ""),
                tags=("seccion",)
            )

            for numero, nombre in enumerate(nombres):

                etiqueta = "par" if numero % 2 == 0 else "impar"

                self.tabla.insert(
                    "",
                    tk.END,
                    values=(
                        nombre,
                        self.texto_indicador("secuencial", nombre),
                        self.texto_indicador("paralelo", nombre)
                    ),
                    tags=(etiqueta,)
                )

        self.tabla.insert(
            "",
            tk.END,
            values=("COMPARACION", "", ""),
            tags=("seccion",)
        )

        if self.comparacion is None:

            speedup = "-"
            eficiencia = "-"

        else:

            speedup = f"{self.comparacion[0]:.4f}"
            eficiencia = f"{self.comparacion[1] * 100:.2f}%"

        self.tabla.insert(
            "",
            tk.END,
            values=("Speedup (Ts / Tp)", "", speedup),
            tags=("destacado",)
        )

        self.tabla.insert(
            "",
            tk.END,
            values=("Eficiencia (S / p)", "", eficiencia),
            tags=("destacado",)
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

            self.refrescar_tabla()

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