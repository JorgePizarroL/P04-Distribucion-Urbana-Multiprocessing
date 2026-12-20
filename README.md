# P04 - Simulación de Distribución Urbana mediante Multiprocessing

**Universidad Politécnica Salesiana**  
**Asignatura:** Computacion Paralela 
**Práctica 04:** Computación paralela mediante multiprocessing

**Integrantes:**
- Erika Contreras
- Jorge Pizarro

## 1. Descripción del proyecto

Este proyecto implementa una aplicación de simulación de distribución urbana de alimentos en la ciudad de Cuenca. El escenario considera una empresa que dispone de dos vehículos encargados de realizar entregas a doce restaurantes, distribuidos en dos rutas de seis establecimientos cada una.

La aplicación permite ejecutar múltiples jornadas de simulación mediante dos modalidades: secuencial y paralela. Su finalidad es analizar los indicadores empresariales relacionados con la puntualidad, los retrasos y los costos de distribución, además de comparar el rendimiento computacional de ambas modalidades.

## 2. Objetivos

### Objetivo general

Implementar una aplicación de simulación de distribución urbana utilizando programación orientada a objetos y procesamiento paralelo mediante la biblioteca multiprocessing de Python.

### Objetivos específicos

- Implementar un modelo de simulación reproducible mediante semillas aleatorias.
- Desarrollar una modalidad de ejecución secuencial.
- Implementar una modalidad paralela utilizando procesos, colas de comunicación y eventos.
- Garantizar la equivalencia de los resultados entre ambas modalidades.
- Desarrollar una interfaz gráfica para configurar, ejecutar y cancelar las simulaciones.
- Evaluar el rendimiento mediante tiempos de ejecución, speedup, eficiencia y throughput.

## 3. Tecnologías utilizadas

| Tecnología | Descripción |
|---|---|
| Python 3.12 | Lenguaje de programación |
| multiprocessing | Creación y coordinación de procesos |
| Tkinter | Interfaz gráfica de usuario |
| JSON | Configuración del escenario de distribución |
| CSV | Almacenamiento de resultados experimentales |
| unittest | Pruebas unitarias |
| Git y GitHub | Control de versiones y trabajo colaborativo |
| Visual Studio Code | Entorno de desarrollo |

## 4. Estructura del proyecto

```text
P04-Distribucion-Urbana-Multiprocessing/
├── data/
│   └── caso_distribucion.json
├── docs/
├── resultados/
│   └── experimentos.csv
├── src/
│   ├── __init__.py
│   ├── configuracion.py
│   ├── experimentos.py
│   ├── interfaz.py
│   ├── modelos.py
│   ├── paralelo.py
│   ├── resultados.py
│   ├── secuencial.py
│   └── simulacion.py
├── tests/
├── .gitignore
├── main.py
└── README.md
```

### Responsabilidades de los módulos

| Archivo | Responsabilidad |
|---|---|
| configuracion.py | Carga y validación del archivo JSON. |
| modelos.py | Representación del caso de distribución y sus componentes. |
| simulacion.py | Simulación de jornadas, recorridos, incidentes y entregas. |
| secuencial.py | Ejecución de jornadas sin procesos trabajadores. |
| paralelo.py | Creación, coordinación y finalización de procesos trabajadores. |
| resultados.py | Acumulación de resultados y cálculo de indicadores. |
| interfaz.py | Configuración, seguimiento y presentación gráfica de las simulaciones. |
| experimentos.py | Registro de las ejecuciones en formato CSV. |
| main.py | Punto de entrada de la aplicación. |

## 5. Modelo de simulación

El escenario de distribución considera las siguientes condiciones:

- Dos vehículos con seis restaurantes asignados a cada uno.
- Inicio simultáneo de las rutas a las 08:00.
- Hora límite de entrega a las 12:00.
- Tiempos de viaje aleatorios según los intervalos definidos en el JSON.
- Tiempos de descarga entre 10 y 20 minutos.
- Probabilidad inicial de incidente del 10 % por tramo.
- Demora adicional de 20 minutos por incidente.
- Costo operativo diario de $120.
- Penalización de $15 por cada entrega tardía.
- Meta empresarial del 95 % de jornadas totalmente puntuales.

Cada jornada utiliza una semilla independiente, calculada mediante la suma de la semilla base y el identificador de la jornada.

