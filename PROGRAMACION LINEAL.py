import os
import matplotlib.pyplot as plt
import numpy as np
from texttable import Texttable
import itertools

def mostrar_tabla_simplex(tabla, variables_basicas, variables_no_basicas, iteracion):
    print(f"\n--- Iteración {iteracion} ---")
    
    t = Texttable()
    t.set_deco(Texttable.HEADER | Texttable.VLINES)
    
    headers = ['Base'] + [f'x{i+1}' for i in range(len(variables_no_basicas))] + ['LD']
    t.header(headers)
    
    for i in range(len(tabla) - 1):
        fila = [variables_basicas[i]] + [f'{tabla[i][j]:.2f}' for j in range(len(tabla[i]))]
        t.add_row(fila)
    
    fila_z = ['Z'] + [f'{tabla[-1][j]:.2f}' for j in range(len(tabla[-1]))]
    t.add_row(fila_z)
    
    print(t.draw())
    print(f"Variables básicas: {variables_basicas}")
    print(f"Variables no básicas: {variables_no_basicas}")

def metodo_simplex():
    os.system("cls")
    print("===== PROGRAMACIÓN LINEAL - MÉTODO SIMPLEX =====")
    
    print("\n--- TIPO DE OPTIMIZACIÓN ---")
    while True:
        tipo_opt = input("¿Quieres maximizar (mx) o minimizar (mn)?: ").lower()
        if tipo_opt in ['mx', 'maximizar', 'max']:
            es_maximizar = True
            print("Optimización: MAXIMIZAR")
            break
        elif tipo_opt in ['mn', 'minimizar', 'min']:
            es_maximizar = False
            print("Optimización: MINIMIZAR")
            break
        else:
            print("Por favor, ingresa 'mx' para maximizar o 'mn' para minimizar")
    
    print("\n--- FUNCIÓN OBJETIVO ---")
    if es_maximizar:
        print("Forma: Maximizar Z = c1*x1 + c2*x2 + ... + cn*xn")
    else:
        print("Forma: Minimizar Z = c1*x1 + c2*x2 + ... + cn*xn")
        
    num_variables = int(input("Número de variables de decisión: "))
    
    coeficientes_obj = []
    for i in range(num_variables):
        coef = float(input(f"Coeficiente c{i+1}: "))
        coeficientes_obj.append(coef)
    
    print("\n--- RESTRICCIONES ---")
    num_restricciones = int(input("Número de restricciones: "))
    
    restricciones = []
    for i in range(num_restricciones):
        print(f"\nRestricción {i+1}:")
        coeficientes = []
        for j in range(num_variables):
            coef = float(input(f"Coeficiente a{i+1}{j+1}: "))
            coeficientes.append(coef)
        
        tipo = input("Tipo de desigualdad (<=, >=, =): ")
        lado_derecho = float(input("Lado derecho (b): "))
        
        restricciones.append({
            'coeficientes': coeficientes,
            'tipo': tipo,
            'ld': lado_derecho
        })
    
    print("\n--- FORMULACIÓN DEL PROBLEMA ---")
    if es_maximizar:
        print("Maximizar Z = ", end="")
    else:
        print("Minimizar Z = ", end="")
        
    for i in range(num_variables):
        print(f"{coeficientes_obj[i]}*x{i+1}", end="")
        if i < num_variables - 1:
            print(" + ", end="")
    print()
    
    for i, rest in enumerate(restricciones):
        print("Sujeto a: ", end="")
        for j in range(num_variables):
            print(f"{rest['coeficientes'][j]}*x{j+1}", end="")
            if j < num_variables - 1:
                print(" + ", end="")
        print(f" {rest['tipo']} {rest['ld']}")
    
    print("x1, x2, ..., xn ≥ 0")
    
    print("\n--- FORMA ESTÁNDAR ---")
    
    num_variables_total = num_variables
    variables_holgura = 0
    variables_artificiales = 0
    
    for rest in restricciones:
        if rest['tipo'] == '<=':
            variables_holgura += 1
        elif rest['tipo'] == '>=':
            variables_holgura += 1
            variables_artificiales += 1
        else:
            variables_artificiales += 1
    
    filas_tabla = num_restricciones + 1
    columnas_tabla = num_variables + variables_holgura + variables_artificiales + 1
    
    tabla = np.zeros((filas_tabla, columnas_tabla))
    
    idx_holgura = 0
    idx_artificial = 0
    variables_basicas = []
    variables_no_basicas = [f'x{i+1}' for i in range(num_variables)]
    
    for i, rest in enumerate(restricciones):
        for j in range(num_variables):
            tabla[i][j] = rest['coeficientes'][j]
        
        if rest['tipo'] == '<=':
            tabla[i][num_variables + idx_holgura] = 1
            variables_basicas.append(f's{idx_holgura+1}')
            variables_no_basicas.append(f's{idx_holgura+1}')
            idx_holgura += 1
        elif rest['tipo'] == '>=':
            tabla[i][num_variables + idx_holgura] = -1
            tabla[i][num_variables + variables_holgura + idx_artificial] = 1
            variables_basicas.append(f'a{idx_artificial+1}')
            variables_no_basicas.append(f's{idx_holgura+1}')
            variables_no_basicas.append(f'a{idx_artificial+1}')
            idx_holgura += 1
            idx_artificial += 1
        else:
            tabla[i][num_variables + variables_holgura + idx_artificial] = 1
            variables_basicas.append(f'a{idx_artificial+1}')
            variables_no_basicas.append(f'a{idx_artificial+1}')
            idx_artificial += 1
        
        tabla[i][-1] = rest['ld']
    
    for j in range(num_variables):
        if es_maximizar:
            tabla[-1][j] = -coeficientes_obj[j]
        else:
            tabla[-1][j] = coeficientes_obj[j]
    
    print("\n--- TABLA SIMPLEX INICIAL ---")
    mostrar_tabla_simplex(tabla, variables_basicas, variables_no_basicas, 1)
    
    iteracion = 1
    max_iteraciones = 10
    
    while iteracion <= max_iteraciones:
        if es_maximizar:
            optimal = all(tabla[-1][j] >= -1e-6 for j in range(len(tabla[-1]) - 1))
        else:
            optimal = all(tabla[-1][j] <= 1e-6 for j in range(len(tabla[-1]) - 1))
        
        if optimal:
            print("\n*** SOLUCIÓN ÓPTIMA ENCONTRADA ***")
            break
        
        if es_maximizar:
            col_pivote = np.argmin(tabla[-1][:-1])
        else:
            col_pivote = np.argmax(tabla[-1][:-1])
        
        if all(tabla[i][col_pivote] <= 1e-6 for i in range(len(tabla) - 1)):
            print("\n*** EL PROBLEMA NO ESTÁ ACOTADO ***")
            break
        
        ratios = []
        for i in range(len(tabla) - 1):
            if tabla[i][col_pivote] > 1e-6:
                ratio = tabla[i][-1] / tabla[i][col_pivote]
                ratios.append(ratio)
            else:
                ratios.append(float('inf'))
        
        fila_pivote = np.argmin(ratios)
        
        print(f"\nVariable que entra: {variables_no_basicas[col_pivote]}")
        print(f"Variable que sale: {variables_basicas[fila_pivote]}")
        print(f"Elemento pivote: {tabla[fila_pivote][col_pivote]:.2f}")
        
        variable_entra = variables_no_basicas[col_pivote]
        variable_sale = variables_basicas[fila_pivote]
        
        variables_basicas[fila_pivote] = variable_entra
        
        elemento_pivote = tabla[fila_pivote][col_pivote]
        
        tabla[fila_pivote] = tabla[fila_pivote] / elemento_pivote
        
        for i in range(len(tabla)):
            if i != fila_pivote:
                factor = tabla[i][col_pivote]
                tabla[i] = tabla[i] - factor * tabla[fila_pivote]
        
        mostrar_tabla_simplex(tabla, variables_basicas, variables_no_basicas, iteracion + 1)
        
        iteracion += 1
    
    print("\n--- SOLUCIÓN FINAL ---")
    solucion = {}
    for i, var in enumerate(variables_basicas):
        if var.startswith('x'):
            idx = int(var[1:]) - 1
            solucion[var] = tabla[i][-1]
    
    for i in range(num_variables):
        var = f'x{i+1}'
        if var in solucion:
            print(f"{var} = {solucion[var]:.2f}")
        else:
            print(f"{var} = 0.00")
    
    z_optimo = tabla[-1][-1]
    if not es_maximizar:
        z_optimo = -z_optimo
    
    print(f"Z óptimo = {z_optimo:.2f}")
    
    input("\nPresiona Enter para continuar...")

