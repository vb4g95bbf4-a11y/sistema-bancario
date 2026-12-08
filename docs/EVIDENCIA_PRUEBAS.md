# Evidencia de pruebas

- **Fecha de ejecución:** 08/12/2026 20:32
- **Entorno:** Python 3.12.3 · SQLite 3.45.1 · Linux
- **Comando:** `python -m pruebas.generar_evidencia`

## 1. Pruebas mínimas del examen (resultados esperados vs. obtenidos)

| Caso | Pasos | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|
| P1. Apertura de cuenta | Crear cuenta para 'Ana López' | Cuenta 0001, saldo $0.00 | Cuenta 0001, saldo $0.00 | **APROBADO** |
| P2. Depósito y retiro | Depositar $1,000.00 y retirar $350.00 | Saldo $650.00 | Saldo $650.00 | **APROBADO** |
| P3a. Retiro de $700.00 (mayor al saldo) | Intentar retirar $700.00 con saldo $650.00 | Rechazada: Saldo insuficiente: el saldo disponible es $650.00. | Rechazada: Saldo insuficiente: el saldo disponible es $650.00. | **APROBADO** |
| P3b. Importe negativo | Depositar '-50' | Rechazada | Rechazada | **APROBADO** |
| P3c. Importe no numérico | Depositar 'abc' | Rechazada | Rechazada | **APROBADO** |
| P3d. Más de dos decimales | Depositar '10.555' | Rechazada | Rechazada | **APROBADO** |
| P3e. Cuenta inexistente | Depositar $10 en la cuenta 0099 | Rechazada | Rechazada | **APROBADO** |
| P3f. Saldo e historial intactos tras rechazos | Consultar cuenta después de las 5 operaciones rechazadas | saldo $650.00, 2 movimientos | saldo $650.00, 2 movimientos | **APROBADO** |
| P4. Persistencia al reiniciar | Cerrar y volver a abrir la base de datos | saldo $650.00, 2 movimientos | saldo $650.00, 2 movimientos | **APROBADO** |
| P5. Retiro exacto del saldo | Retirar $650.00 | Saldo $0.00 | Saldo $0.00 | **APROBADO** |

**Resumen:** 10 de 10 casos aprobados.

### Historial final de la cuenta 0001 (tabla `movimientos`)

| Fecha y hora | Operación | Importe | Saldo |
|---|---|---|---|
| 2026-12-08 20:32:17 | DEPOSITO | $1,000.00 | $1,000.00 |
| 2026-12-08 20:32:17 | RETIRO | $350.00 | $650.00 |
| 2026-12-08 20:32:17 | RETIRO | $650.00 | $0.00 |

## 2. Pruebas automáticas (`python -m unittest discover -v`)

Resultado global: **OK**

```text
test_busqueda_acepta_numero_sin_ceros (pruebas.test_banco.PruebasAperturaDeCuenta.test_busqueda_acepta_numero_sin_ceros) ... ok
test_cuenta_inexistente_y_numero_invalido (pruebas.test_banco.PruebasAperturaDeCuenta.test_cuenta_inexistente_y_numero_invalido) ... ok
test_cuenta_inicia_en_cero_con_numero (pruebas.test_banco.PruebasAperturaDeCuenta.test_cuenta_inicia_en_cero_con_numero) ... ok
test_numeros_unicos (pruebas.test_banco.PruebasAperturaDeCuenta.test_numeros_unicos) ... ok
test_titular_incompleto_o_vacio (pruebas.test_banco.PruebasAperturaDeCuenta.test_titular_incompleto_o_vacio) ... ok
test_titular_rechazado_no_crea_cuenta (pruebas.test_banco.PruebasAperturaDeCuenta.test_titular_rechazado_no_crea_cuenta) ... ok
test_decimales_sin_error_de_redondeo (pruebas.test_banco.PruebasDepositosYRetiros.test_decimales_sin_error_de_redondeo) ... ok
test_escenario_del_examen (pruebas.test_banco.PruebasDepositosYRetiros.test_escenario_del_examen) ... ok
test_importe_invalido_conserva_saldo_e_historial (pruebas.test_banco.PruebasDepositosYRetiros.test_importe_invalido_conserva_saldo_e_historial) ... ok
test_operacion_en_cuenta_inexistente (pruebas.test_banco.PruebasDepositosYRetiros.test_operacion_en_cuenta_inexistente) ... ok
test_retiro_mayor_al_saldo_conserva_saldo_e_historial (pruebas.test_banco.PruebasDepositosYRetiros.test_retiro_mayor_al_saldo_conserva_saldo_e_historial) ... ok
test_retiro_total_deja_saldo_en_cero (pruebas.test_banco.PruebasDepositosYRetiros.test_retiro_total_deja_saldo_en_cero) ... ok
test_datos_sobreviven_al_reiniciar (pruebas.test_banco.PruebasPersistenciaYAtomicidad.test_datos_sobreviven_al_reiniciar) ... ok
test_fallo_al_registrar_movimiento_revierte_el_saldo (pruebas.test_banco.PruebasPersistenciaYAtomicidad.test_fallo_al_registrar_movimiento_revierte_el_saldo) ... ok
test_historial_relaciona_cuenta_y_movimientos (pruebas.test_banco.PruebasPersistenciaYAtomicidad.test_historial_relaciona_cuenta_y_movimientos) ... ok
test_saldo_igual_a_ultimo_movimiento (pruebas.test_banco.PruebasPersistenciaYAtomicidad.test_saldo_igual_a_ultimo_movimiento) ... ok
test_importes_invalidos (pruebas.test_banco.PruebasValidacionDeImportes.test_importes_invalidos) ... ok
test_importes_validos (pruebas.test_banco.PruebasValidacionDeImportes.test_importes_validos) ... ok

----------------------------------------------------------------------
Ran 18 tests in 0.055s

OK
```

## 3. Capturas de pantalla de la interfaz

Pegar aquí las capturas tomadas al ejecutar `python main.py --demo` (guardarlas en `docs/capturas/`):

1. Cuenta creada con saldo $0.00.
2. Depósito de $1,000.00 y retiro de $350.00 (saldo $650.00).
3. Mensaje de error al retirar $700.00 y al capturar un importe inválido.
4. Aplicación reiniciada con el saldo y el historial conservados.
5. Retiro de $650.00 con saldo final $0.00.
