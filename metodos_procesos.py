"""
Módulo 2: Métodos y Procesos (Lógica Matemática, Estadística y Simulación) (v3)
Proyecto: Supermercado "Súper Orizaba" — Simulación de Línea de Cajas
Asignatura: Simulación de Sistemas

Responsabilidades de este módulo (Integrante 2):
- Generación de números pseudoaleatorios (Generador Congruencial Lineal Mixto).
- Pruebas estadísticas de uniformidad e independencia (7 pruebas del temario).
- Generación de variables aleatorias no uniformes (Transformación Inversa,
  Aceptación y Rechazo, y Composición).
- Motor de simulación de eventos discretos para Súper Orizaba (Caja Rápida y
  Cajas Normales) y comparación de escenarios con Números Aleatorios Comunes.
"""

from collections import Counter
import math
from typing import Dict, List, Optional, Tuple

import numpy as np
from scipy import stats
import pandas as pd

# ==============================================================================
# 1. GENERACIÓN DE NÚMEROS PSEUDOALEATORIOS (UNIDAD 3)
# ==============================================================================

def generar_congruencial_mixto(
    x0: int = 27,
    a: int = 17,
    c: int = 43,
    m: int = 256,
    cantidad: int = 100,
    detener_en_ciclo: bool = False,
) -> Dict:
    """
    Generador Congruencial Lineal Mixto:
        X_{i+1} = (a * X_i + c) mod m
        r_i     = X_{i+1} / m  en [0, 1)

    Retorna un diccionario con la tabla (DataFrame), la lista de r_i,
    los parámetros y el periodo detectado.
    """
    if m <= 0:
        raise ValueError("El módulo 'm' debe ser un entero positivo.")
    if cantidad <= 0:
        raise ValueError("La cantidad de números a generar debe ser positiva.")

    xi = x0 % m
    historial = []
    numeros_r = []
    vistos = {}
    periodo = None

    for i in range(1, cantidad + 1):
        x_sig = (a * xi + c) % m
        ri = x_sig / m
        historial.append({
            "Iteracion": i,
            "X_actual": xi,
            "X_siguiente": x_sig,
            "r_i": round(ri, 5),
        })
        numeros_r.append(ri)

        if x_sig in vistos and periodo is None:
            periodo = i - vistos[x_sig]
            if detener_en_ciclo:
                break
        else:
            vistos[x_sig] = i

        xi = x_sig
        if detener_en_ciclo and xi == (x0 % m):
            periodo = i
            break

    return {
        "df": pd.DataFrame(historial),
        "numeros": numeros_r,
        "parametros": {"X0": x0, "a": a, "c": c, "m": m},
        "periodo_detectado": periodo if periodo is not None else len(numeros_r),
    }


def asegurar_flujo_pseudoaleatorio(
    numeros_base: Optional[List[float]],
    cantidad_requerida: int,
    x0: int = 27,
    a: int = 17,
    c: int = 43,
    m: int = 256,
) -> List[float]:
    """
    Garantiza tener al menos `cantidad_requerida` números en [0, 1).
    Si `numeros_base` no alcanza, extiende con el LCG usando la última semilla.
    """
    flujo = list(numeros_base) if numeros_base else []
    if len(flujo) >= cantidad_requerida:
        return flujo[:cantidad_requerida]

    faltantes = cantidad_requerida - len(flujo)
    semilla = int(round(flujo[-1] * m)) if flujo else x0
    extra = generar_congruencial_mixto(
        x0=semilla, a=a, c=c, m=m, cantidad=faltantes, detener_en_ciclo=False
    )["numeros"]
    flujo.extend(extra)
    return flujo


# ==============================================================================
# 2. PRUEBAS ESTADÍSTICAS DE ALEATORIEDAD (UNIDAD 4)
# ==============================================================================

def prueba_promedios(numeros: List[float], alpha: float = 0.05) -> Dict:
    """1. Prueba de los Promedios (Uniformidad): H0: mu = 0.5."""
    n = len(numeros)
    if n == 0:
        raise ValueError("La muestra no puede estar vacía.")
    media = float(np.mean(numeros))
    error_estandar = 1.0 / np.sqrt(12.0 * n)
    z0 = float((media - 0.5) / error_estandar)
    z_critico = float(stats.norm.ppf(1.0 - alpha / 2.0))
    pasa = abs(z0) <= z_critico
    return {
        "nombre": "Prueba de los Promedios (Z)",
        "tipo": "Uniformidad",
        "n": n,
        "alpha": alpha,
        "media_muestral": media,
        "Z0": z0,
        "Z_critico": z_critico,
        "pasa": pasa,
    }