def metodo_grafico():
    os.system("cls")
    print("===== PROGRAMACIÓN LINEAL - MÉTODO GRÁFICO =====")
    
    print("\n--- TIPO DE OPTIMIZACIÓN ---")
    while True:
        tipo_opt = input("¿Quieres maximizar (mx) o minimizar (mn)?: ").lower()
        if tipo_opt in ['mx', 'maximizar', 'max']:
            es_maximizar = True
            print("Optimización: MAXIMIZAR")
            break
        elif tipo_opt in ['mn', 'minimizar', 'min']:
            es_maximizar = False
            print("Optimización: MINIMIZAR")
            break
        else:
            print("Por favor, ingresa 'mx' para maximizar o 'mn' para minimizar")
    
    print(f"\nFUNCIÓN OBJETIVO: Z = x1 + x2")
    x1_obj = float(input("Ingresa el coeficiente de la función objetivo para x1: "))
    x2_obj = float(input("Ingresa el coeficiente de la función objetivo para x2: "))
    
    R3 = int(input("¿Cuántas restricciones tendrás?: "))
    
    restricciones = []
    for i in range(R3):
        print(f"\nRestricción {i+1}: Forma general -> a*x1 + b*x2 <= c")
        a = float(input(f"Coeficiente para X1: "))
        b = float(input(f"Coeficiente para X2: "))
        c = float(input(f"Valor en el lado derecho (c): "))
        restricciones.append((a, b, c))
    
    restricciones_formateadas = []
    for a, b, c in restricciones:
        restricciones_formateadas.append({
            'a': a,
            'b': b,
            'tipo': '<=',
            'c': c
        })
    
    vertices_posibles = set()
    ecuaciones = [{'a': r['a'], 'b': r['b'], 'c': r['c']} for r in restricciones_formateadas]
    
    for i, j in itertools.combinations(range(len(ecuaciones)), 2):
        eq1, eq2 = ecuaciones[i], ecuaciones[j]
        A = np.array([[eq1['a'], eq1['b']], [eq2['a'], eq2['b']]])
        b = np.array([eq1['c'], eq2['c']])
        
        try:
            solucion = np.linalg.solve(A, b)
            if solucion[0] >= -1e-6 and solucion[1] >= -1e-6:
                vertices_posibles.add((round(solucion[0], 6), round(solucion[1], 6)))
        except np.linalg.LinAlgError:
            continue
            
    for eq in ecuaciones:
        if eq['a'] != 0:
            x1 = eq['c'] / eq['a']
            if x1 >= -1e-6:
                vertices_posibles.add((round(x1, 6), 0.0))
        if eq['b'] != 0:
            x2 = eq['c'] / eq['b']
            if x2 >= -1e-6:
                vertices_posibles.add((0.0, round(x2, 6)))
    
    vertices_posibles.add((0.0, 0.0))

    vertices_factibles = []
    for vertice in vertices_posibles:
        x1, x2 = vertice
        es_factible = True
        for r in restricciones_formateadas:
            a, b, c, tipo_r = r['a'], r['b'], r['c'], r['tipo']
            valor_lado_izquierdo = a * x1 + b * x2
            if (tipo_r == '<=' and valor_lado_izquierdo > c + 1e-6):
                es_factible = False
                break
        if es_factible:
            vertices_factibles.append(vertice)

    tabla_vertices = []
    for x1, x2 in vertices_factibles:
        z_valor = x1_obj * x1 + x2_obj * x2
        tabla_vertices.append({'x1': x1, 'x2': x2, 'Z': z_valor})

    if es_maximizar:
        tabla_vertices.sort(key=lambda v: v['Z'], reverse=True)
        optimo = max(vertices_factibles, key=lambda p: x1_obj*p[0] + x2_obj*p[1])
        z_optimo = x1_obj*optimo[0] + x2_obj*optimo[1]
    else:
        tabla_vertices.sort(key=lambda v: v['Z'])
        optimo = min(vertices_factibles, key=lambda p: x1_obj*p[0] + x2_obj*p[1])
        z_optimo = x1_obj*optimo[0] + x2_obj*optimo[1]
    
    if vertices_factibles:
        print(f"\nPunto óptimo encontrado en: {optimo}")
        if es_maximizar:
            print(f"Valor máximo de Z: {z_optimo}")
        else:
            print(f"Valor mínimo de Z: {z_optimo}")
    else:
        print("\nNo se encontraron soluciones factibles.")
    
    fig, ax = plt.subplots(figsize=(12, 9))
    
    x_coords = [v[0] for v in vertices_factibles]
    y_coords = [v[1] for v in vertices_factibles]
    x_max = max(10, max(x_coords) * 1.2) if x_coords else 10
    y_max = max(10, max(y_coords) * 1.2) if y_coords else 10
    x = np.linspace(0, x_max, 400)
    
    colors = plt.cm.tab10(np.linspace(0, 1, len(restricciones_formateadas)))
    for i, r in enumerate(restricciones_formateadas):
        a, b, c, tipo_r = r['a'], r['b'], r['c'], r['tipo']
        if b != 0:
            y = (c - a * x) / b
            ax.plot(x, y, color=colors[i], linewidth=2, label=f'{a}x1 + {b}x2 {tipo_r} {c}')
        else:
            x_val = c / a
            ax.axvline(x=x_val, color=colors[i], linewidth=2, label=f'{a}x1 {tipo_r} {c}')
            
    if vertices_factibles:
        from scipy.spatial import ConvexHull
        points = np.array(vertices_factibles)
        if len(points) > 2:
            hull = ConvexHull(points)
            poly = plt.Polygon(points[hull.vertices], color='lightblue', alpha=0.5, label='Región Factible')
            ax.add_patch(poly)
        
        for i, (x1, x2) in enumerate(vertices_factibles):
            z_valor = x1_obj * x1 + x2_obj * x2
            ax.plot(x1, x2, 'ro', markersize=8)
            ax.annotate(f'V{i+1}\n({x1:.1f}, {x2:.1f})\nZ={z_valor:.1f}', 
                        (x1, x2), xytext=(5, 5), textcoords='offset points',
                        bbox=dict(boxstyle="round,pad=0.3", fc="yellow", alpha=0.7),
                        fontsize=8)
    
    if es_maximizar:
        titulo = f'Método Gráfico - Maximizar Z = {x1_obj}x1 + {x2_obj}x2'
    else:
        titulo = f'Método Gráfico - Minimizar Z = {x1_obj}x1 + {x2_obj}x2'
    
    ax.set_xlabel('x1', fontsize=12)
    ax.set_ylabel('x2', fontsize=12)
    ax.set_title(titulo, fontsize=14)
    ax.legend()
    ax.grid(True, alpha=0.3)
    ax.set_xlim(0, x_max)
    ax.set_ylim(0, y_max)
    
    plt.tight_layout()
    plt.show()
    
    input("\nPresiona Enter para volver al menú...")

