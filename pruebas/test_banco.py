"""Pruebas automáticas (unittest) de las reglas bancarias y la persistencia.

Ejecutar desde la raíz del proyecto:  python -m unittest discover -v
"""

import os
import sqlite3
import tempfile
import unittest
from unittest import mock

from banco.base_datos import GestorBaseDatos
from banco.errores import (
    CuentaInexistente,
    ErrorBaseDatos,
    ImporteInvalido,
    NumeroCuentaInvalido,
    SaldoInsuficiente,
    TitularInvalido,
)
from banco.servicio import ServicioBancario, convertir_importe_a_centavos


class BaseDePruebas(unittest.TestCase):
    """Crea una base SQLite temporal (archivo real, para probar persistencia)."""

    def setUp(self):
        self.carpeta = tempfile.TemporaryDirectory()
        self.ruta = os.path.join(self.carpeta.name, "prueba.db")
        self.servicio = self._abrir_servicio()

    def tearDown(self):
        try:
            self.servicio.cerrar()
        except sqlite3.ProgrammingError:
            pass
        self.carpeta.cleanup()

    def _abrir_servicio(self) -> ServicioBancario:
        return ServicioBancario(GestorBaseDatos(self.ruta))

    def reiniciar(self):
        """Simula cerrar y volver a abrir la aplicación."""
        self.servicio.cerrar()
        self.servicio = self._abrir_servicio()


class PruebasAperturaDeCuenta(BaseDePruebas):
    def test_cuenta_inicia_en_cero_con_numero(self):
        cuenta = self.servicio.abrir_cuenta("Ana López")
        self.assertEqual(cuenta.saldo_centavos, 0)
        self.assertEqual(cuenta.numero_cuenta, "0001")
        self.assertEqual(self.servicio.buscar_cuenta("0001").titular, "Ana López")

    def test_numeros_unicos(self):
        numeros = {self.servicio.abrir_cuenta(f"Cliente Número{c}").numero_cuenta for c in "ABC"}
        self.assertEqual(len(numeros), 3)

    def test_busqueda_acepta_numero_sin_ceros(self):
        self.servicio.abrir_cuenta("Ana López")
        self.assertEqual(self.servicio.buscar_cuenta("1").numero_cuenta, "0001")

    def test_titular_incompleto_o_vacio(self):
        for texto in ["", "   ", "Ana", "Ana123 Pérez", None]:
            with self.subTest(texto=texto), self.assertRaises(TitularInvalido):
                self.servicio.abrir_cuenta(texto)

    def test_titular_rechazado_no_crea_cuenta(self):
        with self.assertRaises(TitularInvalido):
            self.servicio.abrir_cuenta("Ana")
        with self.assertRaises(CuentaInexistente):
            self.servicio.buscar_cuenta("0001")

    def test_cuenta_inexistente_y_numero_invalido(self):
        with self.assertRaises(CuentaInexistente):
            self.servicio.buscar_cuenta("9999")
        for texto in ["", "abc", "12 3"]:
            with self.subTest(texto=texto), self.assertRaises(NumeroCuentaInvalido):
                self.servicio.buscar_cuenta(texto)


class PruebasValidacionDeImportes(unittest.TestCase):
    def test_importes_validos(self):
        casos = {"1000": 100000, "350.5": 35050, "0.01": 1, "$650.00": 65000, " 12.34 ": 1234}
        for texto, esperado in casos.items():
            with self.subTest(texto=texto):
                self.assertEqual(convertir_importe_a_centavos(texto), esperado)

    def test_importes_invalidos(self):
        for texto in ["", "abc", "-5", "0", "0.00", "10.999", "1e3", "1,000", "--", "5.", ".5", None]:
            with self.subTest(texto=texto), self.assertRaises(ImporteInvalido):
                convertir_importe_a_centavos(texto)