def prueba_frecuencias(numeros: List[float], k: int = 10, alpha: float = 0.05) -> Dict:
    """2. Prueba de Frecuencias (Chi-cuadrada) en k subintervalos de [0, 1]."""
    n = len(numeros)
    if n == 0 or k < 2:
        raise ValueError("Se requiere una muestra no vacía y k >= 2.")
    obs, bordes = np.histogram(numeros, bins=k, range=(0.0, 1.0))
    esp = np.full(k, n / k, dtype=float)
    chi0 = float(np.sum((obs - esp) ** 2 / esp))
    gl = k - 1
    chi_critico = float(stats.chi2.ppf(1.0 - alpha, gl))
    pasa = chi0 <= chi_critico
    return {
        "nombre": f"Prueba de Frecuencias (Chi-cuadrada, k={k})",
        "tipo": "Uniformidad",
        "n": n,
        "k": k,
        "alpha": alpha,
        "observados": obs.tolist(),
        "esperados": esp.tolist(),
        "bordes": np.round(bordes, 3).tolist(),
        "chi0": chi0,
        "gl": gl,
        "chi_critico": chi_critico,
        "pasa": pasa,
    }


def prueba_kolmogorov_smirnov(numeros: List[float], alpha: float = 0.05) -> Dict:
    """3. Prueba de Kolmogorov-Smirnov (K-S) para uniformidad continua."""
    n = len(numeros)
    if n == 0:
        raise ValueError("La muestra no puede estar vacía.")
    ordenados = np.sort(np.asarray(numeros, dtype=float))
    indices = np.arange(1, n + 1, dtype=float)
    d_mas = float(np.max(indices / n - ordenados))
    d_menos = float(np.max(ordenados - (indices - 1.0) / n))
    d_calc = max(d_mas, d_menos)
    d_critico = float(stats.ksone.ppf(1.0 - alpha / 2.0, n))
    pasa = d_calc <= d_critico
    return {
        "nombre": "Prueba de Kolmogorov-Smirnov (K-S)",
        "tipo": "Uniformidad",
        "n": n,
        "alpha": alpha,
        "D_mas": d_mas,
        "D_menos": d_menos,
        "D": d_calc,
        "D_critico": d_critico,
        "pasa": pasa,
    }


def prueba_poker_3_digitos(numeros: List[float], alpha: float = 0.05) -> Dict:
    """4a. Prueba del Póker con 3 decimales (TD, 1P, T)."""
    n = len(numeros)
    td, p1, t = 0, 0, 0
    for r in numeros:
        d_str = f"{r:.3f}".split(".")[1][:3]
        unicos = len(set(d_str))
        if unicos == 3:
            td += 1
        elif unicos == 2:
            p1 += 1
        else:
            t += 1

    obs = np.array([td, p1, t], dtype=float)
    prob = np.array([0.720, 0.270, 0.010], dtype=float)
    esp = n * prob
    chi0 = float(np.sum((obs - esp) ** 2 / esp))
    gl = 2
    chi_critico = float(stats.chi2.ppf(1.0 - alpha, gl))
    pasa = chi0 <= chi_critico
    return {
        "nombre": "Prueba del Póker (3 dígitos)",
        "tipo": "Independencia",
        "n": n,
        "alpha": alpha,
        "categorias": ["TD", "1P", "T"],
        "observados": obs.astype(int).tolist(),
        "esperados": np.round(esp, 2).tolist(),
        "chi0": chi0,
        "gl": gl,
        "chi_critico": chi_critico,
        "pasa": pasa,
    }