def obtener_datos_granM():
    print("--Metodo de la Gran M--")
    print("Maximizar o Minimizar Z = x1 + x2 + x3")
    
    while True:
        tipo = input("\n¿Qué desea hacer? (maximizar/minimizar): ").lower()
        if tipo in ['maximizar', 'minimizar']:
            break
        print("Por favor, ingrese 'maximizar' o 'minimizar'.")
        
    print("\n-Funcion Objetivo 'Z'")
    c1 = float(input("Valor de x1 en la funcion objetivo: "))
    c2 = float(input("Valor de x2 en la funcion objetivo: "))
    c3 = float(input("Valor de x3 en la funcion objetivo: "))
    
    n_restricciones = int(input("\nNúmero de restricciones: "))
    restricciones = []
    
    for i in range(n_restricciones):
        print(f"\nRestriccion {i+1}:")
        a = float(input("Valor de x1: "))
        b = float(input("Valor de x2: "))
        c_val = float(input("Valor de x3: "))
        tipo_desigualdad = input("Tipo de desigualdad (<=, >=, =): ")
        d = float(input("Término independiente: "))
        
        restricciones.append({
            'a': a,
            'b': b,
            'c': c_val,
            'tipo': tipo_desigualdad,
            'd': d
        })
        
    return tipo, c1, c2, c3, restricciones

