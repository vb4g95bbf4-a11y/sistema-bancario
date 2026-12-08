# Diseño y arquitectura

## Capas y responsabilidades

```
Interfaz (Tkinter)  ->  Servicio (reglas)  ->  Repositorio / Gestor (SQLite)
 AplicacionBancaria     ServicioBancario       RepositorioBancario, GestorBaseDatos
```

| Clase / módulo | Responsabilidad | Qué NO hace |
|---|---|---|
| `AplicacionBancaria` (`interfaz.py`) | Formularios, botones, tabla; captura eventos y muestra mensajes | No valida reglas ni escribe SQL |
| `ServicioBancario` (`servicio.py`) | Valida titular, número e importe; abre cuenta, deposita, retira, consulta historial; define qué es una operación válida | No conoce Tkinter ni SQL |
| `RepositorioBancario` (`base_datos.py`) | Consultas SQL parametrizadas sobre cuentas y movimientos | No decide si una operación es válida |
| `GestorBaseDatos` (`base_datos.py`) | Conexión, creación del esquema y transacciones (`BEGIN IMMEDIATE` / `COMMIT` / `ROLLBACK`) | No contiene lógica bancaria |
| `Cuenta`, `Movimiento`, `TipoOperacion` (`modelos.py`) | Datos inmutables entre capas | — |
| `ErrorBancario` y subclases (`errores.py`) | Errores con mensaje claro para el usuario | — |

## Flujo de un retiro

1. El usuario pulsa **Retirar** → `AplicacionBancaria._al_retirar`.
2. `ServicioBancario.retirar` convierte el importe a centavos (valida formato).
3. Abre una transacción, lee la cuenta, calcula `saldo − importe`; si es negativo lanza `SaldoInsuficiente` (→ `ROLLBACK`, sin escrituras).
4. Si es válido: `actualizar_saldo` + `insertar_movimiento` en la **misma** transacción → `COMMIT`.
5. La interfaz refresca saldo e historial o muestra el mensaje de error.

## Modelo de datos

```
cuentas (1) ───< movimientos (N)
```

**cuentas**: `id` PK, `numero_cuenta` UNIQUE, `titular`, `saldo_centavos` (≥ 0), `fecha_apertura`.
**movimientos**: `id` PK, `cuenta_id` FK → cuentas.id, `tipo_operacion` (DEPOSITO | RETIRO), `importe_centavos` (> 0), `saldo_resultante_centavos`, `fecha`.

Restricciones `CHECK` y `FOREIGN KEY` (activada con `PRAGMA foreign_keys = ON`) garantizan consistencia incluso fuera de la aplicación.

## Buenas prácticas aplicadas

- Nombres descriptivos en español y docstrings en cada clase y método relevante.
- Consultas parametrizadas (sin concatenar SQL).
- Dinero en enteros (centavos) y `Decimal` solo para convertir el texto capturado.
- Manejo de errores: excepciones del dominio para reglas; `sqlite3.Error` se traduce a `ErrorBaseDatos`.
- Inyección del reloj (`reloj`) en el servicio para facilitar pruebas.
