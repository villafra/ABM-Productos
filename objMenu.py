from dataclasses import dataclass, field
from typing import Any, Optional
from objPushButton import PushButton


@dataclass
class Menu:
    # ========================================================
    # IDENTIFICACIÓN
    # ========================================================
    nombre: str
    descripcion: str = ""
    ruta: str = ""

    # ========================================================
    # REFERENCIAS A JAVA ACCESS BRIDGE
    # ========================================================
    puente: Any = field(default=None, repr=False, compare=False)
    contexto: Any = field(default=None, repr=False, compare=False)
    contexto_padre: Any = field(default=None, repr=False, compare=False)

    # Información original del contexto Java.
    info_contexto: Any = field(default=None, repr=False, compare=False)

    # ========================================================
    # BOTONES DEL MENÚ
    # ========================================================
    botones: list[PushButton] = field(default_factory=list)

    # Compatibilidad con el modelo de árbol anterior:
    # opciones son los botones asociados al menú.
    opciones: list[PushButton] = field(default_factory=list)

    # Panel que contiene las opciones del menú.
    panel_opciones: Any = field(default=None, repr=False, compare=False)

    # Botón principal o seleccionado de este menú.
    boton: Optional[PushButton] = field(
        default=None,
        repr=False,
        compare=False,
    )

    # ========================================================
    # ESTADO
    # ========================================================
    habilitado: bool = True
    visible: bool = True
    ultimo_error: Optional[str] = None

    # ========================================================
    # ADMINISTRACIÓN DE BOTONES
    # ========================================================
    def agregar_boton(self, boton: PushButton) -> None:
        if boton is None:
            return

        nombre = getattr(boton, "nombre", None)

        if not nombre:
            self.ultimo_error = (
                "No se puede agregar un botón sin nombre."
            )
            return

        existente = self.buscar_boton(nombre)

        if existente is None:
            self.botones.append(boton)

        # Mantener ambas colecciones sincronizadas.
        existente_opcion = next(
            (
                opcion
                for opcion in self.opciones
                if getattr(opcion, "nombre", "").strip().casefold()
                == nombre.strip().casefold()
            ),
            None,
        )

        if existente_opcion is None:
            self.opciones.append(boton)

        self.ultimo_error = None

    def quitar_boton(self, nombre: str) -> bool:
        nombre_buscado = (nombre or "").strip().casefold()
        eliminado = False

        for coleccion in (self.botones, self.opciones):
            for indice in range(len(coleccion) - 1, -1, -1):
                boton_actual = coleccion[indice]
                nombre_actual = getattr(
                    boton_actual, "nombre", ""
                ).strip().casefold()

                if nombre_actual == nombre_buscado:
                    objeto_eliminado = coleccion.pop(indice)

                    if self.boton is objeto_eliminado:
                        self.boton = None

                    eliminado = True

        if eliminado:
            self.ultimo_error = None

        return eliminado

    def buscar_boton(self, nombre: str) -> Optional[PushButton]:
        nombre_buscado = (nombre or "").strip().casefold()

        if not nombre_buscado:
            return None

        # Buscar primero en la colección principal.
        for boton in self.botones:
            nombre_actual = getattr(
                boton, "nombre", ""
            ).strip().casefold()

            if nombre_actual == nombre_buscado:
                return boton

        # Compatibilidad con opciones cargadas desde TreeMaker.
        for boton in self.opciones:
            nombre_actual = getattr(
                boton, "nombre", ""
            ).strip().casefold()

            if nombre_actual == nombre_buscado:
                return boton

        return None

    def seleccionar_boton(
        self,
        nombre: str,
    ) -> Optional[PushButton]:
        boton = self.buscar_boton(nombre)

        if boton is None:
            self.ultimo_error = (
                f"No se encontró el botón {nombre!r} "
                f"en el menú {self.nombre!r}."
            )
            return None

        self.boton = boton
        self.ultimo_error = None

        return boton

    def limpiar_boton_seleccionado(self) -> None:
        self.boton = None

    # ========================================================
    # ACCESO A LAS OPCIONES
    # ========================================================
    def listar_botones(self) -> list[PushButton]:
        # Evitar duplicados si ambas colecciones contienen
        # referencias a los mismos objetos.
        resultado = []
        nombres_vistos = set()

        for boton in self.botones + self.opciones:
            nombre = getattr(boton, "nombre", None)

            if nombre is None:
                continue

            clave = nombre.strip().casefold()

            if clave not in nombres_vistos:
                nombres_vistos.add(clave)
                resultado.append(boton)

        return resultado

    def listar_opciones(self) -> list[PushButton]:
        return self.listar_botones()

    def contiene_boton(self, nombre: str) -> bool:
        return self.buscar_boton(nombre) is not None

    @property
    def cantidad_botones(self) -> int:
        return len(self.listar_botones())

    @property
    def cantidad_opciones(self) -> int:
        return self.cantidad_botones

    # ========================================================
    # ASOCIACIÓN DEL PANEL DE OPCIONES
    # ========================================================
    def establecer_panel_opciones(self, panel: Any) -> None:
        self.panel_opciones = panel

        if panel is not None:
            self.ultimo_error = None

    # ========================================================
    # ESTADO
    # ========================================================
    def establecer_estado(
        self,
        *,
        habilitado: Optional[bool] = None,
        visible: Optional[bool] = None,
    ) -> None:
        if habilitado is not None:
            self.habilitado = bool(habilitado)

        if visible is not None:
            self.visible = bool(visible)

    # ========================================================
    # DIAGNÓSTICO
    # ========================================================
    def resumen(self) -> dict:
        return {
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "ruta": self.ruta,
            "visible": self.visible,
            "habilitado": self.habilitado,
            "tiene_contexto": self.contexto is not None,
            "tiene_puente": self.puente is not None,
            "tiene_panel_opciones": self.panel_opciones is not None,
            "cantidad_botones": self.cantidad_botones,
            "boton_seleccionado": (
                getattr(self.boton, "nombre", None)
                if self.boton is not None
                else None
            ),
            "ultimo_error": self.ultimo_error,
        }

    def mostrar_resumen(self) -> None:
        print("=" * 55)
        print(f"MENÚ: {self.nombre}")
        print("=" * 55)

        for propiedad, valor in self.resumen().items():
            print(f"{propiedad}: {valor}")

        print("\nBotones registrados:")

        botones = self.listar_botones()

        if not botones:
            print("  (ninguno)")
        else:
            for indice, boton in enumerate(botones, start=1):
                nombre = getattr(
                    boton, "nombre", repr(boton)
                )
                print(f"  {indice}. {nombre}")

        print("=" * 55)

    # ========================================================
    # REPRESENTACIÓN COMO TEXTO
    # ========================================================
    def __str__(self) -> str:
        return (
            f"Menu(nombre={self.nombre!r}, "
            f"cantidad_botones={self.cantidad_botones})"
        )