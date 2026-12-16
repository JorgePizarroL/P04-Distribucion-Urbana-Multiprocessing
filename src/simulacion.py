
import random


class Simulacion:

    def __init__(self, caso):
        self.caso = caso

    def simular_ruta(self, ruta, generador):
        reloj = self.caso.hora_salida

        puntuales = 0
        tardias = 0
        retraso_total = 0

        for parada in ruta.paradas:

            # Generar tiempo de viaje
            viaje = generador.randint(
                parada.viaje_min_minutos,
                parada.viaje_max_minutos
            )

            # Determinar si ocurre un incidente
            incidente = generador.random()

            demora = 0

            if incidente < self.caso.probabilidad_incidente:
                demora = self.caso.demora_incidente_minutos

            # Generar tiempo de descarga
            descarga = generador.randint(
                self.caso.descarga_min_minutos,
                self.caso.descarga_max_minutos
            )

            # Actualizar reloj del vehiculo
            reloj += viaje + demora + descarga

            # Verificar puntualidad
            retraso = max(0, reloj - self.caso.hora_limite)

            if reloj <= self.caso.hora_limite:
                puntuales += 1
            else:
                tardias += 1

            retraso_total += retraso

        return {
            "vehiculo_id": ruta.vehiculo_id,
            "puntuales": puntuales,
            "tardias": tardias,
            "retraso_total": retraso_total,
            "hora_fin": reloj
        }

    def simular_jornada(self, dia_id):

        generador = random.Random(
            self.caso.semilla_base + dia_id
        )

        puntuales = 0
        tardias = 0
        retraso_total = 0
        resultados_rutas = []

        for ruta in self.caso.rutas:

            resultado = self.simular_ruta(ruta, generador)

            puntuales += resultado["puntuales"]
            tardias += resultado["tardias"]
            retraso_total += resultado["retraso_total"]

            resultados_rutas.append(resultado)

        costo = (
            self.caso.costo_base_diario()
            + tardias * self.caso.penalizacion_entrega_tardia_usd
        )

        return {
            "dia_id": dia_id,
            "puntuales": puntuales,
            "tardias": tardias,
            "retraso_total": retraso_total,
            "costo": costo,
            "jornada_puntual": tardias == 0,
            "rutas": resultados_rutas
        }