def prueba_poker_5_digitos(numeros: List[float], alpha: float = 0.05) -> Dict:
    """4b. Prueba del Póker con 5 decimales (agrupando categorías con E_i < 5)."""
    n = len(numeros)
    conteos = {"TD": 0, "1P": 0, "2P": 0, "T": 0, "F": 0, "P": 0, "Q": 0}
    for r in numeros:
        d_str = f"{r:.5f}".split(".")[1][:5]
        patrones = sorted(Counter(d_str).values(), reverse=True)
        if patrones == [1, 1, 1, 1, 1]:
            conteos["TD"] += 1
        elif patrones == [2, 1, 1, 1]:
            conteos["1P"] += 1
        elif patrones == [2, 2, 1]:
            conteos["2P"] += 1
        elif patrones == [3, 1, 1]:
            conteos["T"] += 1
        elif patrones == [3, 2]:
            conteos["F"] += 1
        elif patrones == [4, 1]:
            conteos["P"] += 1
        else:
            conteos["Q"] += 1

    cats = ["TD", "1P", "2P", "T", "F", "P", "Q"]
    obs = np.array([conteos[k] for k in cats], dtype=float)
    prob = np.array([0.3024, 0.5040, 0.1080, 0.0720, 0.0090, 0.0045, 0.0001], dtype=float)
    esp = n * prob

    # Agrupación estándar cuando E_i < 5 (T, F, P, Q)
    obs_agr = np.array([obs[0], obs[1], obs[2], np.sum(obs[3:])], dtype=float)
    esp_agr = np.array([esp[0], esp[1], esp[2], np.sum(esp[3:])], dtype=float)
    chi0 = float(np.sum((obs_agr - esp_agr) ** 2 / esp_agr))
    gl = len(obs_agr) - 1
    chi_critico = float(stats.chi2.ppf(1.0 - alpha, gl))
    pasa = chi0 <= chi_critico
    return {
        "nombre": "Prueba del Póker (5 dígitos)",
        "tipo": "Independencia",
        "n": n,
        "alpha": alpha,
        "categorias": cats,
        "observados": obs.astype(int).tolist(),
        "esperados": np.round(esp, 2).tolist(),
        "observados_agrupados": obs_agr.astype(int).tolist(),
        "esperados_agrupados": np.round(esp_agr, 2).tolist(),
        "chi0": chi0,
        "gl": gl,
        "chi_critico": chi_critico,
        "pasa": pasa,
    }


def prueba_corridas(numeros: List[float], alpha: float = 0.05) -> Dict:
    """5. Prueba de Corridas arriba y abajo de 0.5 (Independencia)."""
    n = len(numeros)
    if n < 2:
        raise ValueError("Se requieren al menos 2 datos para la prueba de corridas.")
    signos = ["+" if r >= 0.5 else "-" for r in numeros]
    corridas = 1 + sum(1 for i in range(1, n) if signos[i] != signos[i - 1])
    n1 = signos.count("+")
    n2 = signos.count("-")

    if n1 == 0 or n2 == 0:
        return {
            "nombre": "Prueba de Corridas (Arriba/Abajo)",
            "tipo": "Independencia",
            "n": n,
            "alpha": alpha,
            "corridas": corridas,
            "n1": n1,
            "n2": n2,
            "mu_co": 1.0,
            "Z0": float("inf"),
            "Z_critico": float(stats.norm.ppf(1.0 - alpha / 2.0)),
            "pasa": False,
        }

    mu_co = ((2.0 * n1 * n2) / n) + 1.0
    var_co = (2.0 * n1 * n2 * (2.0 * n1 * n2 - n)) / ((n ** 2) * (n - 1.0))
    z0 = float((corridas - mu_co) / np.sqrt(var_co)) if var_co > 0 else 0.0
    z_critico = float(stats.norm.ppf(1.0 - alpha / 2.0))
    pasa = abs(z0) <= z_critico
    return {
        "nombre": "Prueba de Corridas (Arriba/Abajo)",
        "tipo": "Independencia",
        "n": n,
        "alpha": alpha,
        "corridas": corridas,
        "n1": n1,
        "n2": n2,
        "mu_co": mu_co,
        "Z0": z0,
        "Z_critico": z_critico,
        "pasa": pasa,
    }


