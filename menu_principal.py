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
