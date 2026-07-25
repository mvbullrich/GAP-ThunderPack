import random

# =============================================================================
# LECTURA Y ESCRITURA DE ARCHIVOS
# =============================================================================

def leer_archivo(archivo):
    """
    Lee una instancia del GAP desde un archivo de texto plano.
 
    El formato del archivo es:
        - Primera línea: m n (número de depósitos y vendedores)
        - Siguientes m filas: matriz de distancias (distancia[i][j] = distancia del vendedor j al depósito i)
        - Siguientes m filas: matriz de demandas (demanda[i][j] = capacidad consumida si j se asigna a i)
        - Última fila: capacidades máximas de cada depósito
 
    Retorna:
        num_depositos, num_vendedores, distancia, demanda, capacidad
    """

    with open(archivo) as f:
        numeros = f.read().split()   # leemos todo y separamos por espacios/saltos de línea

    pos = 0   # posición actual en la lista de números

    num_depositos  = int(numeros[pos]); pos += 1
    num_vendedores = int(numeros[pos]); pos += 1

    # Bloque de distancias: una fila por depósito
    distancia = []
    for i in range(num_depositos):
        fila = [float(numeros[pos + j]) for j in range(num_vendedores)]
        distancia.append(fila)
        pos += num_vendedores

    # Bloque de demandas: una fila por depósito
    demanda = []
    for i in range(num_depositos):
        fila = [float(numeros[pos + j]) for j in range(num_vendedores)]
        demanda.append(fila)
        pos += num_vendedores

    # Capacidades: un número por depósito
    capacidad = [float(numeros[pos + i]) for i in range(num_depositos)]

    return num_depositos, num_vendedores, distancia, demanda, capacidad


def guardar_solucion(asignacion, num_depositos, archivo):
    """
    Guarda la solución en el archivo de salida.
 
    El formato de salida es una línea por depósito, con los índices de los
    vendedores asignados separados por espacios, numerados desde 1.
 
    Internamente los vendedores están numerados desde 0, por eso se suma 1
    al guardar (como pide el enunciado).
    """
    with open(archivo, 'w') as f:
        for i in range(num_depositos):
            vendedores_en_este_deposito = [v + 1 for v in asignacion[i]]
            f.write(' '.join(map(str, vendedores_en_este_deposito)) + '\n')



# =============================================================================
# HEURÍSTICAS CONSTRUCTIVAS
# =============================================================================
 
def primer_heuristica(input, output):
    """
    Heurística constructiva por diferencia (Regret).
 
    Idea: priorizar a los vendedores que más se perjudicarían si no pudieran
    ir a su depósito más cercano. Para eso, calculamos la diferencia entre
    la distancia al 2do depósito más cercano y al 1ro. Cuanto mayor la
    diferencia, más urgente es asignar a ese vendedor primero.
 
    Pasos:
        1. Para cada vendedor, ordenar los depósitos de más cercano a más lejano
           y calcular la diferencia entre el 1ro y 2do más cercano.
        2. Ordenar los vendedores de mayor a menor diferencia.
        3. Asignar cada vendedor al depósito más cercano que tenga capacidad.
           Si ninguno tiene capacidad, el vendedor queda sin asignar.
    """
    num_depositos, num_vendedores, distancia, demanda, capacidad = leer_archivo(input)

    vendedores_ordenados = []

    for vendedor in range(num_vendedores):
        # Ordenamos los depósitos por distancia a este vendedor
        distancias_ordenadas = []
        for deposito in range(num_depositos):
            distancias_ordenadas.append((distancia[deposito][vendedor], deposito))
        distancias_ordenadas.sort()

        # La diferencia mide cuánto pierde el vendedor si no va a su 1ra opción
        diferencia = distancias_ordenadas[1][0] - distancias_ordenadas[0][0]

        # Guardamos: (diferencia, nro de vendedor, lista ordenada de (distancia, depósito))
        vendedores_ordenados.append((diferencia, vendedor, distancias_ordenadas))

    # Ordenamos de mayor a menor diferencia: los más "urgentes" primero
    vendedores_ordenados.sort(reverse=True)

    asignacion = [[] for _ in range(num_depositos)] # solución vacía
    capacidad_restante = capacidad.copy() # capacidad disponible por depósito

    for i in range(num_vendedores):
        distancias_vendedor = vendedores_ordenados[i][2]
        vendedor = vendedores_ordenados[i][1]

        # Recorremos los depósitos de más cercano a más lejano
        for distancia, deposito in distancias_vendedor:
            demanda_vendedor = demanda[deposito][vendedor]

            # Asignamos al primer depósito que tenga capacidad suficiente
            if capacidad_restante[deposito]>=demanda_vendedor:
                asignacion[deposito].append(vendedor)
                capacidad_restante[deposito] = capacidad_restante[deposito] - demanda_vendedor
                break

    guardar_solucion(asignacion, num_depositos, output)