def prueba_series(numeros: List[float], k: int = 3, alpha: float = 0.05) -> Dict:
    """6. Prueba de Series: evalúa pares consecutivos (r_i, r_{i+1}) en retícula k x k."""
    n = len(numeros)
    if n < 2:
        raise ValueError("Se requieren al menos 2 números para la prueba de series.")
    x = np.asarray(numeros[:-1], dtype=float)
    y = np.asarray(numeros[1:], dtype=float)
    obs_matriz, _, _ = np.histogram2d(x, y, bins=k, range=[[0.0, 1.0], [0.0, 1.0]])
    num_pares = len(x)
    celdas = k * k
    esp = np.full((k, k), num_pares / celdas, dtype=float)
    chi0 = float(np.sum((obs_matriz - esp) ** 2 / esp))
    gl = celdas - 1
    chi_critico = float(stats.chi2.ppf(1.0 - alpha, gl))
    pasa = chi0 <= chi_critico
    return {
        "nombre": f"Prueba de Series ({k}x{k} celdas)",
        "tipo": "Independencia",
        "n": n,
        "num_pares": num_pares,
        "alpha": alpha,
        "observados_matriz": obs_matriz.astype(int).tolist(),
        "esperado_celda": round(num_pares / celdas, 2),
        "chi0": chi0,
        "gl": gl,
        "chi_critico": chi_critico,
        "pasa": pasa,
    }


def prueba_brechas(
    numeros: List[float], a: float = 0.0, b: float = 0.5, max_brecha: int = 4, alpha: float = 0.05
) -> Dict:
    """7. Prueba de la Distancia / Brechas (Gap Test) en el subintervalo [a, b]."""
    p = b - a
    if not (0.0 <= a < b <= 1.0):
        raise ValueError("El subintervalo [a, b] debe estar contenido en [0, 1].")

    brechas = []
    contador = 0
    en_brecha = False
    for r in numeros:
        if a <= r <= b:
            if en_brecha:
                brechas.append(contador)
            en_brecha = True
            contador = 0
        else:
            if en_brecha:
                contador += 1

    if len(brechas) == 0:
        return {
            "nombre": f"Prueba de Brechas ([{a}, {b}])",
            "tipo": "Independencia",
            "n": len(numeros),
            "total_brechas": 0,
            "alpha": alpha,
            "chi0": float("inf"),
            "gl": max_brecha,
            "chi_critico": float(stats.chi2.ppf(1.0 - alpha, max_brecha)),
            "pasa": False,
        }

    obs = np.zeros(max_brecha + 1, dtype=float)
    for g in brechas:
        idx = min(g, max_brecha)
        obs[idx] += 1

    probs = np.array(
        [p * ((1.0 - p) ** g) for g in range(max_brecha)] + [(1.0 - p) ** max_brecha],
        dtype=float,
    )
    esp = len(brechas) * probs
    chi0 = float(np.sum((obs - esp) ** 2 / esp))
    gl = max_brecha
    chi_critico = float(stats.chi2.ppf(1.0 - alpha, gl))
    pasa = chi0 <= chi_critico
    return {
        "nombre": f"Prueba de Brechas ([{a}, {b}])",
        "tipo": "Independencia",
        "n": len(numeros),
        "total_brechas": len(brechas),
        "alpha": alpha,
        "categorias": [str(g) for g in range(max_brecha)] + [f">={max_brecha}"],
        "observados": obs.astype(int).tolist(),
        "esperados": np.round(esp, 2).tolist(),
        "chi0": chi0,
        "gl": gl,
        "chi_critico": chi_critico,
        "pasa": pasa,
    }


def ejecutar_bateria_pruebas(numeros: List[float], alpha: float = 0.05) -> List[Dict]:
    """Ejecuta las 7 pruebas estadísticas del curso sobre una secuencia r_i."""
    resultados = [
        prueba_promedios(numeros, alpha=alpha),
        prueba_frecuencias(numeros, k=10 if len(numeros) >= 30 else 4, alpha=alpha),
        prueba_kolmogorov_smirnov(numeros, alpha=alpha),
        prueba_poker_5_digitos(numeros, alpha=alpha)
        if len(numeros) >= 50
        else prueba_poker_3_digitos(numeros, alpha=alpha),
        prueba_corridas(numeros, alpha=alpha),
        prueba_series(numeros, k=3, alpha=alpha),
        prueba_brechas(numeros, a=0.0, b=0.5, max_brecha=3, alpha=alpha),
    ]
    return resultados


# ==============================================================================
# 3. GENERACIÓN DE VARIABLES ALEATORIAS NO-UNIFORMES (UNIDAD 5)
# ==============================================================================

