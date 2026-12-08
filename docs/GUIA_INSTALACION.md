# Guía de instalación y ejecución desde cero

## 1. Requisitos

- **Python 3.9 o superior** (probado en 3.12).
- **Tkinter** (viene con Python en Windows y macOS; en Linux puede requerir instalación).
- **SQLite**: incluido en Python (módulo `sqlite3`). No se instala nada con `pip`.

## 2. Instalar Python y Tkinter

**Windows:** descargar desde <https://www.python.org/downloads/> y, en el instalador, marcar *"Add python.exe to PATH"* y dejar activada la opción *tcl/tk and IDLE*.

**macOS:** instalar Python desde python.org (incluye Tkinter) o con Homebrew: `brew install python-tk`.

**Linux (Debian/Ubuntu):**

```bash
sudo apt update
sudo apt install python3 python3-tk
```

Verificación:

```bash
python --version                     # (en Linux/macOS: python3 --version)
python -c "import tkinter, sqlite3; print('Tkinter y SQLite disponibles')"
```

## 3. Obtener el proyecto

```bash
git clone <URL_DEL_REPOSITORIO>
cd sistema_bancario
```

(o descargar el ZIP desde el repositorio y descomprimirlo).

## 4. Inicializar la base de datos

No requiere un paso manual: **al iniciar, la aplicación crea `datos/banco.db` y sus tablas** si no existen (el esquema está en `banco/base_datos.py` y como referencia en `datos/esquema.sql`).

Opcional, para cargar datos ficticios (cuenta 0001, Ana López) usar `--demo`.

## 5. Ejecutar la aplicación

```bash
python main.py --demo
```

Opciones: `--db RUTA` usa otro archivo de base de datos.

## 6. Ejecutar las pruebas

```bash
python -m unittest discover -v          # 18 pruebas automáticas
python -m pruebas.generar_evidencia     # genera docs/EVIDENCIA_PRUEBAS.md
```

## 7. Reiniciar los datos

Cerrar la aplicación y borrar `datos/banco.db`. Se creará una base nueva al volver a ejecutar.

## 8. Problemas frecuentes

| Problema | Solución |
|---|---|
| `ModuleNotFoundError: No module named 'tkinter'` | Instalar Tkinter (sección 2). |
| `python` no se reconoce (Windows) | Reinstalar marcando *Add to PATH* o usar `py main.py`. |
| `unable to open database file` | Verificar permisos de escritura en la carpeta `datos/`. |