def heuristica_global_minimo(input, output):
    """
    Heurística constructiva de mínimo global.
 
    Idea: generar todos los pares (depósito, vendedor) posibles con su costo,
    ordenarlos de menor a mayor distancia, y asignar cada par en ese orden
    siempre que el vendedor no haya sido asignado aún y el depósito tenga
    capacidad suficiente.
 
    Esto garantiza que las asignaciones de menor costo se hacen primero,
    a nivel global de toda la instancia.
    """
    # Se leen los datos
    num_depositos, num_vendedores, distancia, demanda, capacidad = leer_archivo(input)

    # Creamos la estructura, la lista de vendedores asignados a cada depósito
    asignacion = [[] for _ in range(num_depositos)]

    # Hacemos una copia de las capacidades restantes para ir actualizándolas
    capacidad_restante = capacidad.copy()

    vendedores_asignados = [False] * num_vendedores # para saber si ya fue asignado

    # Generamos todos los pares (distancia, depósito, vendedor)
    pares = []
    for deposito in range(num_depositos):
        for vendedor in range(num_vendedores):
            pares.append((distancia[deposito][vendedor], deposito, vendedor))

    # Ordenamos por distancia de menor a mayor
    pares.sort()

    # Recorremos de menor a mayor distancia
    for dist, deposito, vendedor in pares:

        # Si el vendedor ya fue asignado, lo saltamos
        if vendedores_asignados[vendedor]:
            continue

        demanda_vendedor = demanda[deposito][vendedor]
        
        # Si el depósito tiene capacidad suficiente, asignamos
        if capacidad_restante[deposito] >= demanda_vendedor:
            asignacion[deposito].append(vendedor)
            capacidad_restante[deposito] -= demanda_vendedor
            vendedores_asignados[vendedor] = True

    guardar_solucion(asignacion, num_depositos, output)



# =============================================================================
# OPERADORES DE BÚSQUEDA LOCAL
# =============================================================================

