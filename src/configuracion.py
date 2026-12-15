
import json
from pathlib import Path


class Configuracion:

    def __init__(self, ruta_archivo):
        self.ruta_archivo = Path(ruta_archivo)
        self.datos = self.cargar_json()
        self.validar()

    def cargar_json(self):
        try:
            with open(self.ruta_archivo, "r", encoding="utf-8") as archivo:
                return json.load(archivo)

        except FileNotFoundError:
            raise ValueError("No se encontró el archivo JSON.")

        except json.JSONDecodeError:
            raise ValueError("El archivo JSON contiene errores de formato.")

    def validar(self):
        campos = [
            "hora_salida",
            "hora_limite",
            "descarga_min_minutos",
            "descarga_max_minutos",
            "probabilidad_incidente",
            "demora_incidente_minutos",
            "costo_vehiculo_usd",
            "penalizacion_entrega_tardia_usd",
            "meta_jornadas_puntuales",
            "dias",
            "semilla_base",
            "trabajadores",
            "tamano_lote",
            "rutas"
        ]

        if not isinstance(self.datos, dict):
            raise ValueError("La estructura del JSON no es válida.")

        for campo in campos:
            if campo not in self.datos:
                raise ValueError(f"Falta el campo: {campo}")

        self.validar_parametros()
        self.validar_horarios()
        self.validar_rutas()

    def validar_parametros(self):
        datos = self.datos

        enteros_positivos = [
            "dias",
            "trabajadores",
            "tamano_lote"
        ]

        for campo in enteros_positivos:
            if type(datos[campo]) is not int or datos[campo] < 1:
                raise ValueError(f"{campo} debe ser un entero mayor a cero.")

        enteros_no_negativos = [
            "semilla_base",
            "demora_incidente_minutos",
            "descarga_min_minutos",
            "descarga_max_minutos"
        ]

        for campo in enteros_no_negativos:
            if type(datos[campo]) is not int or datos[campo] < 0:
                raise ValueError(f"{campo} debe ser un entero no negativo.")

        probabilidades = [
            "probabilidad_incidente",
            "meta_jornadas_puntuales"
        ]

        for campo in probabilidades:
            if type(datos[campo]) not in (int, float):
                raise ValueError(f"{campo} debe ser numérico.")

            if not 0 <= datos[campo] <= 1:
                raise ValueError(f"{campo} debe estar entre 0 y 1.")

        costos = [
            "costo_vehiculo_usd",
            "penalizacion_entrega_tardia_usd"
        ]

        for campo in costos:
            if type(datos[campo]) not in (int, float):
                raise ValueError(f"{campo} debe ser numérico.")

            if not 0 <= datos[campo] < float("inf"):
                raise ValueError(f"{campo} debe ser finito y no negativo.")

        if datos["descarga_min_minutos"] > datos["descarga_max_minutos"]:
            raise ValueError("El rango de descarga no es válido.")

    def convertir_minutos(self, hora):
        try:
            horas, minutos = map(int, hora.split(":"))

            if not 0 <= horas <= 23 or not 0 <= minutos <= 59:
                raise ValueError

            return horas * 60 + minutos

        except (ValueError, AttributeError):
            raise ValueError("El horario debe tener un formato válido HH:MM.")

    def validar_horarios(self):
        salida = self.convertir_minutos(self.datos["hora_salida"])
        limite = self.convertir_minutos(self.datos["hora_limite"])

        if salida >= limite:
            raise ValueError("La hora de salida debe ser anterior a la hora límite.")

    def validar_rutas(self):
        rutas = self.datos["rutas"]

        if not isinstance(rutas, list) or len(rutas) != 2:
            raise ValueError("Deben existir exactamente dos rutas.")

        vehiculos = []
        clientes = []

        for ruta in rutas:
            if not isinstance(ruta, dict):
                raise ValueError("La estructura de la ruta no es válida.")

            vehiculo = ruta.get("vehiculo_id")

            if vehiculo not in ("V1", "V2") or vehiculo in vehiculos:
                raise ValueError("Identificador de vehículo inválido o duplicado.")

            vehiculos.append(vehiculo)

            paradas = ruta.get("paradas")

            if not isinstance(paradas, list) or len(paradas) != 6:
                raise ValueError("Cada vehículo debe tener seis paradas.")

            origen = "DEP"

            for parada in paradas:
                if not isinstance(parada, dict):
                    raise ValueError("La estructura de la parada no es válida.")

                campos = [
                    "cliente_id",
                    "origen_id",
                    "viaje_min_minutos",
                    "viaje_max_minutos"
                ]

                for campo in campos:
                    if campo not in parada:
                        raise ValueError(f"Falta el campo de parada: {campo}")

                cliente = parada["cliente_id"]

                if not isinstance(cliente, str) or not cliente.strip():
                    raise ValueError("Identificador de cliente inválido.")

                if cliente in clientes:
                    raise ValueError("Existe un cliente duplicado.")

                if parada["origen_id"] != origen:
                    raise ValueError("El orden de la ruta no es válido.")

                minimo = parada["viaje_min_minutos"]
                maximo = parada["viaje_max_minutos"]

                if type(minimo) is not int or type(maximo) is not int:
                    raise ValueError("Los tiempos de viaje deben ser enteros.")

                if minimo < 0 or maximo < minimo:
                    raise ValueError("El rango de viaje no es válido.")

                clientes.append(cliente)
                origen = cliente

        if vehiculos != ["V1", "V2"]:
            raise ValueError("Las rutas deben estar ordenadas como V1 y V2.")

    def obtener_datos(self):
        return self.datos
