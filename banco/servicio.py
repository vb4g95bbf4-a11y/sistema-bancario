"""Reglas bancarias: validaciones y operaciones de negocio.

Esta capa no conoce Tkinter ni escribe SQL: valida los datos y usa el
repositorio dentro de transacciones. Cada operación válida guarda el saldo y
el movimiento en una misma transacción; una operación rechazada no escribe nada.
"""

import re
import sqlite3
from dataclasses import replace
from datetime import datetime
from decimal import Decimal
from typing import Callable, List

from banco.base_datos import GestorBaseDatos, RepositorioBancario
from banco.errores import (
    CuentaInexistente,
    ErrorBaseDatos,
    ImporteInvalido,
    NumeroCuentaInvalido,
    SaldoInsuficiente,
    TitularInvalido,
)
from banco.formato import centavos_a_texto
from banco.modelos import Cuenta, Movimiento, TipoOperacion

# Solo letras (con acentos), espacios, punto, apóstrofo y guion.
_PATRON_TITULAR = re.compile(r"^[A-Za-zÁÉÍÓÚÜÑáéíóúüñ][A-Za-zÁÉÍÓÚÜÑáéíóúüñ .'\-]*$")
# Entero o decimal con máximo dos decimales, sin signo ni notación científica.
_PATRON_IMPORTE = re.compile(r"^\d+(\.\d{1,2})?$")

IMPORTE_MAXIMO_CENTAVOS = 99_999_999_999  # $999,999,999.99


def validar_titular(texto: str) -> str:
    """Devuelve el titular normalizado o lanza TitularInvalido.

    "Completo" significa: al menos nombre y apellido (dos palabras).
    """
    nombre = " ".join((texto or "").split())
    if not nombre:
        raise TitularInvalido("Captura el nombre del titular.")
    if not _PATRON_TITULAR.match(nombre):
        raise TitularInvalido("El nombre solo puede contener letras y espacios.")
    if len(nombre.split(" ")) < 2:
        raise TitularInvalido("El nombre está incompleto: captura nombre y apellido.")
    return nombre


def validar_numero_cuenta(texto: str) -> str:
    """Normaliza el número de cuenta ('1' -> '0001') o lanza NumeroCuentaInvalido."""
    numero = (texto or "").strip()
    if not numero:
        raise NumeroCuentaInvalido("Captura el número de cuenta.")
    if not numero.isdigit() or len(numero) > 10:
        raise NumeroCuentaInvalido("El número de cuenta solo contiene dígitos.")
    return numero.zfill(4)


def convertir_importe_a_centavos(texto: str) -> int:
    """Convierte el texto capturado a centavos o lanza ImporteInvalido.

    Acepta solo positivos con hasta dos decimales (se tolera '$' y espacios).
    """
    limpio = (texto or "").replace("$", "").strip()
    if not limpio:
        raise ImporteInvalido("Captura un importe.")
    if not _PATRON_IMPORTE.match(limpio):
        raise ImporteInvalido(
            "Importe inválido: usa solo números positivos con hasta dos decimales."
        )
    centavos = int(Decimal(limpio) * 100)
    if centavos <= 0:
        raise ImporteInvalido("El importe debe ser mayor a $0.00.")
    if centavos > IMPORTE_MAXIMO_CENTAVOS:
        raise ImporteInvalido("El importe excede el máximo permitido por operación.")
    return centavos


class ServicioBancario:
    """Casos de uso del banco: abrir, consultar, depositar y retirar."""

    def __init__(
        self,
        gestor: GestorBaseDatos,
        reloj: Callable[[], datetime] = datetime.now,
    ):
        self._gestor = gestor
        self._repositorio = RepositorioBancario(gestor)
        self._reloj = reloj

    # ---- utilidades internas -------------------------------------------------
    def _ahora(self) -> str:
        return self._reloj().strftime("%Y-%m-%d %H:%M:%S")

    # ---- casos de uso ---------------------------------------------------------
    def abrir_cuenta(self, titular: str) -> Cuenta:
        """Abre una cuenta con saldo $0.00 y número único."""
        nombre = validar_titular(titular)
        try:
            with self._gestor.transaccion():
                return self._repositorio.crear_cuenta(nombre, self._ahora())
        except sqlite3.Error as error:
            raise ErrorBaseDatos("No se pudo crear la cuenta. Intenta de nuevo.") from error

    def buscar_cuenta(self, numero_cuenta: str) -> Cuenta:
        """Localiza una cuenta por número o lanza CuentaInexistente."""
        numero = validar_numero_cuenta(numero_cuenta)
        try:
            cuenta = self._repositorio.obtener_cuenta(numero)
        except sqlite3.Error as error:
            raise ErrorBaseDatos("No se pudo consultar la cuenta.") from error
        if cuenta is None:
            raise CuentaInexistente(f"La cuenta {numero} no existe.")
        return cuenta

    def depositar(self, numero_cuenta: str, importe: str) -> Cuenta:
        return self._aplicar_movimiento(numero_cuenta, importe, TipoOperacion.DEPOSITO)

    def retirar(self, numero_cuenta: str, importe: str) -> Cuenta:
        return self._aplicar_movimiento(numero_cuenta, importe, TipoOperacion.RETIRO)

    def consultar_historial(self, numero_cuenta: str) -> List[Movimiento]:
        cuenta = self.buscar_cuenta(numero_cuenta)
        try:
            return self._repositorio.listar_movimientos(cuenta.id)
        except sqlite3.Error as error:
            raise ErrorBaseDatos("No se pudo consultar el historial.") from error

    def cerrar(self) -> None:
        self._gestor.cerrar()

    # ---- núcleo de depósitos y retiros ---------------------------------------
    def _aplicar_movimiento(
        self, numero_cuenta: str, importe: str, tipo: TipoOperacion
    ) -> Cuenta:
        importe_centavos = convertir_importe_a_centavos(importe)
        numero = validar_numero_cuenta(numero_cuenta)
        try:
            # El saldo se lee DENTRO de la transacción para validar con el dato vigente.
            with self._gestor.transaccion():
                cuenta = self._repositorio.obtener_cuenta(numero)
                if cuenta is None:
                    raise CuentaInexistente(f"La cuenta {numero} no existe.")

                if tipo is TipoOperacion.DEPOSITO:
                    nuevo_saldo = cuenta.saldo_centavos + importe_centavos
                else:
                    nuevo_saldo = cuenta.saldo_centavos - importe_centavos
                    if nuevo_saldo < 0:
                        raise SaldoInsuficiente(
                            "Saldo insuficiente: el saldo disponible es "
                            f"{centavos_a_texto(cuenta.saldo_centavos)}."
                        )

                self._repositorio.actualizar_saldo(cuenta.id, nuevo_saldo)
                self._repositorio.insertar_movimiento(
                    cuenta.id, tipo, importe_centavos, nuevo_saldo, self._ahora()
                )
                return replace(cuenta, saldo_centavos=nuevo_saldo)
        except sqlite3.Error as error:
            raise ErrorBaseDatos(
                "No se pudo registrar la operación; el saldo no cambió."
            ) from error