def relocate_first_improvement(asignacion, distancia, demanda, capacidad, num_vendedores):
    """
    Operador de búsqueda local: Relocate con estrategia First Improvement.
 
    Idea: intentar mover vendedores de a uno a un depósito más cercano.
    En cuanto se encuentra una mejora, se aplica y se reinicia la búsqueda.
 
    Opera en dos etapas por iteración:
        1. Busca vendedores ya asignados que puedan moverse a un depósito
           de menor distancia respetando la capacidad.
        2. Intenta asignar vendedores que quedaron sin asignar, dirigiéndolos
           al depósito más cercano con capacidad disponible.
 
    El algoritmo termina cuando ninguna de las dos etapas encuentra mejoras.
    """
    num_depositos = len(asignacion)

    # calculamos la capacidad usada inicial de cada depósito
    capacidad_usada = []
    for i in range(num_depositos):
        usado = sum(demanda[i][v] for v in asignacion[i])
        capacidad_usada.append(usado)

    mejoro = True
    while mejoro:
        mejoro = False

        # Parte 1:  mover vendedores ya asignados a un depósito mejor
        for deposito_origen in range(num_depositos):
            for vendedor in list(asignacion[deposito_origen]):
                for deposito_destino in range(num_depositos):
                    if deposito_origen == deposito_destino:
                        continue
                    
                    # Verificamos si el vendedor entra en el depósito destino
                    cabe = (capacidad_usada[deposito_destino] + demanda[deposito_destino][vendedor]) <= capacidad[deposito_destino]
                    
                    # Verificamos si el depósito destino es más cercano que el origen
                    mejora = distancia[deposito_destino][vendedor] < distancia[deposito_origen][vendedor]
                    
                    if cabe and mejora:
                        # Movemos el vendedor al depósito destino
                        asignacion[deposito_origen].remove(vendedor)
                        asignacion[deposito_destino].append(vendedor)
                        capacidad_usada[deposito_destino] += demanda[deposito_destino][vendedor]
                        capacidad_usada[deposito_origen] -= demanda[deposito_origen][vendedor]
                        mejoro = True
                        break # First Improvement: reiniciamos la búsqueda
                if mejoro:
                    break
            if mejoro:
                break

        # Parte 2: intentar asignar vendedores que quedaron sin asignar
        asignados = set(v for dep in asignacion for v in dep)
        no_asignados = [v for v in range(num_vendedores) if v not in asignados]

        for vendedor in no_asignados:
            # Ordenamos los depósitos de más cercano a más lejano para este vendedor
            depositos_por_distancia = sorted(range(num_depositos), key=lambda i: distancia[i][vendedor])
            for deposito in depositos_por_distancia:
                if capacidad_usada[deposito] + demanda[deposito][vendedor] <= capacidad[deposito]:
                    asignacion[deposito].append(vendedor)
                    capacidad_usada[deposito] += demanda[deposito][vendedor]
                    mejoro = True
                    break

    return asignacion


def swap_first_improvement(asignacion, distancia, demanda, capacidad, num_vendedores):
    """
    Operador de búsqueda local: Swap con estrategia First Improvement.
 
    Idea: evaluar intercambios entre pares de vendedores asignados a depósitos
    distintos. Un intercambio se aplica únicamente si reduce el costo total
    y si ambos depósitos siguen respetando su capacidad tras el intercambio.
 
    En cuanto se encuentra un intercambio válido, se aplica y se reinicia
    la búsqueda desde el principio (First Improvement).
 
    El algoritmo termina cuando no se encuentra ningún intercambio que mejore.
    """
    num_depositos = len(asignacion)

    cantidad_swaps = 0  # contador de swaps realizados (solo informativo, lo usamos en etapas de pruebas y verificación)

    # Calculamos la capacidad usada inicial de cada depósito
    capacidad_usada = []
    for deposito in range(num_depositos):
        usada = 0
        for vendedor in asignacion[deposito]:
            usada += demanda[deposito][vendedor]
        capacidad_usada.append(usada)

    # Mientras encontremos mejoras seguimos buscando swaps
    # Cuando se recorre toda la solución sin encontrar mejoras, el algoritmo termina
    mejoro = True
    while mejoro:
        mejoro = False

        # Recorremos todos los pares de vendedores en depósitos distintos
        for deposito1 in range(num_depositos):
            for vendedor1 in list(asignacion[deposito1]):
                for deposito2 in range(num_depositos):
                    if deposito1 == deposito2:
                        continue

                    for vendedor2 in list(asignacion[deposito2]):

                        # Costo actual: vendedor1 en deposito1, vendedor2 en deposito2
                        costo_actual = (
                            distancia[deposito1][vendedor1]
                            + distancia[deposito2][vendedor2]
                        )

                        # Calculamos el costo que tendría la solución si intercambiamos los vendedores
                        costo_nuevo = (
                            distancia[deposito1][vendedor2]
                            + distancia[deposito2][vendedor1]
                        )

                        # Hacemos el swap sólo si reduce el costo
                        hay_mejora = costo_nuevo < costo_actual

                        # Verificamos que deposito1 siga teniendo capacidad después del swap
                        cabe1 = (
                            capacidad_usada[deposito1]
                            - demanda[deposito1][vendedor1]
                            + demanda[deposito1][vendedor2]
                            <= capacidad[deposito1]
                        )

                        # Verificamos que deposito2 siga teniendo capacidad después del swap
                        cabe2 = (
                            capacidad_usada[deposito2]
                            - demanda[deposito2][vendedor2]
                            + demanda[deposito2][vendedor1]
                            <= capacidad[deposito2]
                        )

                        # Si el swap mejora la solución y respeta las restricciones de capacidad, lo aplicamos
                        if hay_mejora and cabe1 and cabe2:
                            cantidad_swaps += 1

                            # Intercambiamos los vendedores entre depósitos
                            asignacion[deposito1].remove(vendedor1)
                            asignacion[deposito2].remove(vendedor2)

                            asignacion[deposito1].append(vendedor2)
                            asignacion[deposito2].append(vendedor1)

                            # Actualizamos las capacidades usadas de ambos depósitos
                            capacidad_usada[deposito1] = (
                                capacidad_usada[deposito1]
                                - demanda[deposito1][vendedor1]
                                + demanda[deposito1][vendedor2]
                            )

                            capacidad_usada[deposito2] = (
                                capacidad_usada[deposito2]
                                - demanda[deposito2][vendedor2]
                                + demanda[deposito2][vendedor1]
                            )

                            # First Improvement:
                            # apenas encontramos una mejora, la aplicamos y volvemos a empezar la búsqueda desde cero
                            mejoro = True
                            break

                    if mejoro:
                        break

                if mejoro:
                    break

            if mejoro:
                break

    return asignacion