def inversa_exponencial(numeros_r: List[float], lam: float) -> Tuple[pd.DataFrame, List[float]]:
    """
    Método de Transformación Inversa (Distribución Exponencial):
        X = -ln(1 - r) / lambda
    Modela los tiempos entre llegadas de clientes al supermercado.
    """
    if lam <= 0:
        raise ValueError("La tasa lambda debe ser mayor que 0.")
    registros = []
    valores_x = []
    for i, r in enumerate(numeros_r, start=1):
        r_seguro = min(max(r, 1e-12), 1.0 - 1e-12)
        x = -math.log(1.0 - r_seguro) / lam
        valores_x.append(x)
        registros.append({
            "Muestra": i,
            "r_i": round(r, 4),
            "X_Exponencial (min)": round(x, 4),
        })
    return pd.DataFrame(registros), valores_x


def composicion_tiempo_cobro(
    pares_r: List[Tuple[float, float]],
    prob_rapida: float = 0.40,
    rango_rapida: Tuple[float, float] = (1.0, 3.0),
    rango_normal: Tuple[float, float] = (4.0, 9.0),
) -> Tuple[pd.DataFrame, List[Dict]]:
    """
    Método de Composición (Mezcla de 2 Distribuciones Uniformes):
    - Con prob `prob_rapida`: Caja Rápida (<=10 art.) -> U(a1, b1) min
    - Con prob `1 - prob_rapida`: Caja Normal (>10 art.) -> U(a2, b2) min
    """
    registros = []
    servicios = []
    a1, b1 = rango_rapida
    a2, b2 = rango_normal

    for i, (r1, r2) in enumerate(pares_r, start=1):
        if r1 < prob_rapida:
            tipo = "Rapida (<=10 art)"
            x = a1 + (b1 - a1) * r2
        else:
            tipo = "Normal (>10 art)"
            x = a2 + (b2 - a2) * r2
        servicios.append({"tipo": tipo, "duracion": x})
        registros.append({
            "Muestra": i,
            "r1_Selector": round(r1, 4),
            "r2_Valor": round(r2, 4),
            "Tipo_Compra": tipo,
            "Tiempo_Cobro (min)": round(x, 4),
        })
    return pd.DataFrame(registros), servicios


def aceptacion_rechazo_carga(numeros_r: List[float], cantidad_objetivo: int = 10) -> Dict:
    """
    Método de Aceptación y Rechazo para f(x) = 3x^2 en [0, 1] con g(x) = 1, M = 3.
    Condición de aceptación: r2 <= f(r1) / (M * g(r1)) = r1^2.
    """
    aceptados = []
    intentos = 0
    idx = 0
    flujo = asegurar_flujo_pseudoaleatorio(numeros_r, max(cantidad_objetivo * 8, 100))

    while len(aceptados) < cantidad_objetivo:
        if idx + 1 >= len(flujo):
            flujo = asegurar_flujo_pseudoaleatorio(flujo, len(flujo) + 100)
        r1 = flujo[idx]
        r2 = flujo[idx + 1]
        idx += 2
        intentos += 1
        if r2 <= (r1 ** 2):
            aceptados.append({
                "Intento": intentos,
                "r1 (Candidato X)": round(r1, 4),
                "r2 (Filtro)": round(r2, 4),
                "X_Aceptado": round(r1, 4),
            })

    eficiencia = (len(aceptados) / intentos) * 100.0 if intentos > 0 else 0.0
    return {
        "df": pd.DataFrame(aceptados),
        "valores": [item["X_Aceptado"] for item in aceptados],
        "intentos": intentos,
        "eficiencia_pct": eficiencia,
    }


# ==============================================================================
# 4. MOTOR DE SIMULACIÓN: SÚPER ORIZABA (LÍNEA DE CAJAS)
# ==============================================================================

def _calcular_max_fila(eventos_clientes: List[Tuple[float, float]]) -> int:
    """
    Calcula la longitud máxima de fila contando cuántos clientes están en espera
    (t_llegada <= t < t_inicio) en los instantes de llegada.
    """
    max_cola = 0
    for i, (t_arr, t_ini) in enumerate(eventos_clientes):
        if t_ini > t_arr:
            # Clientes previos que siguen esperando en el instante t_arr
            en_espera = sum(1 for (a, ini) in eventos_clientes[: i + 1] if a <= t_arr < ini)
            if en_espera > max_cola:
                max_cola = en_espera
    return max_cola


