"""
prototipo_super_orizaba.py
Prototipo temprano (versión ultracompacta) — Supermercado "Súper Orizaba"
Un solo archivo, sin menús, con las funciones esenciales de cada unidad.
"""

<<<<<<< HEAD
#Prueba para developer 123 Laloquilla
=======
from collections import Counter
import math
import numpy as np
import pandas as pd
from scipy import stats
>>>>>>> main

# --- 1. Unidad 3: Generador Congruencial Lineal Mixto ---
def lcg_mixto(x0=27, a=17, c=43, m=256, n=120):
    xi = x0 % m
    numeros = []
    for _ in range(n):
        xi = (a * xi + c) % m
        numeros.append(xi / m)
    return numeros


# --- 2. Unidad 4: Pruebas Estadísticas Esenciales (Recortadas) ---
def prueba_promedios(u, alpha=0.05):
    n = len(u)
    media = float(np.mean(u))
    z0 = (media - 0.5) / (1.0 / np.sqrt(12.0 * n))
    z_crit = float(stats.norm.ppf(1.0 - alpha / 2.0))
    return media, float(z0), z_crit, abs(z0) <= z_crit


def prueba_ks(u, alpha=0.05):
    n = len(u)
    ord_u = np.sort(np.asarray(u, dtype=float))
    idx = np.arange(1, n + 1, dtype=float)
    d_calc = float(max(np.max(idx / n - ord_u), np.max(ord_u - (idx - 1.0) / n)))
    d_crit = float(stats.ksone.ppf(1.0 - alpha / 2.0, n))
    return d_calc, d_crit, d_calc <= d_crit


def prueba_poker_3(u, alpha=0.05):
    td, p1, t = 0, 0, 0
    for r in u:
        pat = sorted(Counter(f"{r:.3f}".split(".")[1][:3]).values(), reverse=True)
        if pat == [1, 1, 1]:
            td += 1
        elif pat == [2, 1]:
            p1 += 1
        else:
            t += 1
    obs = np.array([td, p1, t], dtype=float)
    esp = len(u) * np.array([0.72, 0.27, 0.01])
    chi0 = float(np.sum((obs - esp) ** 2 / esp))
    chi_crit = float(stats.chi2.ppf(1.0 - alpha, 2))
    return obs.astype(int).tolist(), chi0, chi_crit, chi0 <= chi_crit


def prueba_corridas(u, alpha=0.05):
    signos = ["+" if r >= 0.5 else "-" for r in u]
    corridas = 1 + sum(1 for i in range(1, len(signos)) if signos[i] != signos[i - 1])
    n1, n2, n = signos.count("+"), signos.count("-"), len(u)
    mu = ((2.0 * n1 * n2) / n) + 1.0
    var = (2.0 * n1 * n2 * (2.0 * n1 * n2 - n)) / ((n ** 2) * (n - 1.0))
    z0 = float((corridas - mu) / np.sqrt(var))
    z_crit = float(stats.norm.ppf(1.0 - alpha / 2.0))
    return corridas, float(mu), z0, abs(z0) <= z_crit