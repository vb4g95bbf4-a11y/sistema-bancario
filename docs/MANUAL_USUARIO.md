# Manual de usuario — Sistema bancario

## 1. Iniciar
Ejecutar `python main.py --demo`. Se abre la ventana **Sistema bancario** con cuatro áreas: *Abrir cuenta*, *Consultar cuenta*, *Operaciones* e *Historial de movimientos*. El mensaje de estado aparece en la parte inferior (verde = correcto, rojo = error).

## 2. Abrir una cuenta
1. En **Abrir cuenta**, escribir el nombre completo (nombre y apellido), por ejemplo `Ana López`.
2. Pulsar **Crear cuenta** (o Enter).
3. La cuenta se crea con saldo **$0.00**, se asigna un número único (0001, 0002…) y queda seleccionada. **Anota el número de cuenta.**

Errores posibles: nombre vacío, con un solo nombre, o con números/símbolos.

## 3. Buscar una cuenta existente
1. En **Consultar cuenta**, escribir el número (por ejemplo `0001` o `1`).
2. Pulsar **Buscar** (o Enter). Se muestran el titular, el saldo y el historial.

Si la cuenta no existe, se muestra "La cuenta XXXX no existe."

## 4. Depositar
1. Con una cuenta seleccionada, escribir el importe en **Importe (MXN)**, por ejemplo `1000` o `1000.50`.
2. Pulsar **Depositar**. El saldo y el historial se actualizan.

## 5. Retirar
1. Escribir el importe y pulsar **Retirar**.
2. Si el importe supera el saldo, se rechaza con "Saldo insuficiente…" y **no cambia nada**.
3. Es posible retirar exactamente todo el saldo; queda en $0.00.

## 6. Reglas de los importes
- Solo números positivos, con hasta **dos decimales**.
- No se aceptan letras, negativos, cero, comas de millares ni más de dos decimales.

## 7. Historial
La tabla muestra fecha y hora, operación, importe y el saldo resultante de cada movimiento válido, en orden cronológico. Las operaciones rechazadas no se registran.

## 8. Cerrar y volver a abrir
Los datos se guardan automáticamente en `datos/banco.db`. Al reabrir la aplicación y buscar la cuenta, el saldo y el historial siguen disponibles.

## 9. Mensajes frecuentes

| Mensaje | Causa |
|---|---|
| El nombre está incompleto | Falta apellido. |
| Importe inválido | Texto, negativo o más de 2 decimales. |
| Saldo insuficiente | El retiro es mayor al saldo. |
| La cuenta XXXX no existe | Número no registrado. |
| Primero busca o crea una cuenta | Se intentó operar sin cuenta seleccionada. |
