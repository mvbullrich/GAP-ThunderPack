import os
import csv
import time
from main import (
    primer_heuristica,
    heuristica_global_minimo,
    metaheuristica,
    leer_archivo,
    relocate_first_improvement,
    swap_first_improvement,
    guardar_solucion,
)

# Rutas
BASE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(BASE, "..", "src", "instances")

# Cada grupo de instancias tiene un nombre para mostrar y su path correspondiente
GRUPOS_INSTANCIAS = {
    "gap_a": ("Gap A", os.path.join(SRC, "gap", "gap_a")),
    "gap_b": ("Gap B", os.path.join(SRC, "gap", "gap_b")),
    "gap_e": ("Gap E", os.path.join(SRC, "gap", "gap_e")),
}

PATH_REAL  = os.path.join(SRC, "real", "real_instance")
OUTPUT_DIR = os.path.join(BASE, "..", "src", "outputs")
CSV_SALIDA = os.path.join(OUTPUT_DIR, "resultados.csv")

os.makedirs(OUTPUT_DIR, exist_ok=True)

COLUMNAS = [
    "instancia",
    "grupo_instancias",
    "heuristica",
    "operador_bl",
    "costo",
    "asignados",
    "no_asignados",
    "num_vendedores",
    "tiempo",
]

# Nombres para mostrar en pantalla y guardar en el CSV.
# (la heurística "primer_heuristica" ordena a los vendedores según la diferencia
#  entre su 1ra y 2da menor distancia, y asigna al depósito más cercano disponible)
NOMBRE_HEURISTICA_DIFERENCIA = "Heurística por diferencia"
NOMBRE_HEURISTICA_GLOBAL     = "Mínimo global"

NOMBRE_OPERADOR_NINGUNO   = "Ningun operador de BL"
NOMBRE_OPERADOR_RELOCATE  = "Relocate"
NOMBRE_OPERADOR_SWAP      = "Swap"


# Funciones auxiliares

def analizar_asignacion(asignacion_0based, distancia, num_vendedores):
    """Dado el estado actual de la asignación, devuelve costo total, cantidad de asignados y no asignados."""
    num_depositos = len(asignacion_0based)
    cmax = max(distancia[i][j] for i in range(num_depositos) for j in range(num_vendedores))

    asignados_set = set(v for dep in asignacion_0based for v in dep)
    asignados    = len(asignados_set)
    no_asignados = num_vendedores - asignados

    costo = sum(
        distancia[dep][v]
        for dep in range(num_depositos)
        for v in asignacion_0based[dep]
    )
    costo += no_asignados * 3 * cmax  # penalización por vendedores sin asignar

    return costo, asignados, no_asignados


def leer_asignacion_desde_archivo(path_output, num_depositos):
    """Lee el archivo de output y devuelve la asignación como listas de vendedores por depósito."""
    asignacion = []
    with open(path_output) as f:
        for linea in f:
            vendedores = [v - 1 for v in map(int, linea.split())]
            asignacion.append(vendedores)
    # si hay depósitos sin vendedores al final, los completamos con listas vacías
    while len(asignacion) < num_depositos:
        asignacion.append([])
    return asignacion


# Funciones que corren un método y devuelven una fila CSV

