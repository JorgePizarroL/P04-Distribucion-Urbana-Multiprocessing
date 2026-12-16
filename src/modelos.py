class Parada:

    def __init__(self, datos):
        self.cliente_id = datos["cliente_id"]
        self.origen_id = datos["origen_id"]
        self.viaje_min_minutos = datos["viaje_min_minutos"]
        self.viaje_max_minutos = datos["viaje_max_minutos"]


class Ruta:

    def __init__(self, datos):
        self.vehiculo_id = datos["vehiculo_id"]
        self.paradas = []

        for datos_parada in datos["paradas"]:
            parada = Parada(datos_parada)
            self.paradas.append(parada)

    def cantidad_paradas(self):
        return len(self.paradas)


class CasoDistribucion:

    def __init__(self, configuracion):
        self.configuracion = configuracion
        datos = configuracion.obtener_datos()

        self.hora_salida = configuracion.convertir_minutos(
            datos["hora_salida"]
        )

        self.hora_limite = configuracion.convertir_minutos(
            datos["hora_limite"]
        )

        self.descarga_min_minutos = datos["descarga_min_minutos"]
        self.descarga_max_minutos = datos["descarga_max_minutos"]
        self.probabilidad_incidente = datos["probabilidad_incidente"]
        self.demora_incidente_minutos = datos["demora_incidente_minutos"]
        self.costo_vehiculo_usd = datos["costo_vehiculo_usd"]

        self.penalizacion_entrega_tardia_usd = datos[
            "penalizacion_entrega_tardia_usd"
        ]

        self.meta_jornadas_puntuales = datos["meta_jornadas_puntuales"]
        self.dias = datos["dias"]
        self.semilla_base = datos["semilla_base"]
        self.trabajadores = datos["trabajadores"]
        self.tamano_lote = datos["tamano_lote"]

        self.rutas = []

        for datos_ruta in datos["rutas"]:
            ruta = Ruta(datos_ruta)
            self.rutas.append(ruta)

    def total_entregas(self):
        total = 0

        for ruta in self.rutas:
            total += ruta.cantidad_paradas()

        return total

    def costo_base_diario(self):
        return len(self.rutas) * self.costo_vehiculo_usd
