
from src.simulacion import Simulacion


class EjecucionSecuencial:

    def __init__(self, caso):
        self.caso = caso
        self.simulacion = Simulacion(caso)

    def ejecutar_bloque(self, inicio, fin):

        for dia_id in range(inicio, fin):
            yield self.simulacion.simular_jornada(dia_id)

    def ejecutar(self):

        for resultado in self.ejecutar_bloque(
            0, self.caso.dias
        ):
            yield resultado
