"""Excepciones propias del dominio bancario.

Cada error lleva un mensaje claro, pensado para mostrarse al usuario.
"""


class ErrorBancario(Exception):
    """Clase base de todos los errores controlados del sistema."""


class TitularInvalido(ErrorBancario):
    """El nombre del titular está vacío o incompleto."""


class NumeroCuentaInvalido(ErrorBancario):
    """El número de cuenta capturado no tiene un formato válido."""


class CuentaInexistente(ErrorBancario):
    """No existe una cuenta con el número indicado."""


class ImporteInvalido(ErrorBancario):
    """El importe no es positivo, numérico o excede dos decimales."""


class SaldoInsuficiente(ErrorBancario):
    """El retiro solicitado supera el saldo disponible."""


class ErrorBaseDatos(ErrorBancario):
    """Fallo inesperado de la base de datos (la operación se revierte)."""
