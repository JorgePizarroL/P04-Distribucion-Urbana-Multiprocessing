import csv

from pathlib import Path


class RegistroExperimentos:

    def __init__(self, ruta=None):

        if ruta is None:

            ruta = (
                Path(__file__).resolve().parent.parent
                / "resultados"
                / "experimentos.csv"
            )

        self.ruta = Path(ruta)

        self.campos = [
            "jornadas_solicitadas",
            "modo",
            "trabajadores",
            "tamano_lote",
            "semilla",
            "probabilidad_incidente",
            "demora_incidente",
            "repeticion",
            "jornadas_completadas",
            "tiempo_segundos",
            "estado",
            "total_entregas",
            "entregas_puntuales",
            "entregas_tardias",
            "porcentaje_entregas_puntuales",
            "porcentaje_jornadas_puntuales",
            "retraso_promedio",
            "costo_promedio",
            "cumple_meta",
            "v1_porcentaje_puntuales",
            "v1_entregas_tardias",
            "v2_porcentaje_puntuales",
            "v2_entregas_tardias"
        ]

    def registrar(
        self,
        dias,
        modo,
        trabajadores,
        lote,
        semilla,
        probabilidad,
        demora,
        repeticion,
        tiempo,
        estado,
        resultados
    ):

        indicadores = resultados.obtener_indicadores()

        fila = {
            "jornadas_solicitadas": dias,
            "modo": modo,
            "trabajadores": (
                trabajadores
                if modo == "paralelo"
                else "No aplica"
            ),
            "tamano_lote": lote,
            "semilla": semilla,
            "probabilidad_incidente": probabilidad,
            "demora_incidente": demora,
            "repeticion": repeticion,
            "jornadas_completadas": (
                resultados.dias_completados
            ),
            "tiempo_segundos": round(tiempo, 6),
            "estado": estado
        }

        if indicadores is not None:

            for campo in [
                "total_entregas",
                "entregas_puntuales",
                "entregas_tardias",
                "porcentaje_entregas_puntuales",
                "porcentaje_jornadas_puntuales",
                "retraso_promedio",
                "costo_promedio"
            ]:

                fila[campo] = indicadores[campo]

            if estado == "completada":

                fila["cumple_meta"] = (
                    indicadores["cumple_meta"]
                )

            else:

                fila["cumple_meta"] = "No evaluada"

            rutas = indicadores["rutas"]

            for vehiculo in ["V1", "V2"]:

                datos = rutas[vehiculo]

                prefijo = vehiculo.lower()

                fila[f"{prefijo}_porcentaje_puntuales"] = (
                    datos["porcentaje_puntuales"]
                )

                fila[f"{prefijo}_entregas_tardias"] = (
                    datos["entregas_tardias"]
                )

        else:

            fila["cumple_meta"] = "No evaluada"

        self.ruta.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        escribir_encabezado = (
            not self.ruta.exists()
            or self.ruta.stat().st_size == 0
        )

        with self.ruta.open(
            "a",
            newline="",
            encoding="utf-8"
        ) as archivo:

            escritor = csv.DictWriter(
                archivo,
                fieldnames=self.campos
            )

            if escribir_encabezado:

                escritor.writeheader()

            escritor.writerow(fila)
            