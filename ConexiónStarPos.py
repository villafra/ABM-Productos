import os
import queue
import threading
import ctypes
import ctypes.wintypes
from pathlib import Path

# DLL de Java Access Bridge de 64 bits
os.environ["RC_JAVA_ACCESS_BRIDGE_DLL"] = (
    r"C:\Windows\System32\WindowsAccessBridge-64.dll"
)

# Configuración de logs antes de importar JABWrapper
directorio_log = Path(os.environ.get("TEMP", ".")) / "StarPos" / "logs"
directorio_log.mkdir(parents=True, exist_ok=True)

ruta_log = directorio_log / "jabwrapper.log"

os.environ["LOG_PATH"] = str(ruta_log)
os.environ["JAB_LOG_PATH"] = str(ruta_log)
os.environ["ROBOT_ARTIFACTS"] = str(directorio_log.parent)

from JABWrapper.jab_wrapper import JavaAccessBridgeWrapper


TITULO_VENTANA = "StarPOS - 1.7.0"


def _iniciar_puente(cola):
    try:
        puente = JavaAccessBridgeWrapper()
        cola.put(("OK", puente))

        user32 = ctypes.windll.user32
        mensaje = ctypes.wintypes.MSG()

        while True:
            resultado = user32.GetMessageW(
                ctypes.byref(mensaje), None, 0, 0
            )

            if resultado <= 0:
                break

            user32.TranslateMessage(ctypes.byref(mensaje))
            user32.DispatchMessageW(ctypes.byref(mensaje))

    except Exception as error:
        cola.put(("ERROR", repr(error)))


def conectar_starpos():
    cola = queue.Queue()

    hilo = threading.Thread(
        target=_iniciar_puente,
        args=(cola,),
        daemon=True
    )
    hilo.start()

    try:
        estado, resultado = cola.get(timeout=20)
    except queue.Empty:
        raise TimeoutError(
            "Java Access Bridge no respondió en 20 segundos."
        )

    if estado != "OK":
        raise RuntimeError(
            f"Error al inicializar Java Access Bridge: {resultado}"
        )

    puente = resultado
    print("Java Access Bridge inicializado.")

    puente.switch_window_by_title(TITULO_VENTANA)

    print("Ventana de StarPOS encontrada.")
    print("Objeto JavaAccessBridgeWrapper devuelto.")

    return puente