def construir_tabla_granM(tipo, c1, c2, c3, restricciones):
    
    M = 100
    n_variables = 3
    n_restricciones = len(restricciones)
    
    n_holguras = 0
    n_excesos = 0
    n_artificiales = 0
    
    for restriccion in restricciones:
        if restriccion['tipo'] == '<=':
            n_holguras += 1
        elif restriccion['tipo'] == '>=':
            n_excesos += 1
            n_artificiales += 1
        else:
            n_artificiales += 1
    
    n_columnas = 1 + n_variables + n_holguras + n_excesos + n_artificiales + 1
    n_filas = n_restricciones + 1
    
    tabla = np.zeros((n_filas, n_columnas))
    
    tabla[0, 0] = 1
    
    if tipo == 'maximizar':
        tabla[0, 1] = -c1
        tabla[0, 2] = -c2
        tabla[0, 3] = -c3
    else:
        tabla[0, 1] = c1
        tabla[0, 2] = c2
        tabla[0, 3] = c3
    
    col_actual = 4
    
    variables_holgura = []
    for i in range(n_holguras):
        variables_holgura.append(col_actual)
        col_actual += 1
    
    variables_exceso = []
    for i in range(n_excesos):
        variables_exceso.append(col_actual)
        col_actual += 1
    
    variables_artificiales = []
    for i in range(n_artificiales):
        variables_artificiales.append(col_actual)
        if tipo == 'maximizar':
            tabla[0, col_actual] = M
        else:
            tabla[0, col_actual] = -M
        col_actual += 1
    
    idx_holgura = 0
    idx_exceso = 0
    idx_artificial = 0
    
    for i, restriccion in enumerate(restricciones):
        fila = i + 1
        
        tabla[fila, 1] = restriccion['a']
        tabla[fila, 2] = restriccion['b']
        tabla[fila, 3] = restriccion['c']
        
        if restriccion['tipo'] == '<=':
            tabla[fila, variables_holgura[idx_holgura]] = 1
            idx_holgura += 1
            
        elif restriccion['tipo'] == '>=':
            tabla[fila, variables_exceso[idx_exceso]] = -1
            tabla[fila, variables_artificiales[idx_artificial]] = 1
            idx_exceso += 1
            idx_artificial += 1
            
        else:
            tabla[fila, variables_artificiales[idx_artificial]] = 1
            idx_artificial += 1
        
        tabla[fila, -1] = restriccion['d']
    
    return tabla, n_variables, n_holguras, n_excesos, n_artificiales, M

