import os
import csv
import time
import random
import statistics

from main import metaheuristica, leer_archivo

BASE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(BASE, "..", "src", "instances")

OUTPUT_DIR  = os.path.join(BASE, "..", "src", "outputs")
CSV_DETALLE = os.path.join(OUTPUT_DIR, "tuning_detalle.csv")
CSV_RESUMEN = os.path.join(OUTPUT_DIR, "tuning_resumen.csv")

os.makedirs(OUTPUT_DIR, exist_ok=True)

GAP_A_DIR = os.path.join(SRC, "gap", "gap_a")
GAP_B_DIR = os.path.join(SRC, "gap", "gap_b")
GAP_E_DIR = os.path.join(SRC, "gap", "gap_e")

# De Gap E usamos solo algunas instancias que cubren distintos tamaños
# (chica, mediana, grande) para no disparar el tiempo de corrida
GAP_E_SELECCIONADAS = {"e05100", "e20400", "e801600"}

# Grilla de parámetros a evaluar
RCL_VALUES   = [1, 2, 3]
ITERS_VALUES = [5, 10, 20]
SEEDS        = [1, 2, 3]


# Helpers

def listar_instancias_tuning():
    # Devuelve la lista de instancias sobre las que vamos a hacer el tuning.
    # Gap A y Gap B completos, Gap E solo 3 instancias representativas.
    instancias = []
    for archivo in sorted(os.listdir(GAP_A_DIR)):
        instancias.append(("Gap A", os.path.join(GAP_A_DIR, archivo), f"gap_a_{archivo}"))
    for archivo in sorted(os.listdir(GAP_B_DIR)):
        instancias.append(("Gap B", os.path.join(GAP_B_DIR, archivo), f"gap_b_{archivo}"))
    for archivo in sorted(os.listdir(GAP_E_DIR)):
        if archivo in GAP_E_SELECCIONADAS:
            instancias.append(("Gap E", os.path.join(GAP_E_DIR, archivo), f"gap_e_{archivo}"))
    return instancias


def leer_asignacion_desde_archivo(path_output, num_depositos):
    # Lee el archivo de output y convierte los índices a 0-based.
    # Si hay depósitos vacíos al final, los agrega como listas vacías.
    asignacion = []
    with open(path_output) as f:
        for linea in f:
            vendedores = [v - 1 for v in map(int, linea.split())]
            asignacion.append(vendedores)
    while len(asignacion) < num_depositos:
        asignacion.append([])
    return asignacion


def calcular_costo_asignacion(asignacion, distancia, num_vendedores):
    # Calcula el costo total incluyendo la penalización por vendedores no asignados (3 * cmax cada uno).
    num_depositos = len(asignacion)
    cmax = max(distancia[i][j] for i in range(num_depositos) for j in range(num_vendedores))
    asignados = len(set(v for dep in asignacion for v in dep))
    no_asignados = num_vendedores - asignados
    costo = sum(distancia[dep][v] for dep in range(num_depositos) for v in asignacion[dep])
    costo += no_asignados * 3 * cmax
    return costo


# Paso 1: correr todas las combinaciones (rcl, iters, seed) por instancia ────

instancias = listar_instancias_tuning()
filas_detalle = []

print(f"Tuning sobre {len(instancias)} instancias, "
      f"{len(RCL_VALUES)}x{len(ITERS_VALUES)} combinaciones de parámetros, "
      f"{len(SEEDS)} semillas por combinación.\n")

for nombre_grupo, path_input, nombre_inst in instancias:
    num_depositos, num_vendedores, distancia, demanda, capacidad = leer_archivo(path_input)
    
    # archivo temporal donde se guarda la solución de cada corrida
    path_output_tmp = os.path.join(OUTPUT_DIR, f"_tmp_tuning_{nombre_inst}.txt")

    print(f"--- {nombre_inst} ({nombre_grupo}) ---")

    for rcl in RCL_VALUES:
        for iters in ITERS_VALUES:
            for seed in SEEDS:
                # fijamos la semilla para que los resultados sean reproducibles
                random.seed(seed)

                t0 = time.time()
                metaheuristica(path_input, path_output_tmp, n_iters=iters, rcl_size=rcl)
                tiempo = time.time() - t0

                asignacion = leer_asignacion_desde_archivo(path_output_tmp, num_depositos)
                costo = calcular_costo_asignacion(asignacion, distancia, num_vendedores)

                filas_detalle.append({
                    "instancia":        nombre_inst,
                    "grupo_instancias": nombre_grupo,
                    "rcl_size":         rcl,
                    "n_iters":          iters,
                    "seed":             seed,
                    "costo":            round(costo, 4),
                    "tiempo":           round(tiempo, 4),
                })

                print(f"  rcl={rcl} iters={iters} seed={seed} "
                      f"-> Costo={costo:.0f}, Tiempo={tiempo:.2f}s")

    # borramos el archivo temporal al terminar con esta instancia
    os.remove(path_output_tmp)


# Paso 2: calcular el gap% respecto al mejor costo encontrado por instancia ──
# El gap% mide cuánto peor es cada configuración respecto a la mejor encontrada
# para esa instancia. Así podemos comparar entre instancias de distinto tamaño.

mejor_costo_por_instancia = {}
for fila in filas_detalle:
    inst = fila["instancia"]
    if inst not in mejor_costo_por_instancia or fila["costo"] < mejor_costo_por_instancia[inst]:
        mejor_costo_por_instancia[inst] = fila["costo"]

for fila in filas_detalle:
    mejor = mejor_costo_por_instancia[fila["instancia"]]
    fila["gap_pct"] = round((fila["costo"] - mejor) / mejor * 100, 4) if mejor > 0 else 0.0


# Guardar detalle 
# Una fila por combinación (instancia, rcl, iters, seed)

columnas_detalle = [
    "instancia",
    "grupo_instancias",
    "rcl_size",
    "n_iters",
    "seed",
    "costo",
    "tiempo",
    "gap_pct"
]
with open(CSV_DETALLE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=columnas_detalle)
    writer.writeheader()
    writer.writerows(filas_detalle)

print(f"\nDetalle guardado en: {CSV_DETALLE}")


# Paso 3: armar la tabla resumen, promediando gap% por grupo y semilla
# Para cada combinación (rcl, iters) calculamos el gap% promedio por grupo de instancias
# y el tiempo promedio. Esto es lo que mostramos en el informe.

grupos = sorted(set(f["grupo_instancias"] for f in filas_detalle))

filas_resumen = []
for rcl in RCL_VALUES:
    for iters in ITERS_VALUES:
        fila_resumen = {"rcl_size": rcl, "n_iters": iters}

        subset_total = [f for f in filas_detalle if f["rcl_size"] == rcl and f["n_iters"] == iters]
        fila_resumen["tiempo_promedio"] = round(
            statistics.mean(f["tiempo"] for f in subset_total), 4
        )

        for grupo in grupos:
            subset_grupo = [f for f in subset_total if f["grupo_instancias"] == grupo]
            columna = f"gap_pct_{grupo.replace(' ', '_')}"
            fila_resumen[columna] = round(
                statistics.mean(f["gap_pct"] for f in subset_grupo), 4
            )

        filas_resumen.append(fila_resumen)

columnas_resumen = ["rcl_size", "n_iters", "tiempo_promedio"] + [f"gap_pct_{g.replace(' ', '_')}" for g in grupos]
with open(CSV_RESUMEN, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=columnas_resumen)
    writer.writeheader()
    writer.writerows(filas_resumen)

print(f"Resumen guardado en: {CSV_RESUMEN}")