def simular_super_orizaba(
    num_clientes: int = 30,
    tasa_llegada: float = 0.65,
    prob_rapida: float = 0.40,
    num_cajas_rapidas: int = 1,
    num_cajas_normales: int = 2,
    rango_rapida: Tuple[float, float] = (1.0, 3.0),
    rango_normal: Tuple[float, float] = (4.0, 9.0),
    numeros_r: Optional[List[float]] = None,
) -> Dict:
    """
    Simula la línea de cajas de "Súper Orizaba" (eventos discretos / procesos):
    - Llegadas con tiempos entre arribos Exponenciales (Transformación Inversa).
    - Clasificación y tiempo de servicio por Composición (Caja Rápida vs Normal).
    - Asignación a la primera caja disponible de su tipo.
    """
    if num_clientes <= 0:
        raise ValueError("El número de clientes debe ser mayor a 0.")
    if num_cajas_rapidas < 1 or num_cajas_normales < 1:
        raise ValueError("Debe haber al menos 1 caja rápida y 1 caja normal.")

    # Se requieren 3 números pseudoaleatorios por cliente:
    # r_llegada, r1_selector_tipo, r2_tiempo_servicio
    flujo = asegurar_flujo_pseudoaleatorio(numeros_r, num_clientes * 3)

    r_llegadas = [flujo[3 * i] for i in range(num_clientes)]
    pares_servicio = [(flujo[3 * i + 1], flujo[3 * i + 2]) for i in range(num_clientes)]

    _, tiempos_entre_llegadas = inversa_exponencial(r_llegadas, lam=tasa_llegada)
    _, datos_servicio = composicion_tiempo_cobro(
        pares_servicio,
        prob_rapida=prob_rapida,
        rango_rapida=rango_rapida,
        rango_normal=rango_normal,
    )

    cajas_rapidas_libres = [0.0] * num_cajas_rapidas
    cajas_normales_libres = [0.0] * num_cajas_normales
    ocupacion_rapidas = [0.0] * num_cajas_rapidas
    ocupacion_normales = [0.0] * num_cajas_normales

    reloj_llegada = 0.0
    registros = []
    eventos_rapida = []
    eventos_normal = []

    for i in range(num_clientes):
        entre_llegada = 0.0 if i == 0 else tiempos_entre_llegadas[i]
        reloj_llegada += entre_llegada

        tipo = datos_servicio[i]["tipo"]
        duracion = datos_servicio[i]["duracion"]

        if tipo.startswith("Rapida"):
            idx_caja = int(np.argmin(cajas_rapidas_libres))
            t_libre = cajas_rapidas_libres[idx_caja]
            t_inicio = max(reloj_llegada, t_libre)
            t_espera = t_inicio - reloj_llegada
            t_salida = t_inicio + duracion
            t_sistema = t_salida - reloj_llegada

            cajas_rapidas_libres[idx_caja] = t_salida
            ocupacion_rapidas[idx_caja] += duracion
            nombre_caja = f"Rápida-{idx_caja + 1}"
            eventos_rapida.append((reloj_llegada, t_inicio))
        else:
            idx_caja = int(np.argmin(cajas_normales_libres))
            t_libre = cajas_normales_libres[idx_caja]
            t_inicio = max(reloj_llegada, t_libre)
            t_espera = t_inicio - reloj_llegada
            t_salida = t_inicio + duracion
            t_sistema = t_salida - reloj_llegada

            cajas_normales_libres[idx_caja] = t_salida
            ocupacion_normales[idx_caja] += duracion
            nombre_caja = f"Normal-{idx_caja + 1}"
            eventos_normal.append((reloj_llegada, t_inicio))

        registros.append({
            "Cliente": i + 1,
            "Tipo_Compra": "Rápida (<=10 art.)" if tipo.startswith("Rapida") else "Normal (>10 art.)",
            "Caja": nombre_caja,
            "T_Llegada": round(reloj_llegada, 2),
            "T_Servicio": round(duracion, 2),
            "T_Inicio": round(t_inicio, 2),
            "T_Espera": round(t_espera, 2),
            "T_Salida": round(t_salida, 2),
            "T_Sistema": round(t_sistema, 2),
        })

    df = pd.DataFrame(registros)
    t_fin_simulacion = max(max(cajas_rapidas_libres), max(cajas_normales_libres), 1e-9)

    esperas_rap = [r["T_Espera"] for r in registros if r["Tipo_Compra"].startswith("Rápida")]
    esperas_nor = [r["T_Espera"] for r in registros if r["Tipo_Compra"].startswith("Normal")]
    sin_espera = sum(1 for r in registros if r["T_Espera"] == 0.0)

    utilizacion_cajas = {}
    for idx, oc in enumerate(ocupacion_rapidas, start=1):
        utilizacion_cajas[f"Rápida-{idx}"] = round((oc / t_fin_simulacion) * 100.0, 2)
    for idx, oc in enumerate(ocupacion_normales, start=1):
        utilizacion_cajas[f"Normal-{idx}"] = round((oc / t_fin_simulacion) * 100.0, 2)

    kpis = {
        "num_clientes": num_clientes,
        "clientes_rapida": len(esperas_rap),
        "clientes_normal": len(esperas_nor),
        "configuracion": f"{num_cajas_rapidas} Rápida(s) + {num_cajas_normales} Normal(es)",
        "tiempo_total_sim": round(t_fin_simulacion, 2),
        "espera_promedio_general": round(float(df["T_Espera"].mean()), 2),
        "espera_promedio_rapida": round(float(np.mean(esperas_rap)) if esperas_rap else 0.0, 2),
        "espera_promedio_normal": round(float(np.mean(esperas_nor)) if esperas_nor else 0.0, 2),
        "sistema_promedio": round(float(df["T_Sistema"].mean()), 2),
        "max_fila_rapida": _calcular_max_fila(eventos_rapida),
        "max_fila_normal": _calcular_max_fila(eventos_normal),
        "pct_sin_espera": round((sin_espera / num_clientes) * 100.0, 2),
        "utilizacion_cajas": utilizacion_cajas,
        "utilizacion_promedio_normales": round(
            float(np.mean([v for k, v in utilizacion_cajas.items() if k.startswith("Normal")])), 2
        ),
    }

    return {"df": df, "kpis": kpis}