def eliminar_M_funcion_objetivo(tabla, n_variables, n_holguras, n_excesos, n_artificiales, tipo, M):
    
    filas_artificiales = []
    inicio_artificiales = 1 + n_variables + n_holguras + n_excesos
    
    for i in range(1, len(tabla)):
        for j in range(inicio_artificiales, inicio_artificiales + n_artificiales):
            if abs(tabla[i, j] - 1.0) < 1e-6:
                filas_artificiales.append((i, j))
                break
    
    operaciones = []
    for fila, col_artificial in filas_artificiales:
        if tipo == 'maximizar':
            factor = -M
        else:
            factor = M
        
        tabla[0] = tabla[0] + factor * tabla[fila]
        operaciones.append(f"F0 = F0 + ({factor}) × F{fila}")
    
    return tabla, operaciones

def mostrar_tabla_granM(tabla, iteracion, n_variables, n_holguras, n_excesos, n_artificiales, M, operaciones=None):
    print(f"\n{'-'*100}")
    print(f"Tabla Gran M - Iteracion {iteracion} (M = {M})")
    
    encabezados = ['Z']
    for i in range(n_variables):
        encabezados.append(f'x{i+1}')
    for i in range(n_holguras):
        encabezados.append(f's{i+1}')
    for i in range(n_excesos):
        encabezados.append(f'e{i+1}')
    for i in range(n_artificiales):
        encabezados.append(f'R{i+1}')
    encabezados.append('R')
    
    print("|", end="")
    for encabezado in encabezados:
        print(f" {encabezado:>10} |", end="")
    print()
    print("-" * (13 * len(encabezados) + 1))
    
    for i, fila in enumerate(tabla):
        print("|", end="")
        for j, valor in enumerate(fila):
            if abs(valor) >= M - 1:
                if abs(valor - M) < 1e-6:
                    print(f" {'M':>10} |", end="")
                elif abs(valor + M) < 1e-6:
                    print(f" {'-M':>10} |", end="")
                elif abs(valor) > M:
                    coef = valor / M
                    if coef == 1:
                        print(f" {'M':>10} |", end="")
                    elif coef == -1:
                        print(f" {'-M':>10} |", end="")
                    else:
                        print(f" {coef:.1f}M{'>10'} |", end="")
                else:
                    print(f" {valor:>10.2f} |", end="")
            else:
                print(f" {valor:>10.2f} |", end="")
        print()
    
    if operaciones:
        print(f"\nOperaciones realizadas:")
        for op in operaciones:
            print(f"  {op}")