class PruebasDepositosYRetiros(BaseDePruebas):
    def setUp(self):
        super().setUp()
        self.cuenta = self.servicio.abrir_cuenta("Ana López")

    def test_escenario_del_examen(self):
        cuenta = self.servicio.depositar("0001", "1000.00")
        self.assertEqual(cuenta.saldo_centavos, 100000)
        cuenta = self.servicio.retirar("0001", "350.00")
        self.assertEqual(cuenta.saldo_centavos, 65000)
        historial = self.servicio.consultar_historial("0001")
        self.assertEqual([m.tipo_operacion.value for m in historial], ["DEPOSITO", "RETIRO"])
        self.assertEqual([m.saldo_resultante_centavos for m in historial], [100000, 65000])

    def test_retiro_mayor_al_saldo_conserva_saldo_e_historial(self):
        self.servicio.depositar("0001", "650")
        with self.assertRaises(SaldoInsuficiente):
            self.servicio.retirar("0001", "700")
        self.assertEqual(self.servicio.buscar_cuenta("0001").saldo_centavos, 65000)
        self.assertEqual(len(self.servicio.consultar_historial("0001")), 1)

    def test_importe_invalido_conserva_saldo_e_historial(self):
        self.servicio.depositar("0001", "100")
        for texto in ["-50", "abc", "10.555", "0"]:
            with self.subTest(texto=texto):
                with self.assertRaises(ImporteInvalido):
                    self.servicio.depositar("0001", texto)
                with self.assertRaises(ImporteInvalido):
                    self.servicio.retirar("0001", texto)
        self.assertEqual(self.servicio.buscar_cuenta("0001").saldo_centavos, 10000)
        self.assertEqual(len(self.servicio.consultar_historial("0001")), 1)

    def test_operacion_en_cuenta_inexistente(self):
        with self.assertRaises(CuentaInexistente):
            self.servicio.depositar("0099", "10")
        with self.assertRaises(CuentaInexistente):
            self.servicio.retirar("0099", "10")

    def test_retiro_total_deja_saldo_en_cero(self):
        self.servicio.depositar("0001", "650.00")
        cuenta = self.servicio.retirar("0001", "650.00")
        self.assertEqual(cuenta.saldo_centavos, 0)

    def test_decimales_sin_error_de_redondeo(self):
        for _ in range(10):
            self.servicio.depositar("0001", "0.10")
        self.assertEqual(self.servicio.buscar_cuenta("0001").saldo_centavos, 100)


class PruebasPersistenciaYAtomicidad(BaseDePruebas):
    def test_datos_sobreviven_al_reiniciar(self):
        self.servicio.abrir_cuenta("Ana López")
        self.servicio.depositar("0001", "1000")
        self.servicio.retirar("0001", "350")
        self.reiniciar()
        self.assertEqual(self.servicio.buscar_cuenta("0001").saldo_centavos, 65000)
        self.assertEqual(len(self.servicio.consultar_historial("0001")), 2)

    def test_fallo_al_registrar_movimiento_revierte_el_saldo(self):
        self.servicio.abrir_cuenta("Ana López")
        self.servicio.depositar("0001", "500")
        with mock.patch.object(
            self.servicio._repositorio,
            "insertar_movimiento",
            side_effect=sqlite3.OperationalError("fallo simulado"),
        ):
            with self.assertRaises(ErrorBaseDatos):
                self.servicio.depositar("0001", "100")
        self.assertEqual(self.servicio.buscar_cuenta("0001").saldo_centavos, 50000)
        self.assertEqual(len(self.servicio.consultar_historial("0001")), 1)

    def test_historial_relaciona_cuenta_y_movimientos(self):
        self.servicio.abrir_cuenta("Ana López")
        self.servicio.abrir_cuenta("Luis Pérez")
        self.servicio.depositar("0001", "100")
        self.servicio.depositar("0002", "200")
        self.assertEqual(len(self.servicio.consultar_historial("0001")), 1)
        self.assertEqual(self.servicio.consultar_historial("0002")[0].importe_centavos, 20000)

    def test_saldo_igual_a_ultimo_movimiento(self):
        self.servicio.abrir_cuenta("Ana López")
        self.servicio.depositar("0001", "75.25")
        self.servicio.retirar("0001", "25.10")
        cuenta = self.servicio.buscar_cuenta("0001")
        ultimo = self.servicio.consultar_historial("0001")[-1]
        self.assertEqual(cuenta.saldo_centavos, ultimo.saldo_resultante_centavos)


if __name__ == "__main__":
    unittest.main()
