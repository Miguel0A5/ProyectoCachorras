"""
Módulo 1: Menú Principal y Control de Navegación (v3)
Proyecto: Supermercado "Súper Orizaba" — Simulación de Línea de Cajas
Asignatura: Simulación de Sistemas

Nota: Al descargar los archivos con sufijo `-v3`, renómbralos a
`menu_principal.py`, `metodos_procesos.py` e `impresiones.py` en la misma carpeta.
"""

import sys
import impresiones as imp
import metodos_procesos as mp

def pausa() -> None:
    input("\n[Presiona ENTER para continuar...]")


def submenu_teoria_colas() -> None:
    while True:
        imp.imprimir_encabezado('UNIDAD 1 & 7: TEORÍA DE COLAS — "SÚPER ORIZABA"')
        print("  1. Ejemplo base de clase: 1 Caja de cobro (llegadas=[0,2,3,5], servicios=[3,4,2,3])")
        print("  B. Regresar al Menú Principal")
        print("  Q. Salir del programa")

        opc = input("\nSelecciona una opción: ").strip().lower()
        if opc == "1":
            res = mp.simular_cola_basica_unidad1()
            imp.imprimir_cola_basica(res)
            pausa()
        elif opc == "b":
            break
        elif opc in ("q", "exit"):
            sys.exit(0)
        else:
            print("  Opción no válida. Intenta de nuevo.")


def submenu_generador(estado: dict) -> None:
    while True:
        imp.imprimir_encabezado('UNIDAD 3: GENERADOR CONGRUENCIAL MIXTO — "SÚPER ORIZABA"')
        print("  1. Generar secuencia para Súper Orizaba (X0=27, a=17, c=43, m=256, n=120)")
        print("  2. Generar ejemplo clásico de clase (X0=4, a=5, c=7, m=8)")
        print("  B. Regresar al Menú Principal")
        print("  Q. Salir del programa")

        opc = input("\nSelecciona una opción: ").strip().lower()
        if opc == "1":
            res = mp.generar_congruencial_mixto(x0=27, a=17, c=43, m=256, cantidad=120)
            estado["numeros_r"] = res["numeros"]
            estado["lcg_params"] = res["parametros"]
            imp.imprimir_congruencial_mixto(res)
            pausa()
        elif opc == "2":
            res = mp.generar_congruencial_mixto(
                x0=4, a=5, c=7, m=8, cantidad=8, detener_en_ciclo=True
            )
            estado["numeros_r"] = res["numeros"]
            estado["lcg_params"] = res["parametros"]
            imp.imprimir_congruencial_mixto(res)
            pausa()
        elif opc == "b":
            break
        elif opc in ("q", "exit"):
            sys.exit(0)
        else:
            print("  Opción no válida. Intenta de nuevo.")


def _obtener_muestra_activa(estado: dict) -> list:
    if not estado["numeros_r"]:
        print("\n  No había una secuencia generada; generando 120 valores con LCG por defecto...")
        res = mp.generar_congruencial_mixto(x0=27, a=17, c=43, m=256, cantidad=120)
        estado["numeros_r"] = res["numeros"]
        estado["lcg_params"] = res["parametros"]
    return estado["numeros_r"]


def submenu_pruebas(estado: dict) -> None:
    while True:
        imp.imprimir_encabezado("UNIDAD 4: PRUEBAS ESTADÍSTICAS DE ALEATORIEDAD")
        print(f"  Secuencia actual en memoria: {len(estado['numeros_r'])} números r_i")
        print("  1. Ejecutar batería completa (las 7 pruebas)")
        print("  2. Prueba de Promedios (Z)")
        print("  3. Prueba de Frecuencias (Chi-cuadrada)")
        print("  4. Prueba de Kolmogorov-Smirnov (K-S)")
        print("  5. Prueba del Póker (3 o 5 dígitos)")
        print("  6. Prueba de Corridas (Arriba / Abajo)")
        print("  7. Prueba de Series (Pares consecutivos)")
        print("  8. Prueba de Brechas / Distancia (Gap Test)")
        print("  B. Regresar al Menú Principal")
        print("  Q. Salir del programa")

        opc = input("\nSelecciona una opción: ").strip().lower()
        if opc == "b":
            break
        elif opc in ("q", "exit"):
            sys.exit(0)

        muestra = _obtener_muestra_activa(estado)
        if opc == "1":
            imp.imprimir_bateria_pruebas(mp.ejecutar_bateria_pruebas(muestra))
            pausa()
        elif opc == "2":
            imp.imprimir_resultado_prueba(mp.prueba_promedios(muestra))
            pausa()
        elif opc == "3":
            k = 10 if len(muestra) >= 30 else 4
            imp.imprimir_resultado_prueba(mp.prueba_frecuencias(muestra, k=k))
            pausa()
        elif opc == "4":
            imp.imprimir_resultado_prueba(mp.prueba_kolmogorov_smirnov(muestra))
            pausa()
        elif opc == "5":
            res = (
                mp.prueba_poker_5_digitos(muestra)
                if len(muestra) >= 50
                else mp.prueba_poker_3_digitos(muestra)
            )
            imp.imprimir_resultado_prueba(res)
            pausa()
        elif opc == "6":
            imp.imprimir_resultado_prueba(mp.prueba_corridas(muestra))
            pausa()
        elif opc == "7":
            imp.imprimir_resultado_prueba(mp.prueba_series(muestra, k=3))
            pausa()
        elif opc == "8":
            imp.imprimir_resultado_prueba(mp.prueba_brechas(muestra))
            pausa()
        else:
            print("  Opción no válida. Intenta de nuevo.")


