"""Funciones de presentación: dinero y fechas en formato legible."""

from datetime import datetime


def centavos_a_texto(centavos: int) -> str:
    """Convierte centavos a texto monetario, p. ej. 65000 -> '$650.00'."""
    pesos, resto = divmod(centavos, 100)
    return f"${pesos:,}.{resto:02d}"


def fecha_iso_a_texto(fecha_iso: str) -> str:
    """Convierte 'AAAA-MM-DD HH:MM:SS' a 'DD/MM/AAAA HH:MM'."""
    return datetime.strptime(fecha_iso, "%Y-%m-%d %H:%M:%S").strftime("%d/%m/%Y %H:%M")


def tipo_a_texto(tipo: str) -> str:
    """Nombre amigable de la operación para la tabla de historial."""
    return {"DEPOSITO": "Depósito", "RETIRO": "Retiro"}.get(tipo, tipo.title())
