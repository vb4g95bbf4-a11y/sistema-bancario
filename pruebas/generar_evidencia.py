"""Ejecuta las pruebas mínimas del examen y genera docs/EVIDENCIA_PRUEBAS.md.

Uso (desde la raíz del proyecto):  python -m pruebas.generar_evidencia
Cada caso registra lo esperado y lo obtenido de forma real (no se escribe a mano).
"""

import io
import os
import platform
import sqlite3
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from banco.base_datos import GestorBaseDatos
from banco.errores import ErrorBancario
from banco.formato import centavos_a_texto
from banco.servicio import ServicioBancario

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "EVIDENCIA_PRUEBAS.md"


def ejecutar_escenario():
    resultados = []
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = os.path.join(carpeta, "evidencia.db")
        servicio = ServicioBancario(GestorBaseDatos(ruta))

        def registrar(caso, pasos, esperado, obtenido):
            resultados.append((caso, pasos, esperado, obtenido, "APROBADO" if esperado == obtenido else "FALLÓ"))

        def intentar(funcion, *args):
            try:
                funcion(*args)
                return "Aceptada"
            except ErrorBancario as error:
                return f"Rechazada: {error}"

        # P1 Apertura
        cuenta = servicio.abrir_cuenta("Ana López")
        registrar(
            "P1. Apertura de cuenta",
            "Crear cuenta para 'Ana López'",
            "Cuenta 0001, saldo $0.00",
            f"Cuenta {cuenta.numero_cuenta}, saldo {centavos_a_texto(cuenta.saldo_centavos)}",
        )
        # P2 Depósito y retiro
        servicio.depositar("0001", "1000.00")
        servicio.retirar("0001", "350.00")
        saldo = servicio.buscar_cuenta("0001").saldo_centavos
        registrar(
            "P2. Depósito y retiro",
            "Depositar $1,000.00 y retirar $350.00",
            "Saldo $650.00",
            f"Saldo {centavos_a_texto(saldo)}",
        )
        # P3 Rechazos
        r1 = intentar(servicio.retirar, "0001", "700.00")
        r2 = intentar(servicio.depositar, "0001", "-50")
        r3 = intentar(servicio.depositar, "0001", "abc")
        r4 = intentar(servicio.depositar, "0001", "10.555")
        r5 = intentar(servicio.depositar, "0099", "10")
        estado = f"saldo {centavos_a_texto(servicio.buscar_cuenta('0001').saldo_centavos)}, {len(servicio.consultar_historial('0001'))} movimientos"
        registrar(
            "P3a. Retiro de $700.00 (mayor al saldo)",
            "Intentar retirar $700.00 con saldo $650.00",
            "Rechazada: Saldo insuficiente: el saldo disponible es $650.00.",
            r1,
        )
        for nombre, entrada, r in [
            ("P3b. Importe negativo", "-50", r2),
            ("P3c. Importe no numérico", "abc", r3),
            ("P3d. Más de dos decimales", "10.555", r4),
        ]:
            registrar(nombre, f"Depositar '{entrada}'", "Rechazada", r.split(":")[0])
        registrar("P3e. Cuenta inexistente", "Depositar $10 en la cuenta 0099", "Rechazada", r5.split(":")[0])
        registrar(
            "P3f. Saldo e historial intactos tras rechazos",
            "Consultar cuenta después de las 5 operaciones rechazadas",
            "saldo $650.00, 2 movimientos",
            estado,
        )
        # P4 Persistencia
        servicio.cerrar()
        servicio = ServicioBancario(GestorBaseDatos(ruta))
        saldo = servicio.buscar_cuenta("0001").saldo_centavos
        movimientos = len(servicio.consultar_historial("0001"))
        registrar(
            "P4. Persistencia al reiniciar",
            "Cerrar y volver a abrir la base de datos",
            "saldo $650.00, 2 movimientos",
            f"saldo {centavos_a_texto(saldo)}, {movimientos} movimientos",
        )
        # P5 Retiro total
        cuenta = servicio.retirar("0001", "650.00")
        registrar(
            "P5. Retiro exacto del saldo",
            "Retirar $650.00",
            "Saldo $0.00",
            f"Saldo {centavos_a_texto(cuenta.saldo_centavos)}",
        )
        historial = servicio.consultar_historial("0001")
        servicio.cerrar()
    return resultados, historial


def ejecutar_unittest():
    flujo = io.StringIO()
    suite = unittest.defaultTestLoader.discover(str(RAIZ), top_level_dir=str(RAIZ))
    resultado = unittest.TextTestRunner(stream=flujo, verbosity=2).run(suite)
    return flujo.getvalue(), resultado.wasSuccessful()


def main():
    resultados, historial = ejecutar_escenario()
    salida_tests, exito = ejecutar_unittest()
    aprobados = sum(1 for r in resultados if r[4] == "APROBADO")

    lineas = [
        "# Evidencia de pruebas",
        "",
        f"- **Fecha de ejecución:** {datetime.now():%d/%m/%Y %H:%M}",
        f"- **Entorno:** Python {platform.python_version()} · SQLite {sqlite3.sqlite_version} · {platform.system()}",
        f"- **Comando:** `python -m pruebas.generar_evidencia`",
        "",
        "## 1. Pruebas mínimas del examen (resultados esperados vs. obtenidos)",
        "",
        "| Caso | Pasos | Resultado esperado | Resultado obtenido | Estado |",
        "|---|---|---|---|---|",
    ]
    for caso, pasos, esperado, obtenido, estado in resultados:
        lineas.append(f"| {caso} | {pasos} | {esperado} | {obtenido} | **{estado}** |")
    lineas += [
        "",
        f"**Resumen:** {aprobados} de {len(resultados)} casos aprobados.",
        "",
        "### Historial final de la cuenta 0001 (tabla `movimientos`)",
        "",
        "| Fecha y hora | Operación | Importe | Saldo |",
        "|---|---|---|---|",
    ]
    for m in historial:
        lineas.append(
            f"| {m.fecha} | {m.tipo_operacion.value} | {centavos_a_texto(m.importe_centavos)} | {centavos_a_texto(m.saldo_resultante_centavos)} |"
        )
    lineas += [
        "",
        "## 2. Pruebas automáticas (`python -m unittest discover -v`)",
        "",
        f"Resultado global: **{'OK' if exito else 'CON FALLOS'}**",
        "",
        "```text",
        salida_tests.strip(),
        "```",
        "",
        "## 3. Capturas de pantalla de la interfaz",
        "",
        "Pegar aquí las capturas tomadas al ejecutar `python main.py --demo` "
        "(guardarlas en `docs/capturas/`):",
        "",
        "1. Cuenta creada con saldo $0.00.",
        "2. Depósito de $1,000.00 y retiro de $350.00 (saldo $650.00).",
        "3. Mensaje de error al retirar $700.00 y al capturar un importe inválido.",
        "4. Aplicación reiniciada con el saldo y el historial conservados.",
        "5. Retiro de $650.00 con saldo final $0.00.",
        "",
    ]
    SALIDA.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Evidencia generada en {SALIDA} ({aprobados}/{len(resultados)} casos aprobados)")
    raise SystemExit(0 if exito and aprobados == len(resultados) else 1)


if __name__ == "__main__":
    main()
