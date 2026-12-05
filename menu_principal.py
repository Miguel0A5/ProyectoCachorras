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