def metodo_granM(tipo, c1, c2, c3, restricciones):
    
    tabla, n_variables, n_holguras, n_excesos, n_artificiales, M = construir_tabla_granM(tipo, c1, c2, c3, restricciones)
    iteracion = 0
    
    print("\n" + "="*80)
    print("TABLA INICIAL - ANTES DE ELIMINAR M")
    print("="*80)
    mostrar_tabla_granM(tabla, iteracion, n_variables, n_holguras, n_excesos, n_artificiales, M)
    
    if n_artificiales > 0:
        tabla, operaciones_eliminacion = eliminar_M_funcion_objetivo(
            tabla, n_variables, n_holguras, n_excesos, n_artificiales, tipo, M)
        
        print("\n" + "="*80)
        print("TABLA DESPUÉS DE ELIMINAR M DE LA FUNCIÓN OBJETIVO")
        print("="*80)
        mostrar_tabla_granM(tabla, "0-M", n_variables, n_holguras, n_excesos, n_artificiales, M, operaciones_eliminacion)
    
    historial_operaciones = []
    max_iteraciones = 10
    
    for iteracion in range(1, max_iteraciones + 1):
        print(f"\n--- Iteracion {iteracion} ---")
        
        inicio_artificiales = 1 + n_variables + n_holguras + n_excesos
        columnas_no_artificiales = list(range(1, inicio_artificiales))
        
        fila_objetivo_no_artificial = tabla[0, columnas_no_artificiales]
        
        if tipo == 'maximizar':
            valor_minimo_no_artificial = np.min(fila_objetivo_no_artificial)
            columna_pivote_idx_no_artificial = columnas_no_artificiales[np.argmin(fila_objetivo_no_artificial)]
        else:
            valor_maximo_no_artificial = np.max(fila_objetivo_no_artificial)
            columna_pivote_idx_no_artificial = columnas_no_artificiales[np.argmax(fila_objetivo_no_artificial)]
        
        if (tipo == 'maximizar' and valor_minimo_no_artificial < -1e-6) or \
           (tipo == 'minimizar' and valor_maximo_no_artificial > 1e-6):
            columna_pivote_idx = columna_pivote_idx_no_artificial
            if tipo == 'maximizar':
                valor_minimo = valor_minimo_no_artificial
            else:
                valor_minimo = valor_maximo_no_artificial
        else:
            fila_objetivo = tabla[0, 1:-1]
            
            if tipo == 'maximizar':
                columna_pivote_idx = np.argmin(fila_objetivo) + 1
                valor_minimo = np.min(fila_objetivo)
            else:
                columna_pivote_idx = np.argmax(fila_objetivo) + 1
                valor_minimo = np.max(fila_objetivo)
        
        if (tipo == 'maximizar' and valor_minimo >= -1e-6) or (tipo == 'minimizar' and valor_minimo <= 1e-6):
            print("Solución óptima encontrada")
            break
        
        print(f"Columna pivote: columna {columna_pivote_idx}")
        
        ratios = []
        for i in range(1, len(tabla)):
            if tabla[i, columna_pivote_idx] > 1e-6:
                ratio = tabla[i, -1] / tabla[i, columna_pivote_idx]
                if ratio >= -1e-6:
                    ratios.append((ratio, i))
        
        if not ratios:
            print("El problema es no acotado.")
            return None, None, None, None, None, None
        
        fila_pivote_idx = min(ratios, key=lambda x: x[0])[1]
        print(f"Fila pivote: fila {fila_pivote_idx}")
        
        elemento_pivote = tabla[fila_pivote_idx, columna_pivote_idx]
        print(f"Elemento pivote: {elemento_pivote:.4f}")
        
        operaciones_actuales = []
        
        if abs(elemento_pivote - 1.0) > 1e-6:
            factor = 1.0 / elemento_pivote
            tabla[fila_pivote_idx] = tabla[fila_pivote_idx] * factor
            operaciones_actuales.append(f"F{fila_pivote_idx} = F{fila_pivote_idx} × {factor:.4f}")
        
        for i in range(len(tabla)):
            if i != fila_pivote_idx and abs(tabla[i, columna_pivote_idx]) > 1e-6:
                factor = -tabla[i, columna_pivote_idx]
                tabla[i] = tabla[i] + factor * tabla[fila_pivote_idx]
                operaciones_actuales.append(f"F{i} = F{i} + ({factor:.4f}) × F{fila_pivote_idx}")
        
        historial_operaciones.extend(operaciones_actuales)
        mostrar_tabla_granM(tabla, iteracion, n_variables, n_holguras, n_excesos, n_artificiales, M, operaciones_actuales)
    
    else:
        print("Número máximo de iteraciones alcanzado")
    
    return tabla, n_variables, n_holguras, n_excesos, n_artificiales, M

