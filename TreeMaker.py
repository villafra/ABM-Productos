from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from objStarPosMenu import objStarPosMenu
from objMenu import Menu
from objPushButton import PushButton

# ============================================================
# NODO GENERICO DEL ARBOL
# ============================================================
@dataclass
class NodoAccesibilidad:
    nombre: str = ""
    rol: str = ""
    descripcion: str = ""
    contexto: Any = None
    contexto_padre: Any = None
    info_contexto: Any = None
    padre: Any = None
    hijos: List[Any] = field(default_factory=list)
    propiedades: Dict[str, Any] = field(default_factory=dict)

    def agregar_hijo(self, hijo: Any) -> None:
        if hijo is None:
            return

        if hijo not in self.hijos:
            self.hijos.append(hijo)

        try:
            hijo.padre = self
        except Exception:
            pass

# ============================================================
# TREE MAKER
# ============================================================
class TreeMaker:

    def __init__(
        self,
        puente: Any,
        max_profundidad: int = 40,
    ):
        self.puente = puente
        self.max_profundidad = max_profundidad

        self.raiz: Optional[objStarPosMenu] = None
        self.nodos: List[Any] = []
        self.menus: List[Menu] = []
        self.botones: List[PushButton] = []
        self.menus_por_nombre: Dict[str, Menu] = {}
        self.botones_por_nombre: Dict[str, PushButton] = {}

    # ========================================================
    # NORMALIZACION
    # ========================================================
    @staticmethod
    def _normalizar(texto: Any) -> str:
        if texto is None:
            return ""
        return str(texto).strip().casefold()

    # ========================================================
    # BUSCAR NODO POR RUTA
    # ========================================================
    def buscar_por_ruta(self, ruta: str) -> Optional[Any]:
        return next(
            (
                nodo
                for nodo in self.nodos
                if getattr(nodo, "ruta", None) == ruta
            ),
            None,
        )
    # ========================================================
    # INSPECCIONAR LOS HIJOS DIRECTOS DE UNA RUTA
    # ========================================================
    def inspeccionar_hijos(self, ruta: str) -> None:

        nodo = self.buscar_por_ruta(ruta)

        if nodo is None:
            print(f"No se encontró la ruta: {ruta}")
            return

        print(f"\nNodo: {nodo.nombre!r}")
        print(f"Rol: {nodo.rol!r}")
        print(f"Ruta: {nodo.ruta}")
        print(f"Cantidad de hijos: {len(getattr(nodo, 'hijos', []))}")

        for indice, hijo in enumerate(
            getattr(nodo, "hijos", [])
        ):
            print(
                f"[{indice}] "
                f"Nombre={getattr(hijo, 'nombre', '')!r} | "
                f"Rol={getattr(hijo, 'rol', '')!r} | "
                f"Ruta={getattr(hijo, 'ruta', '')!r} | "
                f"Hijos={len(getattr(hijo, 'hijos', []))}"
            )

    # ========================================================
    # INSPECCIONAR TODO EL SUBARBOL DE UNA RUTA
    # ========================================================
    def inspeccionar_subarbol(self, ruta: str) -> None:

        nodo = self.buscar_por_ruta(ruta)

        if nodo is None:
            print(f"No se encontró la ruta: {ruta}")
            return

        def recorrer(actual, nivel=0):
            sangria = "    " * nivel

            print(
                f"{sangria}"
                f"Rol={getattr(actual, 'rol', '')!r} | "
                f"Nombre={getattr(actual, 'nombre', '')!r} | "
                f"Ruta={getattr(actual, 'ruta', '')!r} | "
                f"Clase={type(actual).__name__}"
            )

            for hijo in getattr(actual, "hijos", []):
                recorrer(hijo, nivel + 1)

        recorrer(nodo)


    # ========================================================
    # OBTENER INFORMACION DE UN CONTEXTO
    # ========================================================
    def _obtener_info(self, contexto: Any) -> Any:
        if contexto is None:
            return None

        try:
            return self.puente.get_context_info(contexto)
        except Exception:
            return None

    # ========================================================
    # OBTENER CANTIDAD DE HIJOS
    # ========================================================
    def _obtener_cantidad_hijos(
        self,
        contexto: Any,
        info: Any = None,
    ) -> int:
        if contexto is None:
            return 0

        if info is None:
            info = self._obtener_info(contexto)

        if info is None:
            return 0

        try:
            return int(info.childrenCount)
        except Exception:
            return 0

    # ========================================================
    # OBTENER HIJO
    # ========================================================
    def _obtener_hijo(
        self,
        contexto: Any,
        indice: int,
    ) -> Any:
        if contexto is None:
            return None

        try:
            return self.puente.get_child_context(
                contexto,
                indice,
            )
        except Exception:
            return None

    # ========================================================
    # CREAR OBJETO PARA EL NODO
    # ========================================================
    def _crear_objeto(
        self,
        nombre: str,
        rol: str,
        descripcion: str,
        contexto: Any,
        contexto_padre: Any,
        info: Any,
        padre: Any,
    ) -> Any:

        nombre_normalizado = self._normalizar(nombre)
        rol_normalizado = self._normalizar(rol)

        # ----------------------------------------------------
        # RAIZ STARPOS
        # ----------------------------------------------------
        if (
            "starpos" in nombre_normalizado
            and rol_normalizado == "frame"
        ):
            objeto = objStarPosMenu(
                titulo=nombre or "StarPOS - 1.7.0",
                hwnd=getattr(self.puente, "hwnd", None),
                visible=True,
            )

            objeto.nombre = nombre
            objeto.rol = rol
            objeto.descripcion = descripcion
            objeto.contexto = contexto
            objeto.contexto_padre = contexto_padre
            objeto.info_contexto = info
            objeto.ruta = "ROOT"
            objeto.propiedades = {}
            objeto.padre = padre
            objeto.hijos = []
            objeto.puente = self.puente

            return objeto

        # ----------------------------------------------------
        # MENUS PRINCIPALES
        # ----------------------------------------------------
        if (
            rol_normalizado == "push button"
            and nombre_normalizado in {
                "principal",
                "administración",
                "administracion",
                "sistema",
            }
        ):
            objeto = Menu(
                nombre=nombre,
                descripcion=descripcion,
                puente=self.puente,
                contexto=contexto,
                contexto_padre=contexto_padre,
                info_contexto=info,
            )

            objeto.padre = padre
            objeto.hijos = []
            objeto.ruta = ""

            return objeto

        # ----------------------------------------------------
        # PUSH BUTTON
        # ----------------------------------------------------
        if rol_normalizado == "push button":
            objeto = PushButton(
                nombre=nombre,
                descripcion=descripcion,
                rol="push button",
                texto=nombre,
                contexto=contexto,
                contexto_padre=contexto_padre,
                info_contexto=info,
                puente=self.puente,
            )

            objeto.padre = padre
            objeto.hijos = []
            objeto.ruta = ""

            return objeto

        # ----------------------------------------------------
        # NODO GENERICO
        # ----------------------------------------------------
        return NodoAccesibilidad(
            nombre=nombre,
            rol=rol,
            descripcion=descripcion,
            contexto=contexto,
            contexto_padre=contexto_padre,
            info_contexto=info,
            padre=padre,
        )

    # ========================================================
    # REGISTRAR OBJETO
    # ========================================================
    def _registrar_objeto(self, objeto: Any) -> None:
        if objeto is None:
            return

        self.nodos.append(objeto)

        # ----------------------------------------------------
        # MENU
        # ----------------------------------------------------
        if isinstance(objeto, Menu):
            if objeto not in self.menus:
                self.menus.append(objeto)

            nombre = self._normalizar(
                getattr(objeto, "nombre", "")
            )

            if nombre:
                self.menus_por_nombre[nombre] = objeto

            if self.raiz is not None:
                try:
                    self.raiz.agregar_menu(objeto)
                except Exception:
                    pass

        # ----------------------------------------------------
        # PUSH BUTTON
        # ----------------------------------------------------
        elif isinstance(objeto, PushButton):
            if objeto not in self.botones:
                self.botones.append(objeto)

            nombre = self._normalizar(
                getattr(objeto, "nombre", "")
            )

            if nombre:
                self.botones_por_nombre[nombre] = objeto

            if self.raiz is not None:
                try:
                    self.raiz.agregar_boton(objeto)
                except Exception:
                    pass

    # ========================================================
    # CONSTRUIR ARBOL
    # ========================================================
    def _construir_nodo(
        self,
        contexto: Any,
        contexto_padre: Any = None,
        padre: Any = None,
        ruta: str = "ROOT",
        profundidad: int = 0,
    ) -> Any:

        if contexto is None:
            return None

        if profundidad > self.max_profundidad:
            return None

        info = self._obtener_info(contexto)

        if info is None:
            return None

        nombre = getattr(info, "name", "") or ""
        rol = getattr(info, "role", "") or ""
        descripcion = getattr(info, "description", "") or ""

        objeto = self._crear_objeto(
            nombre=nombre,
            rol=rol,
            descripcion=descripcion,
            contexto=contexto,
            contexto_padre=contexto_padre,
            info=info,
            padre=padre,
        )

        if objeto is None:
            return None

        try:
            objeto.ruta = ruta
        except Exception:
            pass

        try:
            objeto.puente = self.puente
        except Exception:
            pass

        self._registrar_objeto(objeto)

        cantidad_hijos = self._obtener_cantidad_hijos(
            contexto,
            info,
        )

        for indice in range(cantidad_hijos):
            hijo_contexto = self._obtener_hijo(
                contexto,
                indice,
            )

            if hijo_contexto is None:
                continue

            ruta_hijo = f"{ruta}[{indice}]"

            hijo = self._construir_nodo(
                contexto=hijo_contexto,
                contexto_padre=contexto,
                padre=objeto,
                ruta=ruta_hijo,
                profundidad=profundidad + 1,
            )

            if hijo is None:
                continue

            try:
                objeto.agregar_hijo(hijo)
            except Exception:
                try:
                    if not hasattr(objeto, "hijos"):
                        objeto.hijos = []

                    objeto.hijos.append(hijo)
                    hijo.padre = objeto
                except Exception:
                    pass

        return objeto

    # ========================================================
    # ASOCIAR BOTONES A MENUS
    # ========================================================
    def _asociar_botones_menus(self) -> None:
        for menu in self.menus:
            padre = getattr(menu, "padre", None)

            if padre is None:
                continue

            hijos = getattr(padre, "hijos", [])

            if not hijos:
                continue

            indice_menu = -1

            for indice, hijo in enumerate(hijos):
                if hijo is menu:
                    indice_menu = indice
                    break

            if indice_menu < 0:
                continue

            panel_opciones = None

            for siguiente in hijos[indice_menu + 1:]:
                rol = self._normalizar(
                    getattr(siguiente, "rol", "")
                )

                if rol == "panel":
                    panel_opciones = siguiente
                    break

                nombre_siguiente = self._normalizar(
                    getattr(siguiente, "nombre", "")
                )

                if nombre_siguiente in {
                    "principal",
                    "administración",
                    "administracion",
                    "sistema",
                }:
                    break

            if panel_opciones is None:
                continue

            try:
                menu.establecer_panel_opciones(
                    panel_opciones
                )
            except Exception:
                menu.panel_opciones = panel_opciones

            try:
                menu.botones.clear()
            except Exception:
                menu.botones = []

            try:
                menu.opciones.clear()
            except Exception:
                menu.opciones = []

            for hijo in getattr(
                panel_opciones,
                "hijos",
                [],
            ):
                if not isinstance(hijo, PushButton):
                    continue

                menu.agregar_boton(hijo)

                try:
                    hijo.menu = menu
                except Exception:
                    pass

    # ========================================================
    # CREAR ARBOL PUBLICO
    # ========================================================
    def crear(self) -> objStarPosMenu:
        if self.puente is None:
            raise RuntimeError(
                "No se recibió un objeto Java Access Bridge."
            )

        contexto_raiz = getattr(
            self.puente,
            "context",
            None,
        )

        if contexto_raiz is None:
            raise RuntimeError(
                "El Java Access Bridge no tiene "
                "un contexto raíz válido."
            )

        self.nodos.clear()
        self.menus.clear()
        self.botones.clear()
        self.menus_por_nombre.clear()
        self.botones_por_nombre.clear()
        self.raiz = None
        raiz = self._construir_nodo(
            contexto=contexto_raiz,
            contexto_padre=None,
            padre=None,
            ruta="ROOT",
            profundidad=0,
        )

        if raiz is None:
            raise RuntimeError(
                "No se pudo construir el árbol "
                "de accesibilidad de StarPOS."
            )

        if not isinstance(raiz, objStarPosMenu):
            raise RuntimeError(
                "El contexto raíz no corresponde "
                "a StarPOS."
            )

        self.raiz = raiz

        self._asociar_botones_menus()

        try:
            self.raiz.menus = self.menus
        except Exception:
            pass

        try:
            self.raiz.botones = self.botones
        except Exception:
            pass

        try:
            self.raiz.paneles = [
                nodo
                for nodo in self.nodos
                if self._normalizar(
                    getattr(nodo, "rol", "")
                ) == "panel"
            ]
        except Exception:
            pass

        try:
            self.raiz.arbol = self.raiz
        except Exception:
            pass

        try:
            self.raiz.nodos = self.nodos
        except Exception:
            pass

        return self.raiz

# ============================================================
# FUNCION PUBLICA
# ============================================================
def crear_arbol(
    puente: Any,
    max_profundidad: int = 30,
    mostrar_arbol: bool = False,
) -> objStarPosMenu:

    tree = TreeMaker(
        puente=puente,
        max_profundidad=max_profundidad,
    )

    raiz = tree.crear()
    raiz.tree_maker = tree
    return raiz
