from dataclasses import dataclass, field
from typing import Any, Optional

@dataclass
class objStarPosMenu:
    # ========================================================
    # PROPIEDADES DE LA VENTANA
    # ========================================================
    titulo: str = "StarPOS - 1.7.0"
    hwnd: Optional[int] = None
    visible: bool = False
    # ========================================================
    # CONEXIÓN CON JAVA ACCESS BRIDGE
    # ========================================================
    puente: Any = field(default=None, repr=False, compare=False)
    contexto: Any = field(default=None, repr=False, compare=False)
    # ========================================================
    # INFORMACIÓN DEL ÁRBOL
    # ========================================================
    menus: list = field(default_factory=list)
    botones: list = field(default_factory=list)
    paneles: list = field(default_factory=list)
    # Último resultado de inspección, solo en memoria.
    ultima_inspeccion: Any = field(default=None, repr=False)
    # ========================================================
    # ESTADO
    # ========================================================
    conectado: bool = False
    ultimo_error: Optional[str] = None
    # ========================================================
    # VALIDACIONES
    # ========================================================
    def validar_conexion(self) -> bool:
        self.conectado = (
            self.puente is not None
            and self.contexto is not None
        )

        if self.conectado:
            self.ultimo_error = None
        else:
            self.ultimo_error = (
                "Falta el puente o el contexto de Java Access Bridge."
            )

        return self.conectado
    # ========================================================
    # INFORMACIÓN DEL CONTEXTO
    # ========================================================
    def obtener_info_contexto(self, contexto=None):
        if self.puente is None:
            raise RuntimeError(
                "No hay un puente Java Access Bridge."
            )

        objetivo = (
            contexto if contexto is not None else self.contexto
        )

        if objetivo is None:
            raise RuntimeError(
                "No hay un contexto Java disponible."
            )

        try:
            return self.puente.get_context_info(objetivo)
        except Exception as error:
            self.ultimo_error = str(error)
            raise
    # ========================================================
    # ÁRBOL DE COMPONENTES
    # ========================================================
    def obtener_cantidad_hijos(self, contexto=None) -> int:
        if self.puente is None:
            raise RuntimeError(
                "No hay un puente Java Access Bridge."
            )

        objetivo = (
            contexto if contexto is not None else self.contexto
        )

        if objetivo is None:
            raise RuntimeError(
                "No hay un contexto Java disponible."
            )

        try:
            return self.puente.get_visible_children_count(
                objetivo
            )
        except Exception as error:
            self.ultimo_error = str(error)
            raise

    def obtener_hijo(self, indice: int, contexto=None):
        if self.puente is None:
            raise RuntimeError(
                "No hay un puente Java Access Bridge."
            )

        objetivo = (
            contexto if contexto is not None else self.contexto
        )

        if objetivo is None:
            raise RuntimeError(
                "No hay un contexto Java disponible."
            )

        if not isinstance(indice, int) or indice < 0:
            raise ValueError(
                "El índice debe ser un entero no negativo."
            )

        cantidad = self.obtener_cantidad_hijos(objetivo)

        if indice >= cantidad:
            raise IndexError(
                f"Índice {indice} fuera de rango. "
                f"Cantidad de hijos: {cantidad}."
            )

        try:
            return self.puente.get_child_context(
                objetivo,
                indice,
            )
        except Exception as error:
            self.ultimo_error = str(error)
            raise
    # ========================================================
    # ADMINISTRACIÓN DE MENÚS
    # ========================================================
    def agregar_menu(self, menu) -> None:
        if menu not in self.menus:
            self.menus.append(menu)

    def buscar_menu(self, nombre: str):
        nombre_buscado = (nombre or "").strip().casefold()
        return next(
            (
                menu
                for menu in self.menus
                if getattr(menu, "nombre", "").strip().casefold()
                == nombre_buscado
            ),
            None,
        )
    
    # ========================================================
    # ADMINISTRACIÓN DE BOTONES
    # ========================================================
    def agregar_boton(self, boton) -> None:
        nombre = getattr(boton, "nombre", None)

        if nombre:
            existente = self.buscar_boton(nombre)

            if existente is not None:
                return

        self.botones.append(boton)

    def buscar_boton(self, nombre: str):
        nombre_buscado = (nombre or "").strip().casefold()

        # Primero buscar entre las opciones de los menús.
        for menu in self.menus:
            buscar_opcion = getattr(menu, "buscar_boton", None)

            if callable(buscar_opcion):
                boton = buscar_opcion(nombre)

                if boton is not None:
                    return boton

            # Compatibilidad con la versión anterior de Menu,
            # que almacenaba sus opciones en menu.opciones.
            opciones = getattr(menu, "opciones", [])

            for opcion in opciones:
                nombre_opcion = getattr(
                    opcion, "nombre", ""
                ).strip().casefold()

                if nombre_opcion == nombre_buscado:
                    return opcion

        # Buscar también en la colección general de botones.
        return next(
            (
                boton
                for boton in self.botones
                if getattr(boton, "nombre", "").strip().casefold()
                == nombre_buscado
            ),
            None,
        )
    # ========================================================
    # ADMINISTRACIÓN DE PANELES
    # ========================================================
    def agregar_panel(self, panel) -> None:
        if panel not in self.paneles:
            self.paneles.append(panel)
    # ========================================================
    # INSPECCIÓN
    # ========================================================
    def guardar_inspeccion(self, resultado: Any) -> None:
        self.ultima_inspeccion = resultado
    # ========================================================
    # DIAGNÓSTICO
    # ========================================================
    def resumen(self) -> dict:
        return {
            "titulo": self.titulo,
            "hwnd": self.hwnd,
            "visible": self.visible,
            "conectado": self.validar_conexion(),
            "menus": len(self.menus),
            "paneles": len(self.paneles),
            "botones": len(self.botones),
            "ultimo_error": self.ultimo_error,
        }

    def mostrar_resumen(self) -> None:
        print("=" * 55)
        print("OBJETO STARPOS MENU")
        print("=" * 55)

        for propiedad, valor in self.resumen().items():
            print(f"{propiedad}: {valor}")

        print("=" * 55)