def extraer_solucion_granM(tabla, n_variables, n_holguras, n_excesos, n_artificiales, tipo):
    
    solucion = {}
    
    variables_basicas = []
    
    for fila in range(1, len(tabla)):
        for col in range(1, 1 + n_variables + n_holguras + n_excesos + n_artificiales):
            if abs(tabla[fila, col] - 1.0) < 1e-6:
                es_columna_basica = True
                for otra_fila in range(1, len(tabla)):
                    if otra_fila != fila and abs(tabla[otra_fila, col]) > 1e-6:
                        es_columna_basica = False
                        break
                
                if es_columna_basica:
                    variables_basicas.append((fila, col))
                    break
    
    for fila, col in variables_basicas:
        if col <= n_variables:
            nombre_var = f'x{col}'
        elif col <= n_variables + n_holguras:
            nombre_var = f's{col - n_variables}'
        elif col <= n_variables + n_holguras + n_excesos:
            nombre_var = f'e{col - n_variables - n_holguras}'
        else:
            nombre_var = f'R{col - n_variables - n_holguras - n_excesos}'
        
        solucion[nombre_var] = tabla[fila, -1]
    
    total_variables = n_variables + n_holguras + n_excesos + n_artificiales
    
    for col in range(1, 1 + total_variables):
        if col <= n_variables:
            nombre_var = f'x{col}'
        elif col <= n_variables + n_holguras:
            nombre_var = f's{col - n_variables}'
        elif col <= n_variables + n_holguras + n_excesos:
            nombre_var = f'e{col - n_variables - n_holguras}'
        else:
            nombre_var = f'R{col - n_variables - n_holguras - n_excesos}'
        
        if nombre_var not in solucion:
            solucion[nombre_var] = 0.0
    
    z_optimo = tabla[0, -1]
    
    return z_optimo, solucion