# =============================================================================
# VND Y METAHEURÍSTICA
# =============================================================================

def calcular_costo(asignacion, distancia, num_vendedores):
    """
    Calcula el costo total de una solución, incluyendo penalizaciones.
 
    El costo es la suma de distancias de todos los vendedores asignados,
    más una penalización de 3 * cmax por cada vendedor sin asignar,
    donde cmax es la distancia máxima posible en la instancia.
    """
    num_depositos = len(asignacion)
    asignados = set(v for dep in asignacion for v in dep)
    no_asignados = num_vendedores - len(asignados)
    cmax = max(distancia[i][j] for i in range(num_depositos) for j in range(len(distancia[0])))
    costo = sum(distancia[dep][v] for dep in range(num_depositos) for v in asignacion[dep])
    costo += no_asignados * 3 * cmax # penalización por vendedores sin asignar
    return costo


def vnd(asignacion, distancia, demanda, capacidad, num_vendedores):
    """
    Variable Neighborhood Descent (VND).
 
    Combina Relocate y Swap de forma ordenada:
        - Empieza aplicando Relocate (k=0).
        - Si Relocate mejora, vuelve a empezar desde Relocate.
        - Si Relocate no mejora, pasa a Swap (k=1).
        - Si Swap mejora, vuelve a empezar desde Relocate.
        - Si Swap tampoco mejora, el algoritmo termina.
 
    La idea es que lo que Relocate no puede mejorar moviendo vendedores
    de a uno, a veces Swap lo puede resolver intercambiando dos a la vez.
    """
    k = 0
    operadores = [relocate_first_improvement, swap_first_improvement]
 
    while k < len(operadores):
        costo_actual = calcular_costo(asignacion, distancia, num_vendedores)
 
        # Aplicamos el operador actual
        asignacion_nueva = operadores[k](
            asignacion,
            distancia,
            demanda,
            capacidad,
            num_vendedores
        )
 
        costo_nuevo = calcular_costo(asignacion_nueva, distancia, num_vendedores)
 
        if costo_nuevo < costo_actual:
            # Hubo mejora: actualizamos la solución y volvemos a Relocate
            asignacion = asignacion_nueva
            k = 0
        else:
            # No hubo mejora: pasamos al siguiente operador
            k += 1
 
    return asignacion