def submenu_variables(estado: dict) -> None:
    while True:
        imp.imprimir_encabezado('UNIDAD 5: VARIABLES NO-UNIFORMES — "SÚPER ORIZABA"')
        print("  1. Transformación Inversa (Tiempos entre llegadas - Exponencial, lambda=0.65)")
        print("  2. Método de Composición (Tiempos de cobro: Caja Rápida vs Caja Normal)")
        print("  3. Método de Aceptación y Rechazo (Carga de artículos f(x) = 3x^2 en [0, 1])")
        print("  B. Regresar al Menú Principal")
        print("  Q. Salir del programa")

        opc = input("\nSelecciona una opción: ").strip().lower()
        if opc == "b":
            break
        elif opc in ("q", "exit"):
            sys.exit(0)

        muestra = _obtener_muestra_activa(estado)
        if opc == "1":
            df, _ = mp.inversa_exponencial(muestra[:10], lam=0.65)
            imp.imprimir_variables_no_uniformes(
                "TRANSFORMACIÓN INVERSA (EXPONENCIAL, lambda=0.65 clientes/min)",
                df,
                "Modela los tiempos entre llegadas de clientes a las cajas de Súper Orizaba.",
            )
            pausa()
        elif opc == "2":
            pares = [(muestra[2 * i], muestra[2 * i + 1]) for i in range(min(10, len(muestra) // 2))]
            df, _ = mp.composicion_tiempo_cobro(pares)
            imp.imprimir_variables_no_uniformes(
                "MÉTODO DE COMPOSICIÓN (40% RÁPIDA U(1,3) | 60% NORMAL U(4,9))",
                df,
                "Clasifica al cliente de Súper Orizaba (<=10 o >10 artículos) y asigna su tiempo de cobro.",
            )
            pausa()
        elif opc == "3":
            res = mp.aceptacion_rechazo_carga(muestra, cantidad_objetivo=8)
            imp.imprimir_variables_no_uniformes(
                "MÉTODO DE ACEPTACIÓN Y RECHAZO (f(x) = 3x^2, M = 3)",
                res["df"],
                f"Eficiencia observada: {res['eficiencia_pct']:.2f}% en {res['intentos']} intentos.",
            )
            pausa()
        else:
            print("  Opción no válida. Intenta de nuevo.")


def submenu_simulacion(estado: dict) -> None:
    while True:
        imp.imprimir_encabezado('UNIDADES 1 & 7: SIMULACIÓN "SÚPER ORIZABA (LÍNEA DE CAJAS)"')
        print("  1. Ejecutar simulación de línea de cajas (30 clientes, 1 Caja Rápida + 2 Normales)")
        print("  B. Regresar al Menú Principal")
        print("  Q. Salir del programa")

        opc = input("\nSelecciona una opción: ").strip().lower()
        if opc == "1":
            muestra = _obtener_muestra_activa(estado)
            res_sim = mp.simular_super_orizaba(
                num_clientes=30,
                tasa_llegada=0.65,
                prob_rapida=0.40,
                num_cajas_rapidas=1,
                num_cajas_normales=2,
                numeros_r=muestra,
            )
            imp.imprimir_simulacion_super_orizaba(res_sim)
            pausa()
        elif opc == "b":
            break
        elif opc in ("q", "exit"):
            sys.exit(0)
        else:
            print("  Opción no válida. Intenta de nuevo.")


def menu_principal() -> None:
    estado = {
        "numeros_r": [],
        "lcg_params": None,
    }

    while True:
        imp.imprimir_encabezado('SUPERMERCADO "SÚPER ORIZABA" — SIMULACIÓN DE LÍNEA DE CAJAS')
        print(f"  Secuencia pseudoaleatoria activa: {len(estado['numeros_r'])} números r_i")
        print("-" * 72)
        print("  1. Unidad 1 & 7: Teoría de Colas (Líneas de Espera)")
        print("  2. Unidad 3: Generador Congruencial Lineal Mixto")
        print("  3. Unidad 4: Pruebas Estadísticas de Aleatoriedad (7 pruebas)")
        print("  4. Unidad 5: Variables Aleatorias No-Uniformes")
        print("  5. Unidades 1 & 7: Simulación de Línea de Cajas (Súper Orizaba)")
        print("  Q. Salir del programa")
        print("=" * 72)

        opc = input("\nSelecciona una opción: ").strip().lower()
        if opc == "1":
            submenu_teoria_colas()
        elif opc == "2":
            submenu_generador(estado)
        elif opc == "3":
            submenu_pruebas(estado)
        elif opc == "4":
            submenu_variables(estado)
        elif opc == "5":
            submenu_simulacion(estado)
        elif opc in ("q", "exit"):
            print('\n  ¡Gracias por usar el Simulador de "Súper Orizaba"!\n')
            break
        else:
            print("  Opción no válida. Ingresa 1, 2, 3, 4, 5 o Q.")


if __name__ == "__main__":
    menu_principal()

#Menu Principal