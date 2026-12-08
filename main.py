"""Punto de entrada del Sistema bancario de escritorio.

Uso:
    python main.py            # abre la aplicación (base: datos/banco.db)
    python main.py --demo     # además crea la cuenta ficticia 0001 (Ana López) si la base está vacía
    python main.py --db RUTA  # usa otro archivo de base de datos
"""

import argparse
from pathlib import Path

from banco.base_datos import GestorBaseDatos
from banco.servicio import ServicioBancario

RUTA_BASE_PREDETERMINADA = Path(__file__).resolve().parent / "datos" / "banco.db"


def sembrar_datos_demo(servicio: ServicioBancario) -> None:
    """Crea datos ficticios solo si todavía no existe la cuenta 0001."""
    try:
        servicio.buscar_cuenta("0001")
    except Exception:
        servicio.abrir_cuenta("Ana López")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sistema bancario de escritorio")
    parser.add_argument("--db", default=str(RUTA_BASE_PREDETERMINADA), help="ruta del archivo SQLite")
    parser.add_argument("--demo", action="store_true", help="crea la cuenta ficticia de Ana López")
    argumentos = parser.parse_args()

    servicio = ServicioBancario(GestorBaseDatos(argumentos.db))
    if argumentos.demo:
        sembrar_datos_demo(servicio)

    from banco.interfaz import AplicacionBancaria  # import tardío: las pruebas no requieren Tk

    AplicacionBancaria(servicio).mainloop()


if __name__ == "__main__":
    main()
