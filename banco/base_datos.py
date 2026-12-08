"""Acceso a datos con SQLite.

Esta capa solo conoce SQL: no contiene reglas bancarias. Todas las consultas
son parametrizadas (marcadores ``?``), nunca se concatenan valores en el SQL.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, List, Optional

from banco.modelos import Cuenta, Movimiento, TipoOperacion

ESQUEMA_SQL = """
CREATE TABLE IF NOT EXISTS cuentas (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_cuenta   TEXT UNIQUE,
    titular         TEXT NOT NULL CHECK (length(trim(titular)) > 0),
    saldo_centavos  INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0),
    fecha_apertura  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS movimientos (
    id                          INTEGER PRIMARY KEY AUTOINCREMENT,
    cuenta_id                   INTEGER NOT NULL REFERENCES cuentas(id),
    tipo_operacion              TEXT NOT NULL
                                CHECK (tipo_operacion IN ('DEPOSITO', 'RETIRO')),
    importe_centavos            INTEGER NOT NULL CHECK (importe_centavos > 0),
    saldo_resultante_centavos   INTEGER NOT NULL CHECK (saldo_resultante_centavos >= 0),
    fecha                       TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_movimientos_cuenta ON movimientos (cuenta_id, id);
"""


class GestorBaseDatos:
    """Administra la conexión SQLite y las transacciones."""

    def __init__(self, ruta_archivo: str):
        if ruta_archivo != ":memory:":
            Path(ruta_archivo).parent.mkdir(parents=True, exist_ok=True)
        # isolation_level=None: las transacciones se controlan de forma explícita.
        self._conexion = sqlite3.connect(ruta_archivo, isolation_level=None)
        self._conexion.row_factory = sqlite3.Row
        self._conexion.execute("PRAGMA foreign_keys = ON")
        self.inicializar_esquema()

    @property
    def conexion(self) -> sqlite3.Connection:
        return self._conexion

    def inicializar_esquema(self) -> None:
        """Crea las tablas si no existen (seguro de ejecutar muchas veces)."""
        self._conexion.executescript(ESQUEMA_SQL)

    @contextmanager
    def transaccion(self) -> Iterator[sqlite3.Connection]:
        """Agrupa varias escrituras en una sola transacción atómica.

        Si ocurre cualquier excepción dentro del bloque, se hace ROLLBACK y la
        base queda exactamente como estaba antes de empezar.
        """
        self._conexion.execute("BEGIN IMMEDIATE")
        try:
            yield self._conexion
        except BaseException:
            self._conexion.execute("ROLLBACK")
            raise
        else:
            self._conexion.execute("COMMIT")

    def cerrar(self) -> None:
        self._conexion.close()


class RepositorioBancario:
    """Operaciones SQL sobre cuentas y movimientos."""

    def __init__(self, gestor: GestorBaseDatos):
        self._gestor = gestor

    def crear_cuenta(self, titular: str, fecha_apertura: str) -> Cuenta:
        """Inserta la cuenta con saldo 0 y le asigna un número único (0001, 0002...).

        Debe llamarse dentro de una transacción.
        """
        conexion = self._gestor.conexion
        cursor = conexion.execute(
            "INSERT INTO cuentas (titular, saldo_centavos, fecha_apertura) VALUES (?, 0, ?)",
            (titular, fecha_apertura),
        )
        cuenta_id = cursor.lastrowid
        numero = f"{cuenta_id:04d}"
        conexion.execute(
            "UPDATE cuentas SET numero_cuenta = ? WHERE id = ?", (numero, cuenta_id)
        )
        return Cuenta(cuenta_id, numero, titular, 0)

    def obtener_cuenta(self, numero_cuenta: str) -> Optional[Cuenta]:
        fila = self._gestor.conexion.execute(
            "SELECT id, numero_cuenta, titular, saldo_centavos "
            "FROM cuentas WHERE numero_cuenta = ?",
            (numero_cuenta,),
        ).fetchone()
        if fila is None:
            return None
        return Cuenta(fila["id"], fila["numero_cuenta"], fila["titular"], fila["saldo_centavos"])

    def actualizar_saldo(self, cuenta_id: int, nuevo_saldo_centavos: int) -> None:
        self._gestor.conexion.execute(
            "UPDATE cuentas SET saldo_centavos = ? WHERE id = ?",
            (nuevo_saldo_centavos, cuenta_id),
        )

    def insertar_movimiento(
        self,
        cuenta_id: int,
        tipo: TipoOperacion,
        importe_centavos: int,
        saldo_resultante_centavos: int,
        fecha: str,
    ) -> None:
        self._gestor.conexion.execute(
            "INSERT INTO movimientos "
            "(cuenta_id, tipo_operacion, importe_centavos, saldo_resultante_centavos, fecha) "
            "VALUES (?, ?, ?, ?, ?)",
            (cuenta_id, tipo.value, importe_centavos, saldo_resultante_centavos, fecha),
        )

    def listar_movimientos(self, cuenta_id: int) -> List[Movimiento]:
        filas = self._gestor.conexion.execute(
            "SELECT fecha, tipo_operacion, importe_centavos, saldo_resultante_centavos "
            "FROM movimientos WHERE cuenta_id = ? ORDER BY id ASC",
            (cuenta_id,),
        ).fetchall()
        return [
            Movimiento(
                f["fecha"],
                TipoOperacion(f["tipo_operacion"]),
                f["importe_centavos"],
                f["saldo_resultante_centavos"],
            )
            for f in filas
        ]