def mostrar_solucion_final_granM(z_optimo, solucion, n_variables, tipo, M):
    print(f"\n{'-'*80}")
    print("SOLUCIÓN ÓPTIMA - MÉTODO DE LA GRAN M")
    print(f"{'-'*80}")
    print(f"Valor óptimo de Z = {z_optimo:.4f}")
    print(f"\nValores de las variables de decisión:")
    
    for i in range(1, n_variables + 1):
        valor = solucion.get(f'x{i}', 0)
        print(f"x{i} = {valor:.4f}")
    
    print(f"\nValores de las variables de holgura:")
    for i in range(1, 10):
        clave = f's{i}'
        if clave in solucion and solucion[clave] != 0:
            print(f"s{i} = {solucion[clave]:.4f}")
    
    print(f"\nValores de las variables de exceso:")
    for i in range(1, 10):
        clave = f'e{i}'
        if clave in solucion and solucion[clave] != 0:
            print(f"e{i} = {solucion[clave]:.4f}")
    
    print(f"\nValores de las variables artificiales:")
    for i in range(1, 10):
        clave = f'R{i}'
        if clave in solucion and solucion[clave] != 0:
            print(f"R{i} = {solucion[clave]:.4f}")
    
    print(f"\nTipo de optimización: {tipo.capitalize()}")
    print(f"Valor de M utilizado: {M}")

def ejecutar_granM():
    os.system("cls")
    print("===== MÉTODO DE LA GRAN M =====")
    
    tipo, c1, c2, c3, restricciones = obtener_datos_granM()
    
    tabla_final, n_variables, n_holguras, n_excesos, n_artificiales, M = metodo_granM(
        tipo, c1, c2, c3, restricciones)
    
    if tabla_final is not None:
        z_optimo, solucion = extraer_solucion_granM(
            tabla_final, n_variables, n_holguras, n_excesos, n_artificiales, tipo)
        
        mostrar_solucion_final_granM(z_optimo, solucion, n_variables, tipo, M)
    
    input("\nPresiona Enter para volver al menú...")

def menu_principal():
    while True:
        os.system("cls")
        print("===== SISTEMA DE PROGRAMACIÓN LINEAL =====")
        print("1. Método Simplex")
        print("2. Método Gráfico (2 variables)")
        print("3. Método de la Gran M (3 variables)")
        print("4. Salir")
        opcion = input("\nSelecciona una opción (1-4): ")
        
        if opcion == '1':
            metodo_simplex()
        elif opcion == '2':
            metodo_grafico()
        elif opcion == '3':
            ejecutar_granM()
        elif opcion == '4':
            print("¡Gracias por usar el sistema!")
            break
        else:
            print("Opción inválida. Por favor, selecciona 1-4.")
            input("Presiona Enter para continuar...")

if __name__ == "__main__":
    menu_principal()