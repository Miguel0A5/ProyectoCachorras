"""
Módulo 3: Impresiones y Reportes en Consola (v3)
Proyecto: Supermercado "Súper Orizaba" — Simulación de Línea de Cajas
Asignatura: Simulación de Sistemas

Responsabilidades de este módulo (Integrante 3):
- Impresión de resultados de Teoría de Colas (Unidades 1 & 7: 1 caja base).
- Formateo e impresión de tablas de números pseudoaleatorios (LCG).
- Impresión de dictámenes detallados para las 7 pruebas estadísticas.
- Impresión de tablas de variables aleatorias no uniformes para Súper Orizaba.
- Reportes de simulación de la línea de cajas de Súper Orizaba (tabla de
  clientes, KPIs operativos y utilización por caja registradora).
"""

from typing import Dict, List


def imprimir_encabezado(titulo: str, ancho: int = 72) -> None:
    print("\n" + "=" * ancho)
    print(titulo.center(ancho))
    print("=" * ancho)


def imprimir_cola_basica(res: Dict) -> None:
    """Imprime la tabla y promedios de la simulación básica de 1 caja de Súper Orizaba."""
    imprimir_encabezado('UNIDAD 1 & 7: COLA EN 1 CAJA DE "SÚPER ORIZABA" (BASE DE CLASE)')
    print("\n  Tabla de Simulación (1 Caja Registradora - Política FIFO):")
    print(res["df"].to_string(index=False))
    print("\n" + "-" * 72)
    print(f"  Clientes atendidos                : {res['num_clientes']}")
    print(f"  Tiempo promedio de espera en fila : {res['espera_promedio']:.2f} min")
    print(f"  Tiempo promedio total en sistema  : {res['sistema_promedio']:.2f} min")
    print(f"  Utilización de la caja            : {res['utilizacion_pct']:.2f} %")
    print("-" * 72)


def imprimir_congruencial_mixto(res_lcg: Dict, limite_filas: int = 25) -> None:
    """Imprime los parámetros, secuencia generada y periodo del LCG."""
    imprimir_encabezado("UNIDAD 3: GENERADOR CONGRUENCIAL LINEAL MIXTO (SÚPER ORIZABA)")
    p = res_lcg["parametros"]
    df = res_lcg["df"]
    print(f"  Fórmula    : X_(i+1) = ({p['a']} * X_i + {p['c']}) mod {p['m']}")
    print(f"  Parámetros : X0 = {p['X0']} | a = {p['a']} | c = {p['c']} | m = {p['m']}")
    print(f"  Total generados: {len(df)} | Periodo detectado: {res_lcg['periodo_detectado']}")

    if len(df) > limite_filas:
        print(f"\n  Mostrando las primeras {limite_filas} iteraciones de {len(df)}:")
        datos_mostrar = df._data if hasattr(df, "_data") else df.head(limite_filas)
        if hasattr(df, "head"):
            print(df.head(limite_filas).to_string(index=False))
        else:
            recortado = {k: v[:limite_filas] for k, v in datos_mostrar.items()}
            print(type(df)(recortado).to_string(index=False))
    else:
        print("\n  Secuencia obtenida:")
        print(df.to_string(index=False))


def imprimir_resultado_prueba(res: Dict) -> None:
    """Imprime el detalle y dictamen de una prueba estadística individual."""
    estado = "APROBADO" if res["pasa"] else "RECHAZADO"
    print(f"\n--- {res['nombre']} [{res['tipo']}] ---")
    print(f"  Muestra (n) = {res['n']} | Nivel de significancia alpha = {res['alpha']}")

    if "media_muestral" in res:
        print(f"  Media muestral (r_bar) : {res['media_muestral']:.4f} (Teórica: 0.5000)")
        print(f"  Estadístico Z0         : {res['Z0']:.4f}")
        print(f"  Valor crítico +-Z      : +- {res['Z_critico']:.4f}")
    elif "D_mas" in res:
        print(f"  D+ = {res['D_mas']:.4f} | D- = {res['D_menos']:.4f}")
        print(f"  Estadístico D observado: {res['D']:.4f}")
        print(f"  Valor crítico D_crit   : {res['D_critico']:.4f}")
    elif "corridas" in res:
        print(f"  Positivos (+) = {res['n1']} | Negativos (-) = {res['n2']}")
        print(f"  Corridas (Co) = {res['corridas']} | Media esperada = {res['mu_co']:.4f}")
        print(f"  Estadístico Z0 = {res['Z0']:.4f} | Crítico = +- {res['Z_critico']:.4f}")
    elif "observados_matriz" in res:
        print(f"  Pares evaluados        : {res['num_pares']}")
        print(f"  Esperado por celda     : {res['esperado_celda']}")
        print(f"  Matriz observada       : {res['observados_matriz']}")
        print(f"  Chi0^2 = {res['chi0']:.4f} | Chi_critico (gl={res['gl']}) = {res['chi_critico']:.4f}")
    else:
        if "observados_agrupados" in res:
            print(f"  Categorías             : {res['categorias']}")
            print(f"  Observados             : {res['observados']}")
            print(f"  Observados agrupados   : {res['observados_agrupados']}")
            print(f"  Esperados agrupados    : {res['esperados_agrupados']}")
        elif "observados" in res:
            print(f"  Observados             : {res['observados']}")
            print(f"  Esperados              : {res['esperados']}")
        print(f"  Chi0^2 = {res['chi0']:.4f} | Chi_critico (gl={res['gl']}) = {res['chi_critico']:.4f}")

    print(f"  Dictamen               : {estado}")


