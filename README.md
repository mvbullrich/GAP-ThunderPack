# TP2 - Logística Centralizada de Primera Milla
**Tecnología Digital V: Diseño de Algoritmos — UTDT 2026**  
**Autores:** Ariana Blanco y María Bullrich

---

## Requisitos

- Python 3.8 o superior
- No requiere instalar librerías externas (solo módulos de la biblioteca estándar de Python: `random`, `os`, `csv`, `time`, `statistics`)

---

## Estructura del proyecto

```
tp2/
├── src/
│   ├── main.py          # Implementación de todos los algoritmos
│   ├── tests.py         # Experimentación sobre todas las instancias
│   ├── tunning.py       # Tuning de parámetros de GRASP+VND
│   ├── instances/
│   │   ├── gap/
│   │   │   ├── gap_a/     # Instancias benchmark Gap A
│   │   │   ├── gap_b/     # Instancias benchmark Gap B
│   │   │   └── gap_e/     # Instancias benchmark Gap E
│   │   └── real/
│   │       └── real_instance   # Instancia real de ThunderPack
│   └── outputs/           # resultados de la experimentación (ver sección Resultados)
└── README.md
```

---

## Cómo ejecutar

Todos los comandos de esta sección deben ejecutarse desde la carpeta `src/`.

```bash
cd src/
```

### Opción 1: correr un algoritmo sobre una instancia específica

Todas las funciones reciben dos parámetros: la **ruta al archivo de input** y la **ruta
donde guardar el output**. La metaheurística acepta además `n_iters` (cantidad de
iteraciones, por defecto 20) y `rcl_size` (tamaño de la RCL, por defecto 3).

Ejecutar en la terminal desde `src/`:

```bash
# Heurística por diferencia
python3 -c "from main import primer_heuristica; primer_heuristica('instances/gap/gap_a/a05100', 'outputs/res1.txt')"

# Heurística de mínimo global
python3 -c "from main import heuristica_global_minimo; heuristica_global_minimo('instances/gap/gap_a/a05100', 'outputs/res2.txt')"

# GRASP + VND
python3 -c "from main import metaheuristica; metaheuristica('instances/gap/gap_a/a05100', 'outputs/res3.txt', n_iters=20, rcl_size=3)"
```

El programa no imprime mensajes en la terminal. Si la ejecución fue exitosa,
el archivo de output se genera automáticamente en la ruta indicada.

### Opción 2: correr toda la experimentación

Ejecuta todos los métodos sobre todas las instancias y genera un CSV con los resultados:

```bash
python3 tests.py
```

El archivo de resultados se guarda en `src/outputs/resultados.csv` con las columnas:
`instancia`, `grupo_instancias`, `heuristica`, `operador_bl`, `costo`, `asignados`,
`no_asignados`, `num_vendedores`, `tiempo`.

### Opción 3: correr el tuning de parámetros

Evalúa todas las combinaciones de `rcl_size` ∈ {1, 2, 3} e `iteraciones` ∈ {5, 10, 20}
sobre instancias de Gap A, Gap B y una muestra de Gap E:

```bash
python3 tunning.py
```

Genera dos archivos en `src/outputs/`:
- `tuning_detalle.csv` — resultado por instancia, semilla y configuración
- `tuning_resumen.csv` — gap% promedio por grupo y tiempo de ejecución

---

## Formato de los archivos

### Input (archivo de texto plano)

```
m n
c_11 c_12 ... c_1n
...
c_m1 c_m2 ... c_mn
d_11 d_12 ... d_1n
...
d_m1 d_m2 ... d_mn
C_1 C_2 ... C_m
```

Donde:
- `m` = número de depósitos, `n` = número de vendedores
- Las primeras `m` filas son la matriz de distancias (c_ij = distancia del vendedor j al depósito i)
- Las siguientes `m` filas son la matriz de demandas (d_ij = capacidad consumida si j se asigna a i)
- La última fila contiene las capacidades máximas de cada depósito

### Output (archivo de texto plano)

El archivo de salida tiene **una línea por depósito**. Cada línea contiene los números
de los vendedores asignados a ese depósito, separados por espacios. Los vendedores
están numerados desde 1.

**Ejemplo** con 5 depósitos y 100 vendedores:

```
96 51 41 68 81 79 29 23 73 47 17 6 21 49 18 99 13
36 94 93 84 27 65 88 50 46 4 34 76 98 72 69 60 26 75
10 55 67 100 59 32 71 14 62 78 35 30 90 92 70 25 85 28 16 37 33 42
48 31 57 58 19 83 61 52 12 82 24 9 5 7 87 80 63 22 1 95 56 3 53
11 45 20 44 39 8 77 40 15 86 66 91 74 38 97 89 64 2 54 43
```

Interpretación:
- Línea 1 → depósito 1 tiene asignados los vendedores 96, 51, 41, 68, 81, ...
- Línea 2 → depósito 2 tiene asignados los vendedores 36, 94, 93, 84, 27, ...
- Y así sucesivamente para cada depósito.

Si un depósito no tiene vendedores asignados, su línea aparece vacía.

---

## Resultados de la experimentación

La carpeta `src/outputs/` incluye los resultados de correr todos los métodos
sobre todas las instancias:

- `resultados.csv` — resultados completos de todos los métodos sobre Gap A, Gap B, Gap E y la instancia real (costo, vendedores asignados, tiempo de ejecución)
- `tuning_detalle.csv` — resultados del tuning por instancia, semilla y configuración
- `tuning_resumen.csv` — gap% promedio por grupo y tiempo de ejecución para cada combinación de parámetros