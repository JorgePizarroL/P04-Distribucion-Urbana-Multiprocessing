import multiprocessing
import tkinter as tk

from src.interfaz import Interfaz


def main():

    ventana = tk.Tk()

    aplicacion = Interfaz(ventana)

    ventana.mainloop()


if __name__ == "__main__":

    multiprocessing.freeze_support()

    main()