def imprimir_bateria_pruebas(resultados: List[Dict]) -> None:
    """Imprime el reporte completo de las 7 pruebas estadísticas y su resumen final."""
    imprimir_encabezado('VALIDACIÓN ESTADÍSTICA PARA "SÚPER ORIZABA" (7 PRUEBAS)')
    aprobadas = 0
    for res in resultados:
        imprimir_resultado_prueba(res)
        if res["pasa"]:
            aprobadas += 1

    print("\n" + "-" * 72)
    print(f"  RESUMEN DE VALIDACIÓN: {aprobadas} de {len(resultados)} pruebas aprobadas.")
    if aprobadas == len(resultados):
        print('  Conclusión: La secuencia es estadísticamente apta para simular "Súper Orizaba".')
    else:
        print("  Conclusión: Algunas pruebas fallaron; considere revisar la secuencia generada.")
    print("-" * 72)


def imprimir_variables_no_uniformes(titulo: str, df, nota: str = "") -> None:
    """Imprime tablas generadas de Transformación Inversa, Composición o Rechazo."""
    imprimir_encabezado(titulo)
    print(df.to_string(index=False))
    if nota:
        print(f"\n  Contexto Súper Orizaba: {nota}")


def imprimir_simulacion_super_orizaba(res_sim: Dict, mostrar_tabla_completa: bool = True) -> None:
    """Imprime la tabla detallada de clientes y los KPIs de Súper Orizaba."""
    df = res_sim["df"]
    k = res_sim["kpis"]
    imprimir_encabezado(f'SIMULACIÓN "SÚPER ORIZABA — LÍNEA DE CAJAS" ({k["configuracion"]})')

    if mostrar_tabla_completa:
        print("\n  Bitácora de Atención por Cliente (tiempos en minutos):")
        print(df.to_string(index=False))

    print("\n" + "-" * 72)
    print('  INDICADORES DE DESEMPEÑO OPERATIVO — "SÚPER ORIZABA"')
    print("-" * 72)
    print(f"  Clientes atendidos                 : {k['num_clientes']} "
          f"({k['clientes_rapida']} en Rápida / {k['clientes_normal']} en Normales)")
    print(f"  Tiempo total de operación simulado : {k['tiempo_total_sim']:.2f} min")
    print(f"  Espera promedio en fila (General)  : {k['espera_promedio_general']:.2f} min")
    print(f"  Espera promedio en Caja Rápida     : {k['espera_promedio_rapida']:.2f} min")
    print(f"  Espera promedio en Cajas Normales  : {k['espera_promedio_normal']:.2f} min")
    print(f"  Tiempo promedio total en tienda    : {k['sistema_promedio']:.2f} min")
    print(f"  Longitud máxima de fila (Rápida)   : {k['max_fila_rapida']} cliente(s)")
    print(f"  Longitud máxima de fila (Normales) : {k['max_fila_normal']} cliente(s)")
    print(f"  Clientes atendidos sin esperar     : {k['pct_sin_espera']:.2f} %")
    print("\n  Utilización por Caja Registradora:")
    for nombre_caja, pct in k["utilizacion_cajas"].items():
        barra = "#" * int(min(pct, 100) // 5)
        print(f"    - {nombre_caja:<10}: {pct:6.2f} %  [{barra:<20}]")
    print("-" * 72)