Esto permite obtener resultados reproducibles independientemente del modo de ejecución y del número de trabajadores.

Los parámetros del escenario se obtienen del archivo `data/caso_distribucion.json`.

## 6. Modalidades de ejecución

### 6.1. Ejecución secuencial

La modalidad secuencial procesa las jornadas una después de otra dentro del proceso principal.

Los resultados de cada jornada se incorporan a un acumulador general. La interfaz gráfica utiliza actualizaciones periódicas para mantener la capacidad de respuesta durante la simulación.

### 6.2. Ejecución paralela

La modalidad paralela utiliza procesos independientes mediante `multiprocessing.Process`.

Las jornadas se distribuyen dinámicamente en lotes, permitiendo que los trabajadores procesen diferentes grupos de jornadas.

Los principales mecanismos utilizados son:

- `Process`: creación de procesos trabajadores.
- `Queue`: distribución de tareas y recepción de resultados.
- `Event`: cancelación cooperativa de las simulaciones.
- Centinelas: notificación de finalización de tareas.
- `join()`: espera de la finalización de los procesos.
- Contexto `spawn`: creación de procesos compatible con Windows y Linux.

Cada trabajador ejecuta la simulación completa de las jornadas asignadas, incluyendo las dos rutas, y devuelve sus resultados acumulados al proceso principal.

La coordinación contempla la detección de errores, lotes duplicados, resultados faltantes y finalización de los trabajadores.

### 6.3. Diagramas de arquitectura

#### Diagrama de clases UML

![Diagrama de clases](docs/diagrama_clases.png)

#### Diagrama de procesos y comunicación

![Diagrama de multiprocessing](docs/diagrama_multiprocessing.png)

## 7. Requisitos de instalación

- Python 3.12.
- Tkinter disponible en el entorno de Python.
- Git.
- Sistema operativo Windows o Linux.

La aplicación utiliza bibliotecas de la biblioteca estándar de Python, por lo que no requiere instalar paquetes adicionales mediante pip.

En distribuciones Linux basadas en Ubuntu, como Kubuntu, si Tkinter no está instalado, puede instalarse mediante:

```bash
sudo apt update
sudo apt install python3-tk
```

## 8. Instalación y ejecución

### Clonar el repositorio

```bash
git clone https://github.com/JorgePizarroL/P04-Distribucion-Urbana-Multiprocessing.git
```

### Ingresar al proyecto

```bash
cd P04-Distribucion-Urbana-Multiprocessing
```

### Ejecutar en Windows

```powershell
python main.py
```

### Ejecutar en Linux

```bash
python3 main.py
```

## 9. Uso de la aplicación

La interfaz gráfica permite configurar los siguientes parámetros:

| Parámetro | Valor predeterminado |
|---|---:|
| Número de jornadas | 10000 |
| Semilla base | 2026 |
| Trabajadores | 2 |
| Tamaño del lote | 100 |
| Probabilidad de incidente | 0.10 |
| Demora por incidente | 20 minutos |

El usuario puede realizar las siguientes acciones:

1. Configurar los parámetros de simulación.
2. Seleccionar la ejecución secuencial o paralela.
3. Visualizar el progreso de las jornadas.
4. Cancelar una simulación activa.
5. Consultar los indicadores empresariales.
6. Comparar los resultados de ambas modalidades.
7. Consultar los valores de speedup y eficiencia cuando las ejecuciones sean comparables.

La aplicación valida los parámetros ingresados antes de iniciar una simulación y evita que se ejecuten varias simulaciones simultáneamente.

## 10. Indicadores empresariales

La aplicación calcula los siguientes indicadores:

- Total de entregas realizadas.
- Cantidad de entregas puntuales.
- Cantidad de entregas tardías.
- Porcentaje de entregas puntuales.
- Porcentaje de jornadas totalmente puntuales.
- Retraso promedio por entrega.
- Costo promedio diario.
- Cumplimiento de la meta empresarial.
- Porcentaje de puntualidad y entregas tardías por vehículo.

Una jornada se considera totalmente puntual cuando sus doce entregas finalizan dentro del horario establecido.

Las ejecuciones canceladas presentan los resultados parciales obtenidos, pero no se utilizan para evaluar el cumplimiento de la meta empresarial ni para realizar comparaciones de rendimiento.

## 11. Pruebas unitarias

El proyecto incluye 58 pruebas unitarias destinadas a verificar el funcionamiento de sus diferentes componentes.