# ==============================================================================
# 5. TEORÍA DE COLAS BÁSICA — 1 CAJA DE SÚPER ORIZABA (UNIDADES 1 & 7)
# ==============================================================================

def simular_cola_basica_unidad1(
    llegadas: Optional[List[float]] = None,
    servicios: Optional[List[float]] = None,
) -> Dict:
    """
    Simulación básica de 1 servidor (FIFO), basada en el módulo de Unidad 1 & 7
    de clase (`ejec_colas_caja`).
    """
    if llegadas is None:
        llegadas = [0, 2, 3, 5]
    if servicios is None:
        servicios = [3, 4, 2, 3]

    if not llegadas or len(llegadas) != len(servicios):
        raise ValueError("Las listas de llegadas y servicios deben tener la misma cantidad de elementos.")

    t_inicio, t_espera, t_salida, t_sistema = [], [], [], []
    t_caja_libre = 0.0
    tiempo_ocupado = 0.0

    for arr, dur in zip(llegadas, servicios):
        inicio = max(float(arr), t_caja_libre)
        espera = inicio - float(arr)
        salida = inicio + float(dur)
        sistema = salida - float(arr)

        t_inicio.append(round(inicio, 2))
        t_espera.append(round(espera, 2))
        t_salida.append(round(salida, 2))
        t_sistema.append(round(sistema, 2))

        t_caja_libre = salida
        tiempo_ocupado += float(dur)

    df = pd.DataFrame({
        "Cliente": range(1, len(llegadas) + 1),
        "T_Llegada": llegadas,
        "T_Servicio": servicios,
        "T_Inicio": t_inicio,
        "T_Espera_Fila": t_espera,
        "T_Salida": t_salida,
        "T_Sistema": t_sistema,
    })

    tiempo_total = max(t_caja_libre, 1e-9)
    return {
        "df": df,
        "num_clientes": len(llegadas),
        "espera_promedio": float(df["T_Espera_Fila"].mean()),
        "sistema_promedio": float(df["T_Sistema"].mean()),
        "utilizacion_pct": round((tiempo_ocupado / tiempo_total) * 100.0, 2),
    }
    
#Métodos de cálculo
