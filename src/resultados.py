class Resultados:

    def __init__(self, caso):
        self.caso = caso

        self.dias_completados = 0
        self.entregas_puntuales = 0
        self.entregas_tardias = 0
        self.jornadas_puntuales = 0
        self.retraso_total = 0
        self.costo_total = 0

        self.rutas = {}

        for ruta in caso.rutas:
            self.rutas[ruta.vehiculo_id] = {
                "puntuales": 0,
                "tardias": 0
            }

    def agregar_jornada(self, resultado):

        self.dias_completados += 1

        self.entregas_puntuales += resultado["puntuales"]
        self.entregas_tardias += resultado["tardias"]
        self.retraso_total += resultado["retraso_total"]
        self.costo_total += resultado["costo"]

        if resultado["jornada_puntual"]:
            self.jornadas_puntuales += 1

        for ruta in resultado["rutas"]:

            vehiculo = ruta["vehiculo_id"]

            self.rutas[vehiculo]["puntuales"] += ruta["puntuales"]
            self.rutas[vehiculo]["tardias"] += ruta["tardias"]

    def total_entregas(self):

        return self.entregas_puntuales + self.entregas_tardias

    def obtener_indicadores(self):

        if self.dias_completados == 0:
            return None

        total = self.total_entregas()

        porcentaje_entregas = (
            self.entregas_puntuales / total
        ) * 100

        porcentaje_jornadas = (
            self.jornadas_puntuales / self.dias_completados
        ) * 100

        retraso_promedio = self.retraso_total / total

        costo_promedio = (
            self.costo_total / self.dias_completados
        )

        resultados_rutas = {}

        for vehiculo, datos in self.rutas.items():

            total_ruta = datos["puntuales"] + datos["tardias"]

            porcentaje_ruta = (
                datos["puntuales"] / total_ruta
            ) * 100

            resultados_rutas[vehiculo] = {
                "porcentaje_puntuales": porcentaje_ruta,
                "entregas_tardias": datos["tardias"]
            }

        cumple_meta = (
            self.jornadas_puntuales / self.dias_completados
            >= self.caso.meta_jornadas_puntuales
        )

        return {
            "dias_completados": self.dias_completados,
            "total_entregas": total,
            "entregas_puntuales": self.entregas_puntuales,
            "entregas_tardias": self.entregas_tardias,
            "porcentaje_entregas_puntuales": porcentaje_entregas,
            "porcentaje_jornadas_puntuales": porcentaje_jornadas,
            "retraso_promedio": retraso_promedio,
            "costo_promedio": costo_promedio,
            "cumple_meta": cumple_meta,
            "rutas": resultados_rutas
        }

    def obtener_acumulados(self):

        rutas = {}

        for vehiculo, datos in self.rutas.items():
            rutas[vehiculo] = datos.copy()

        return {
            "dias_completados": self.dias_completados,
            "entregas_puntuales": self.entregas_puntuales,
            "entregas_tardias": self.entregas_tardias,
            "jornadas_puntuales": self.jornadas_puntuales,
            "retraso_total": self.retraso_total,
            "costo_total": self.costo_total,
            "rutas": rutas
        }

    def combinar_acumulados(self, datos):

        self.dias_completados += datos["dias_completados"]
        self.entregas_puntuales += datos["entregas_puntuales"]
        self.entregas_tardias += datos["entregas_tardias"]
        self.jornadas_puntuales += datos["jornadas_puntuales"]
        self.retraso_total += datos["retraso_total"]
        self.costo_total += datos["costo_total"]

        for vehiculo, ruta in datos["rutas"].items():

            self.rutas[vehiculo]["puntuales"] += ruta["puntuales"]
            self.rutas[vehiculo]["tardias"] += ruta["tardias"]