Entre las principales validaciones se encuentran:

- Carga y validación del archivo JSON.
- Creación de los modelos de distribución.
- Reproducibilidad de las simulaciones.
- Entregas puntuales y tardías.
- Entregas realizadas exactamente a la hora límite.
- Probabilidades de incidente iguales a cero y uno.
- Generación de lotes completos e incompletos.
- Equivalencia entre ejecución secuencial y paralela.
- Cancelación cooperativa.
- Detección de errores en los trabajadores.
- Finalización de procesos.
- Acumulación y registro de resultados.

### Ejecutar las pruebas en Windows

```powershell
python -m unittest discover -s tests -v
```

### Ejecutar las pruebas en Linux

```bash
python3 -m unittest discover -s tests -v
```

Resultado verificado durante el desarrollo:

```text
Ran 58 tests

OK
```

### Prueba de equivalencia

Se realizó una simulación de 23 jornadas, con semilla 2026, tamaño de lote 10, probabilidad de incidente 0.10 y demora de 20 minutos.

| Indicador | Secuencial | Paralelo |
|---|---:|---:|
| Jornadas completadas | 23 | 23 |
| Total de entregas | 276 | 276 |
| Entregas puntuales | 271 | 271 |
| Entregas tardías | 5 | 5 |
| Entregas puntuales (%) | 98.19 % | 98.19 % |
| Jornadas totalmente puntuales (%) | 78.26 % | 78.26 % |
| Retraso promedio | 0.33 min | 0.33 min |
| Costo promedio diario | $123.26 | $123.26 |
| Meta empresarial | No cumplida | No cumplida |

Los resultados obtenidos coinciden en ambas modalidades, lo que evidencia la reproducibilidad de la simulación para la configuración evaluada.

## 12. Metodología experimental

Para evaluar el rendimiento se establece un conjunto de 18 ejecuciones experimentales.

| Jornadas | Modalidad | Trabajadores | Repeticiones |
|---:|---|---:|---:|
| 10000 | Secuencial | No aplica | 3 |
| 10000 | Paralela | 1 | 3 |
| 10000 | Paralela | 2 | 3 |
| 100000 | Secuencial | No aplica | 3 |
| 100000 | Paralela | 1 | 3 |
| 100000 | Paralela | 2 | 3 |
| **Total** | | | **18** |

Todas las ejecuciones mantienen los siguientes parámetros:

- Semilla base: 2026.
- Tamaño del lote: 100.
- Probabilidad de incidente: 0.10.
- Demora por incidente: 20 minutos.

Los experimentos se realizan en una misma computadora, evitando ejecuciones simultáneas y manteniendo condiciones equivalentes.

### Entorno experimental

| Característica | Especificación |
|---|---|
| Sistema operativo | Kubuntu |
| Procesador | Intel Core Ultra 9 275HX |
| Arquitectura | x86_64 |
| Núcleos físicos | 24 |
| Procesadores lógicos | 24 |
| Frecuencia máxima | 5.40 GHz |
| Método de creación de procesos | spawn |

### Métricas de rendimiento

- Tiempo promedio: promedio de los tiempos de las tres repeticiones.
- Tiempo mínimo: menor tiempo registrado.
- Tiempo máximo: mayor tiempo registrado.
- Speedup: tiempo promedio secuencial dividido para el tiempo promedio paralelo.
- Eficiencia: speedup dividido para el número de trabajadores, expresado en porcentaje.
- Throughput: número de jornadas completadas por segundo.

## 13. Registro de resultados

Los resultados experimentales se almacenan automáticamente en:

```text
resultados/experimentos.csv
```

El archivo contiene los parámetros de configuración, número de repetición, jornadas completadas, tiempo de ejecución, estado e indicadores empresariales de cada simulación.

Estos datos permiten elaborar tablas comparativas, gráficas y análisis de rendimiento.

## 14. Trabajo colaborativo

El desarrollo del proyecto se realizó mediante Git y GitHub, distribuyendo las responsabilidades entre los dos integrantes.

Las actividades comprenden el desarrollo del modelo de simulación, ejecución secuencial, procesamiento paralelo, acumulación de resultados, interfaz gráfica, pruebas unitarias, experimentación y documentación.

El historial de commits permite consultar las contribuciones realizadas durante las diferentes etapas del desarrollo.

---