def correr_y_registrar(
    nombre_instancia, nombre_grupo,
    path_input, path_output,
    heuristica_fn, nombre_heuristica,
    busqueda_local_fn=None, nombre_bl=NOMBRE_OPERADOR_NINGUNO,
):
    num_depositos, num_vendedores, distancia, demanda, capacidad = leer_archivo(path_input)

    # fase constructiva: corremos la heurística y medimos su tiempo
    t0 = time.time()
    heuristica_fn(path_input, path_output)
    tiempo_construccion = time.time() - t0

    asignacion = leer_asignacion_desde_archivo(path_output, num_depositos)

    if busqueda_local_fn is None:
        # sin búsqueda local: el costo es el de la heurística constructiva directamente
        costo, asignados, no_asignados = analizar_asignacion(asignacion, distancia, num_vendedores)
        tiempo_total = tiempo_construccion
    else:
        # fase de mejora: aplicamos el operador de búsqueda local y sumamos su tiempo
        t1 = time.time()
        asignacion = busqueda_local_fn(asignacion, distancia, demanda, capacidad, num_vendedores)
        tiempo_bl = time.time() - t1
        tiempo_total = tiempo_construccion + tiempo_bl

        guardar_solucion(asignacion, num_depositos, path_output)
        costo, asignados, no_asignados = analizar_asignacion(asignacion, distancia, num_vendedores)

    fila = {
        "instancia":        nombre_instancia,
        "grupo_instancias": nombre_grupo,
        "heuristica":       nombre_heuristica,
        "operador_bl":      nombre_bl,
        "costo":            round(costo, 4),
        "asignados":        asignados,
        "no_asignados":     no_asignados,
        "num_vendedores":   num_vendedores,
        "tiempo":           round(tiempo_total, 4),
    }

    print(
        f"[{nombre_grupo}] {nombre_instancia} | {nombre_heuristica} + {nombre_bl} "
        f"-> Costo={costo:.0f}, Asignados={asignados}/{num_vendedores}, Tiempo={tiempo_total:.2f}s"
    )
    return fila


def correr_metaheuristica_y_registrar(
    nombre_instancia, nombre_grupo,
    path_input, path_output,
    n_iters, rcl_size,
):
    num_depositos, num_vendedores, distancia, demanda, capacidad = leer_archivo(path_input)

    # la metaheurística incluye construcción + VND internamente, medimos todo junto
    t0 = time.time()
    metaheuristica(path_input, path_output, n_iters=n_iters, rcl_size=rcl_size)
    tiempo_total = time.time() - t0

    asignacion = leer_asignacion_desde_archivo(path_output, num_depositos)
    costo, asignados, no_asignados = analizar_asignacion(asignacion, distancia, num_vendedores)

    nombre_heuristica = f"Metaheurística (iters={n_iters}, rcl={rcl_size})"

    fila = {
        "instancia":        nombre_instancia,
        "grupo_instancias": nombre_grupo,
        "heuristica":       nombre_heuristica,
        "operador_bl":      "VND",
        "costo":            round(costo, 4),
        "asignados":        asignados,
        "no_asignados":     no_asignados,
        "num_vendedores":   num_vendedores,
        "tiempo":           round(tiempo_total, 4),
    }

    print(
        f"[{nombre_grupo}] {nombre_instancia} | {nombre_heuristica} "
        f"-> Costo={costo:.0f}, Asignados={asignados}/{num_vendedores}, Tiempo={tiempo_total:.2f}s"
    )
    return fila




# Experimentación

filas = []

