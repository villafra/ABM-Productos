from ConexiónStarPos import conectar_starpos
from TreeMaker import crear_arbol
from pathlib import Path
from datetime import datetime


# ============================================================
# CONFIGURACIÓN
# ============================================================

RUTA_CONTENEDOR = "ROOT[0][1][0][0][1][1][1][1]"

# None = procesar los 16 paneles.
# 0 a 15 = procesar solamente el panel indicado.
INDICE_PANEL = 0

MAX_PROFUNDIDAD = 100


# ============================================================
# DESCRIPCIÓN DE UN OBJETO
# ============================================================

def describir(nodo):
    return (
        f"Clase={type(nodo).__name__} | "
        f"Rol={getattr(nodo, 'rol', '')!r} | "
        f"Nombre={getattr(nodo, 'nombre', '')!r} | "
        f"Descripción={getattr(nodo, 'descripcion', '')!r} | "
        f"Ruta={getattr(nodo, 'ruta', '')!r}"
    )


# ============================================================
# RECORRER UN PANEL HASTA EL FONDO
# ============================================================

def recorrer_panel(nodo, ruta, salida, visitados, nivel=0):
    """
    Recorre recursivamente todos los descendientes del panel.
    Registra cada objeto, sus hijos y su ruta dentro del árbol.
    """

    sangria = "    " * nivel
    identidad = id(nodo)

    if identidad in visitados:
        salida.append(
            f"{sangria}{ruta} | [OBJETO YA VISITADO] | "
            f"{describir(nodo)}"
        )
        return

    visitados.add(identidad)

    hijos = getattr(nodo, "hijos", [])

    salida.append(
        f"{sangria}{ruta} | {describir(nodo)} | "
        f"Hijos={len(hijos)}"
    )

    for indice, hijo in enumerate(hijos):
        ruta_hijo = f"{ruta}[{indice}]"

        recorrer_panel(
            nodo=hijo,
            ruta=ruta_hijo,
            salida=salida,
            visitados=visitados,
            nivel=nivel + 1,
        )


# ============================================================
# GENERAR INFORME DE UN PANEL
# ============================================================

def generar_informe(indice, panel, ruta_panel, carpeta):
    salida = [
        "INFORME STARPOS - PANEL INDIVIDUAL",
        f"Fecha: {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"Índice del panel: {indice}",
        f"Ruta del panel: {ruta_panel}",
        "",
        "OBJETO PRINCIPAL",
        "=" * 120,
        describir(panel),
        "",
        "ÁRBOL COMPLETO DEL PANEL",
        "=" * 120,
    ]

    visitados = set()

    recorrer_panel(
        nodo=panel,
        ruta=f"PANEL[{indice}]",
        salida=salida,
        visitados=visitados,
    )

    salida.extend([
        "",
        "=" * 120,
        f"Total de objetos únicos: {len(visitados)}",
        f"Panel inspeccionado: {indice}",
    ])

    archivo = carpeta / f"Informe_Panel_{indice:02d}.txt"

    archivo.write_text(
        "\n".join(salida),
        encoding="utf-8",
    )

    return archivo, len(visitados)


# ============================================================
# MAIN
# ============================================================

def main():
    carpeta = Path(__file__).resolve().parent / "Informes_StarPOS"
    carpeta.mkdir(parents=True, exist_ok=True)

    print("Conectando con StarPOS...")

    puente = conectar_starpos()

    if puente is None:
        print("ERROR: No se pudo conectar con StarPOS.")
        return

    print("Construyendo árbol de accesibilidad...")

    try:
        starpos = crear_arbol(
            puente=puente,
            max_profundidad=MAX_PROFUNDIDAD,
        )
    except Exception as e:
        print(f"ERROR al construir el árbol: {e}")
        return

    tree_maker = getattr(starpos, "tree_maker", None)

    if tree_maker is None:
        print("ERROR: No se encontró TreeMaker.")
        return

    contenedor = tree_maker.buscar_por_ruta(RUTA_CONTENEDOR)

    if contenedor is None:
        print(f"ERROR: No se encontró la ruta {RUTA_CONTENEDOR}")
        return

    hijos = getattr(contenedor, "hijos", [])
    cantidad = len(hijos)

    print(f"Contenedor encontrado. Paneles directos: {cantidad}")

    if cantidad == 0:
        print("ERROR: El contenedor no tiene hijos.")
        return

    if INDICE_PANEL is None:
        indices = list(range(cantidad))
    else:
        if not 0 <= INDICE_PANEL < cantidad:
            print(
                f"Índice inválido: {INDICE_PANEL}. "
                f"Rango disponible: 0 a {cantidad - 1}."
            )
            return

        indices = [INDICE_PANEL]

    resumen = [
        "RESUMEN DE INFORMES STARPOS",
        f"Fecha: {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"Ruta del contenedor: {RUTA_CONTENEDOR}",
        f"Cantidad de hijos directos: {cantidad}",
        "",
    ]

    for indice in indices:
        panel = hijos[indice]
        ruta_panel = f"{RUTA_CONTENEDOR}[{indice}]"

        print(f"Procesando panel [{indice:02d}]...")

        archivo, total = generar_informe(
            indice=indice,
            panel=panel,
            ruta_panel=ruta_panel,
            carpeta=carpeta,
        )

        resumen.append(
            f"Panel {indice:02d} | "
            f"Objetos: {total} | "
            f"Archivo: {archivo.name} | "
            f"Ruta: {ruta_panel}"
        )

        print(
            f"  Guardado: {archivo.name} "
            f"({total} objetos)"
        )

    archivo_resumen = carpeta / "00_Resumen.txt"

    archivo_resumen.write_text(
        "\n".join(resumen),
        encoding="utf-8",
    )

    # Mantener referencias para utilizarlas en pasos posteriores.
    starpos.root_paneles = [
        {
            "indice": indice,
            "ruta": f"{RUTA_CONTENEDOR}[{indice}]",
            "objeto": hijos[indice],
        }
        for indice in indices
    ]

    print()
    print("=" * 70)
    print("PROCESO FINALIZADO")
    print(f"Paneles procesados: {len(indices)}")
    print(f"Carpeta de salida: {carpeta}")
    print(f"Resumen: {archivo_resumen.name}")
    print("=" * 70)


if __name__ == "__main__":
    main()