def primer_heuristica_randomizado(num_depositos, num_vendedores, distancia, demanda, capacidad, rcl_size=3):
    """
    Versión aleatorizada de la heurística por diferencia, usada en GRASP.
 
    Igual que primer_heuristica, pero en vez de asignar siempre al depósito
    más cercano, construye una Lista Restringida de Candidatos (RCL) con los
    rcl_size depósitos más cercanos con capacidad disponible, y elige uno
    al azar. Esto introduce diversidad en las soluciones generadas.
 
    Parámetros:
        rcl_size: cantidad máxima de candidatos en la RCL (por defecto 3)
    """
    vendedores_ordenados = []
    for vendedor in range(num_vendedores):
        # Ordenamos los depósitos de más cercano a más lejano para este vendedor
        distancias_ordenadas = sorted(
            [(distancia[deposito][vendedor], deposito) for deposito in range(num_depositos)]
        )
        diferencia = distancias_ordenadas[1][0] - distancias_ordenadas[0][0]
        vendedores_ordenados.append((diferencia, vendedor, distancias_ordenadas))

    # Ordenamos de mayor a menor diferencia: los más urgentes primero
    vendedores_ordenados.sort(reverse=True)

    asignacion = [[] for _ in range(num_depositos)]
    capacidad_restante = capacidad.copy()

    for _, vendedor, distancias_vendedor in vendedores_ordenados:
        # Construimos la RCL: los rcl_size depósitos más cercanos con capacidad
        rcl = []
        for dist, deposito in distancias_vendedor:
            if capacidad_restante[deposito] >= demanda[deposito][vendedor]:
                rcl.append(deposito)
            if len(rcl) == rcl_size:
                break

        if rcl:
            # Elegimos uno al azar de la RCL (en lugar de siempre el más cercano)
            deposito_elegido = random.choice(rcl)
            asignacion[deposito_elegido].append(vendedor)
            capacidad_restante[deposito_elegido] -= demanda[deposito_elegido][vendedor]

    return asignacion


def metaheuristica(input, output, n_iters=20, rcl_size=3):
    """
    Metaheurística GRASP + VND.
 
    En cada iteración:
        1. Construye una solución aleatoria usando primer_heuristica_randomizado
           con una RCL de tamaño rcl_size.
        2. Mejora esa solución aplicando VND.
        3. Si la solución mejorada es mejor que la mejor encontrada hasta ahora,
           la guarda.
 
    Al final guarda la mejor solución encontrada en todas las iteraciones.
 
    Parámetros:
        n_iters  : cantidad de iteraciones de GRASP (por defecto 20)
        rcl_size : tamaño de la lista restringida de candidatos (por defecto 3)
 
    Los valores por defecto fueron seleccionados mediante el proceso de tuning
    en tunning.py.
    """
    num_depositos, num_vendedores, distancia, demanda, capacidad = leer_archivo(input)

    mejor_costo = float('inf')
    mejor_asignacion = None

    for _ in range(n_iters):
        # Fase constructiva: solución aleatoria basada en la heurística por diferencia
        asignacion = primer_heuristica_randomizado(num_depositos, num_vendedores, distancia, demanda, capacidad, rcl_size)
        
        # Fase de mejora: aplicamos VND sobre la solución construida
        asignacion = vnd(asignacion, distancia, demanda, capacidad, num_vendedores)

        costo = calcular_costo(asignacion, distancia, num_vendedores)

        # Guardamos la mejor solución encontrada hasta ahora
        if costo < mejor_costo:
            mejor_costo = costo
            mejor_asignacion = [dep[:] for dep in asignacion] # copia profunda

    guardar_solucion(mejor_asignacion, num_depositos, output)


