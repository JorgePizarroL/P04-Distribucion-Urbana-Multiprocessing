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

        self.crear_interfaz()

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

        self.texto_resultados.pack(
            fill="both",
            expand=True
        )

    def validar_campos(self, modo):

        dias = int(self.dias.get())

        semilla = int(self.semilla.get())

        lote = int(self.lote.get())

        probabilidad = float(self.probabilidad.get())

        demora = int(self.demora.get())

        trabajadores = 1

        if modo == "paralelo":

            trabajadores = int(
                self.trabajadores.get()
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


if __name__ == "__main__":

    ventana = tk.Tk()

    aplicacion = Interfaz(ventana)

    ventana.mainloop()
