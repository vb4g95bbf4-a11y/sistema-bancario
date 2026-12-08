# Sistema bancario de escritorio

Aplicación de escritorio en **Python + Tkinter + SQLite** para abrir cuentas, depositar, retirar y consultar saldo e historial. Examen práctico final.

## Inicio rápido

```bash
python main.py --demo      # crea la cuenta ficticia 0001 (Ana López) y abre la ventana
python -m unittest discover -v          # pruebas automáticas
python -m pruebas.generar_evidencia     # regenera docs/EVIDENCIA_PRUEBAS.md
```

Requiere Python 3.9+ con Tkinter. No hay dependencias externas. Ver [guía de instalación](docs/GUIA_INSTALACION.md).

## Estructura

```
sistema_bancario/
├── main.py                   # punto de entrada
├── banco/
│   ├── interfaz.py           # Tkinter: solo presentación
│   ├── servicio.py           # reglas bancarias y validaciones
│   ├── base_datos.py         # SQLite: SQL parametrizado y transacciones
│   ├── modelos.py            # Cuenta, Movimiento, TipoOperacion
│   ├── formato.py            # formato de dinero y fechas
│   └── errores.py            # excepciones del dominio
├── datos/esquema.sql         # esquema de referencia (la app lo crea sola)
├── pruebas/                  # unittest + generador de evidencia
└── docs/                     # manual, instalación, diseño, evidencia, guion
```

## Documentación

| Documento | Contenido |
|---|---|
| [Manual de usuario](docs/MANUAL_USUARIO.md) | Cómo usar la aplicación |
| [Guía de instalación y ejecución](docs/GUIA_INSTALACION.md) | Desde cero en Windows, macOS y Linux |
| [Diseño y arquitectura](docs/DISENO.md) | Clases, capas y modelo de datos |
| [Evidencia de pruebas](docs/EVIDENCIA_PRUEBAS.md) | Esperado vs. obtenido |
| [Guion de presentación](docs/GUION_PRESENTACION.md) | Demostración y explicación de clases |

## Decisiones principales

- **Dinero en centavos (entero)** para evitar errores de redondeo con decimales.
- **Atomicidad:** saldo y movimiento se guardan en una misma transacción; ante cualquier rechazo o fallo se hace `ROLLBACK`.
- **Consultas parametrizadas** (`?`) en todo el acceso a datos.
- **Tres capas desacopladas:** interfaz → servicio → repositorio.
