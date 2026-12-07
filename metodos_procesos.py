"""
Métodos y Procesos (Lógica Matemática, Estadística y Simulación) (v3)
Proyecto: Supermercado "Súper Orizaba" — Simulación de Línea de Cajas
Asignatura: Simulación de Sistemas

Actividades que realiza:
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

