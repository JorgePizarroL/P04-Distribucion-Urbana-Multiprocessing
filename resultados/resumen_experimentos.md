# Resultados experimentales

## Configuración experimental

- Total de ejecuciones: 18.
- Jornadas: 10000 y 100000.
- Repeticiones: 3 por configuración.
- Semilla: 2026.
- Tamaño del lote: 100.
- Probabilidad de incidente: 0.10.
- Demora por incidente: 20 minutos.
- Sistema operativo: Kubuntu.

## Tiempos de ejecución

Todos los tiempos se expresan en segundos.

| Jornadas | Modo | T1 | T2 | T3 | Promedio | Mínimo | Máximo |
|---|---|---:|---:|---:|---:|---:|---:|
| 10000 | Secuencial | 0.358024 | 0.383507 | 0.414617 | 0.385383 | 0.358024 | 0.414617 |
| 10000 | Paralelo (1) | 0.671264 | 0.632181 | 0.640462 | 0.647969 | 0.632181 | 0.671264 |
| 10000 | Paralelo (2) | 0.368641 | 0.370873 | 0.377196 | 0.372237 | 0.368641 | 0.377196 |
| 100000 | Secuencial | 3.730762 | 3.880027 | 3.515571 | 3.708787 | 3.515571 | 3.880027 |
| 100000 | Paralelo (1) | 5.359635 | 5.432240 | 5.260081 | 5.350652 | 5.260081 | 5.432240 |
| 100000 | Paralelo (2) | 2.730010 | 2.760257 | 2.742208 | 2.744158 | 2.730010 | 2.760257 |

![Comparación de tiempos](grafica_tiempos.png)

## Métricas de rendimiento

- Tiempo promedio = (T1 + T2 + T3) / 3
- Rendimiento = jornadas / tiempo promedio
- Aceleramiento = tiempo secuencial / tiempo paralelo
- Eficiencia (%) = (aceleramiento / trabajadores) * 100

| Jornadas | Modo | Jornadas/s | Aceleramiento | Eficiencia |
|---|---|---:|---:|---:|
| 10000 | Secuencial | 25948.24 | 1.0000 | No aplica |
| 10000 | Paralelo (1) | 15432.84 | 0.5948 | 59.48 % |
| 10000 | Paralelo (2) | 26864.63 | 1.0353 | 51.77 % |
| 100000 | Secuencial | 26963.00 | 1.0000 | No aplica |
| 100000 | Paralelo (1) | 18689.31 | 0.6931 | 69.31 % |
| 100000 | Paralelo (2) | 36441.05 | 1.3515 | 67.58 % |

![Aceleramiento y eficiencia](grafica_aceleramiento_eficiencia.png)

## Indicadores empresariales

| Indicador | 10000 jornadas | 100000 jornadas |
|---|---:|---:|
| Total de entregas | 120000 | 1200000 |
| Entregas puntuales | 118416 | 1184044 |
| Entregas tardías | 1584 | 15956 |
| Entregas puntuales (%) | 98.68 % | 98.67 % |
| Jornadas completamente puntuales | 85.00 % | 84.84 % |
| Retraso promedio (minutos) | 0.1487 | 0.1511 |
| Costo promedio diario (USD) | 122.38 | 122.39 |
| Cumplimiento de la meta | No | No |

## Resultados por vehículo

| Indicador | 10000 jornadas | 100000 jornadas |
|---|---:|---:|
| V1 entregas puntuales | 99.20 % | 99.18 % |
| V1 entregas tardías | 478 | 4915 |
| V2 entregas puntuales | 98.16 % | 98.16 % |
| V2 entregas tardías | 1106 | 11041 |

## Análisis de resultados

La ejecución paralela con dos trabajadores obtiene el menor
tiempo promedio para ambas cantidades de jornadas.

Con 100000 jornadas, el tiempo disminuye de 3.708787 a 2.744158
segundos, lo que representa una reducción del 26.01 %.

La ejecución paralela con un trabajador resulta más lenta
que la secuencial debido a la sobrecarga asociada con la
creación de procesos, serialización, comunicación mediante
colas y consolidación de resultados.

Los indicadores empresariales coinciden entre los modos
secuencial y paralelo para la misma configuración.

La operación no alcanza la meta del 95 % de jornadas
completamente puntuales. El vehículo V2 concentra la mayor
cantidad de entregas tardías.

Los resultados corresponden a las condiciones simuladas
y no representan mediciones reales del tránsito urbano.

## Fuente de los resultados

Los cálculos se obtuvieron de las 18 ejecuciones completas
registradas en experimentos.csv.