# Guion de presentación (≈ 8–10 min)

## 1. Introducción (1 min)
Qué hace el sistema y con qué tecnologías (Python, Tkinter, SQLite). Mostrar la estructura de carpetas.

## 2. Demostración en vivo (4 min) — `python main.py --demo`
1. Crear una cuenta (p. ej. "Luis Pérez"): muestra número único y saldo $0.00.
2. Buscar la cuenta 0001 (Ana López).
3. Depositar **$1,000.00** y retirar **$350.00** → saldo **$650.00**, historial con 2 filas.
4. Intentar retirar **$700.00** → mensaje de saldo insuficiente; mostrar que saldo e historial no cambian.
5. Intentar depositar `abc` y `-50` → mensaje de importe inválido.
6. **Cerrar y reabrir** la aplicación, buscar 0001 → saldo $650.00 y 2 movimientos.
7. Retirar **$650.00** → saldo $0.00.

## 3. Cómo colaboran las clases (3 min)
Usar el diagrama de `docs/DISENO.md`:
- `AplicacionBancaria` recibe el clic y llama a `ServicioBancario`.
- `ServicioBancario` valida y abre una transacción con `GestorBaseDatos`.
- `RepositorioBancario` ejecuta el SQL parametrizado.
- Si algo falla se lanza una excepción de `errores.py` y la interfaz muestra el mensaje.
- Explicar la **transacción**: saldo + movimiento se guardan juntos o no se guarda nada.

## 4. Pruebas y cierre (1–2 min)
Ejecutar `python -m unittest discover -v` y mostrar `docs/EVIDENCIA_PRUEBAS.md`. Mencionar el repositorio y los manuales.

## Preguntas probables
- *¿Por qué centavos enteros?* Los `float` generan errores (0.1 + 0.2).
- *¿Cómo evitas inyección SQL?* Consultas con parámetros `?`.
- *¿Qué pasa si falla la BD a la mitad?* `ROLLBACK`; hay una prueba que lo simula.
- *¿Por qué separar capas?* Se puede probar la lógica sin interfaz y cambiar la UI sin tocar las reglas.