#  Grupos Gap A, Gap B, Gap E 
for clave, (nombre_grupo, path_carpeta) in GRUPOS_INSTANCIAS.items():
    print(f"\n{'='*60}")
    print(f"  Grupo de instancias: {nombre_grupo}")
    print(f"{'='*60}")

    for archivo in sorted(os.listdir(path_carpeta)):
        path_input  = os.path.join(path_carpeta, archivo)
        nombre_inst = f"{clave}_{archivo}"
        base_out    = os.path.join(OUTPUT_DIR, nombre_inst)

        print(f"\n--- {nombre_inst} ---")

        # 1. Heurística por diferencia, sin búsqueda local
        filas.append(correr_y_registrar(
            nombre_inst, nombre_grupo, path_input,
            f"{base_out}_diferencia.txt",
            primer_heuristica, NOMBRE_HEURISTICA_DIFERENCIA,
        ))

        # 2. Heurística por diferencia + Relocate
        filas.append(correr_y_registrar(
            nombre_inst, nombre_grupo, path_input,
            f"{base_out}_diferencia_relocate.txt",
            primer_heuristica, NOMBRE_HEURISTICA_DIFERENCIA,
            relocate_first_improvement, NOMBRE_OPERADOR_RELOCATE,
        ))

        # 3. Heurística por diferencia + Swap
        filas.append(correr_y_registrar(
            nombre_inst, nombre_grupo, path_input,
            f"{base_out}_diferencia_swap.txt",
            primer_heuristica, NOMBRE_HEURISTICA_DIFERENCIA,
            swap_first_improvement, NOMBRE_OPERADOR_SWAP,
        ))

        # 4. Mínimo global, sin búsqueda local
        filas.append(correr_y_registrar(
            nombre_inst, nombre_grupo, path_input,
            f"{base_out}_global.txt",
            heuristica_global_minimo, NOMBRE_HEURISTICA_GLOBAL,
        ))

        # 5. Mínimo global + Relocate
        filas.append(correr_y_registrar(
            nombre_inst, nombre_grupo, path_input,
            f"{base_out}_global_relocate.txt",
            heuristica_global_minimo, NOMBRE_HEURISTICA_GLOBAL,
            relocate_first_improvement, NOMBRE_OPERADOR_RELOCATE,
        ))

        # 6. Mínimo global + Swap
        filas.append(correr_y_registrar(
            nombre_inst, nombre_grupo, path_input,
            f"{base_out}_global_swap.txt",
            heuristica_global_minimo, NOMBRE_HEURISTICA_GLOBAL,
            swap_first_improvement, NOMBRE_OPERADOR_SWAP,
        ))

        # 7. GRASP+VND (configuración elegida tras el tuning)
        filas.append(correr_metaheuristica_y_registrar(
            nombre_inst, nombre_grupo, path_input,
            f"{base_out}_metaheuristica.txt",
            n_iters=20, rcl_size=3,
        ))




#  Instancia real 
print(f"\n{'='*60}")
print("  Grupo de instancias: Real")
print(f"{'='*60}\n")

base_out_real = os.path.join(OUTPUT_DIR, "real")

# corremos los mismos 7 métodos sobre la instancia real de ThunderPack
filas.append(correr_y_registrar(
    "real_instance", "Real", PATH_REAL,
    f"{base_out_real}_diferencia.txt",
    primer_heuristica, NOMBRE_HEURISTICA_DIFERENCIA,
))

filas.append(correr_y_registrar(
    "real_instance", "Real", PATH_REAL,
    f"{base_out_real}_diferencia_relocate.txt",
    primer_heuristica, NOMBRE_HEURISTICA_DIFERENCIA,
    relocate_first_improvement, NOMBRE_OPERADOR_RELOCATE,
))

filas.append(correr_y_registrar(
    "real_instance", "Real", PATH_REAL,
    f"{base_out_real}_diferencia_swap.txt",
    primer_heuristica, NOMBRE_HEURISTICA_DIFERENCIA,
    swap_first_improvement, NOMBRE_OPERADOR_SWAP,
))

filas.append(correr_y_registrar(
    "real_instance", "Real", PATH_REAL,
    f"{base_out_real}_global.txt",
    heuristica_global_minimo, NOMBRE_HEURISTICA_GLOBAL,
))

filas.append(correr_y_registrar(
    "real_instance", "Real", PATH_REAL,
    f"{base_out_real}_global_relocate.txt",
    heuristica_global_minimo, NOMBRE_HEURISTICA_GLOBAL,
    relocate_first_improvement, NOMBRE_OPERADOR_RELOCATE,
))

filas.append(correr_y_registrar(
    "real_instance", "Real", PATH_REAL,
    f"{base_out_real}_global_swap.txt",
    heuristica_global_minimo, NOMBRE_HEURISTICA_GLOBAL,
    swap_first_improvement, NOMBRE_OPERADOR_SWAP,
))


filas.append(correr_metaheuristica_y_registrar(
    "real_instance", "Real", PATH_REAL,
    f"{base_out_real}_metaheuristica.txt",
    n_iters=20, rcl_size=3,
))




# Guardar CSV 
with open(CSV_SALIDA, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=COLUMNAS)
    writer.writeheader()
    writer.writerows(filas)

print(f"\nCSV guardado en: {CSV_SALIDA}")
print(f"{len(filas)} filas escritas.")