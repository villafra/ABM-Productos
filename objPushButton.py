from dataclasses import dataclass, field
from typing import Any, Optional
from JABWrapper.jab_types import AccessibleActionsToDo

@dataclass
class PushButton:
    # ========================================================
    # IDENTIFICACIÓN
    # ========================================================
    nombre: str
    descripcion: str = ""
    rol: str = "push button"
    texto: str = ""
    # ========================================================
    # UBICACIÓN EN LA INTERFAZ
    # ========================================================
    ruta: str = ""
    indice: Optional[int] = None
    hwnd: Optional[int] = None
    # ========================================================
    # CONEXIÓN CON JAVA ACCESS BRIDGE
    # ========================================================
    puente: Any = field(default=None, repr=False, compare=False)
    contexto: Any = field(default=None, repr=False, compare=False)
    contexto_padre: Any = field(default=None, repr=False, compare=False)
    # Información original devuelta por Java Access Bridge.
    info_contexto: Any = field(default=None, repr=False, compare=False)
    # ========================================================
    # GEOMETRÍA
    # ========================================================
    x: Optional[int] = None
    y: Optional[int] = None
    ancho: Optional[int] = None
    alto: Optional[int] = None
    # ========================================================
    # ESTADO
    # ========================================================
    habilitado: bool = True
    visible: bool = True
    seleccionado: bool = False
    ultimo_error: Optional[str] = None
    # Acciones accesibles detectadas, si están disponibles.
    acciones: list = field(default_factory=list)
    # ========================================================
    # PROPIEDADES
    # ========================================================
    @property
    def tiene_contexto(self) -> bool:
        return self.contexto is not None
    @property
    def tiene_geometria(self) -> bool:
        return all(
            valor is not None
            for valor in (
                self.x,
                self.y,
                self.ancho,
                self.alto,
            )
        )
    @property
    def centro(self):
        if not self.tiene_geometria:
            return None

        return (
            self.x + self.ancho // 2,
            self.y + self.alto // 2,
        )
    # ========================================================
    # ACTUALIZACIÓN DE INFORMACIÓN
    # ========================================================
    def actualizar_info(self, info: Any) -> None:
        self.info_contexto = info
        self.ultimo_error = None

    def actualizar_geometria(
        self,
        x: int,
        y: int,
        ancho: int,
        alto: int,
    ) -> None:
        if ancho < 0 or alto < 0:
            raise ValueError(
                "El ancho y el alto no pueden ser negativos."
            )
        self.x = x
        self.y = y
        self.ancho = ancho
        self.alto = alto

    def actualizar_acciones(self, acciones) -> None:
        self.acciones = list(acciones or [])
    # ========================================================
    # ESTADO DEL BOTÓN
    # ========================================================
    def marcar_seleccionado(
        self,
        seleccionado: bool = True,
    ) -> None:
        self.seleccionado = bool(seleccionado)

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
    # EJECUCIÓN DE ACCIONES
    # ========================================================
    def click(self, puente=None) -> bool:
        puente_activo = (
            puente if puente is not None else self.puente
        )

        if puente_activo is None:
            self.ultimo_error = (
                "No hay un puente Java Access Bridge asociado "
                "al botón."
            )
            raise RuntimeError(self.ultimo_error)

        if self.contexto is None:
            self.ultimo_error = (
                f"El botón {self.nombre!r} no tiene "
                "un contexto Java asociado."
            )
            raise RuntimeError(self.ultimo_error)

        if not self.habilitado:
            self.ultimo_error = (
                f"El botón {self.nombre!r} está deshabilitado."
            )
            raise RuntimeError(self.ultimo_error)

        try:
            # Obtener las acciones disponibles para este botón.
            disponibles = (
                puente_activo.get_accessible_actions(
                    self.contexto
                )
            )

            acciones_validas = {
                "click",
                "hacer clic",
                "clic",
            }

            accion_clic = None
            acciones_encontradas = []

            for indice in range(disponibles.actionsCount):
                nombre_accion = (
                    disponibles.actionInfo[indice].name.strip()
                )

                acciones_encontradas.append(nombre_accion)

                if nombre_accion.casefold() in acciones_validas:
                    accion_clic = nombre_accion
                    break

            self.actualizar_acciones(acciones_encontradas)

            if accion_clic is None:
                raise RuntimeError(
                    f"El botón {self.nombre!r} no ofrece "
                    "una acción de clic reconocida. "
                    f"Acciones encontradas: "
                    f"{acciones_encontradas}"
                )

            acciones = AccessibleActionsToDo()
            acciones.actionsCount = 1
            acciones.actions[0].name = accion_clic

            puente_activo.do_accessible_actions(
                self.contexto,
                acciones,
            )

            self.ultimo_error = None

            print(
                f"Clic enviado al botón: {self.nombre} "
                f"(acción: {accion_clic})"
            )

            return True

        except Exception as error:
            self.ultimo_error = str(error)
            raise
    # ========================================================
    # DIAGNÓSTICO
    # ========================================================
    def resumen(self) -> dict:
        return {
            "nombre": self.nombre,
            "texto": self.texto,
            "descripcion": self.descripcion,
            "rol": self.rol,
            "ruta": self.ruta,
            "indice": self.indice,
            "hwnd": self.hwnd,
            "tiene_contexto": self.tiene_contexto,
            "tiene_puente": self.puente is not None,
            "habilitado": self.habilitado,
            "visible": self.visible,
            "seleccionado": self.seleccionado,
            "geometria": {
                "x": self.x,
                "y": self.y,
                "ancho": self.ancho,
                "alto": self.alto,
            },
            "centro": self.centro,
            "acciones": list(self.acciones),
            "ultimo_error": self.ultimo_error,
        }

    def mostrar_resumen(self) -> None:
        print("=" * 55)
        print(f"PUSHBUTTON: {self.nombre}")
        print("=" * 55)

        for propiedad, valor in self.resumen().items():
            print(f"{propiedad}: {valor}")

        print("=" * 55)
    # ========================================================
    # REPRESENTACIÓN COMO TEXTO
    # ========================================================
    def __str__(self) -> str:
        return (
            f"PushButton(nombre={self.nombre!r}, "
            f"rol={self.rol!r}, ruta={self.ruta!r})"
        )