"""Objetos de datos (inmutables) que viajan entre las capas."""

from dataclasses import dataclass
from enum import Enum


class TipoOperacion(str, Enum):
    """Tipos de movimiento permitidos; el valor es el que se guarda en SQLite."""

    DEPOSITO = "DEPOSITO"
    RETIRO = "RETIRO"


@dataclass(frozen=True)
class Cuenta:
    """Cuenta bancaria. El saldo se maneja en centavos (entero) para evitar
    errores de redondeo de los números flotantes."""

    id: int
    numero_cuenta: str
    titular: str
    saldo_centavos: int


@dataclass(frozen=True)
class Movimiento:
    """Registro histórico de una operación válida."""

    fecha: str  # formato ISO "AAAA-MM-DD HH:MM:SS"
    tipo_operacion: TipoOperacion
    importe_centavos: int
    saldo_resultante_centavos: int
