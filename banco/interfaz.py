"""Interfaz gráfica Tkinter.

Solo presenta datos y recoge eventos del usuario. No contiene reglas bancarias
ni SQL: todo se delega en ``ServicioBancario``.
"""

import tkinter as tk
from tkinter import ttk
from typing import Optional

from banco.errores import ErrorBancario
from banco.formato import centavos_a_texto, fecha_iso_a_texto, tipo_a_texto
from banco.modelos import Cuenta
from banco.servicio import ServicioBancario

COLOR_FONDO = "#e8eef7"
COLOR_PANEL = "#ffffff"
COLOR_ACENTO = "#1f4e8c"
COLOR_EXITO = "#1b7a3d"
COLOR_ERROR = "#b3261e"


class AplicacionBancaria(tk.Tk):
    """Ventana principal: abrir cuenta, consultar, depositar/retirar e historial."""

    def __init__(self, servicio: ServicioBancario):
        super().__init__()
        self._servicio = servicio
        self._cuenta_activa: Optional[Cuenta] = None

        self.title("Sistema bancario")
        self.configure(bg=COLOR_FONDO, padx=16, pady=12)
        self.minsize(760, 600)
        self.protocol("WM_DELETE_WINDOW", self._al_cerrar)

        self._configurar_estilos()
        self._crear_variables()
        self._construir_interfaz()

    # ------------------------------------------------------------------ estilos
    def _configurar_estilos(self) -> None:
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.configure("TFrame", background=COLOR_FONDO)
        estilo.configure("Panel.TFrame", background=COLOR_PANEL)
        estilo.configure("Panel.TLabelframe", background=COLOR_PANEL, padding=10)
        estilo.configure(
            "Panel.TLabelframe.Label",
            background=COLOR_PANEL,
            font=("TkDefaultFont", 11, "bold"),
        )
        estilo.configure("Panel.TLabel", background=COLOR_PANEL)
        estilo.configure("Titulo.TLabel", background=COLOR_FONDO, font=("TkDefaultFont", 18, "bold"))
        estilo.configure("Saldo.TLabel", background=COLOR_PANEL, font=("TkDefaultFont", 18, "bold"))
        estilo.configure("Titular.TLabel", background=COLOR_PANEL, font=("TkDefaultFont", 10, "bold"))
        estilo.configure("Accent.TButton", background=COLOR_ACENTO, foreground="white")
        estilo.map("Accent.TButton", background=[("active", "#173d6e")])
        estilo.configure("Treeview.Heading", font=("TkDefaultFont", 9, "bold"))

    def _crear_variables(self) -> None:
        self._var_titular = tk.StringVar()
        self._var_numero = tk.StringVar()
        self._var_importe = tk.StringVar()
        self._var_titular_consulta = tk.StringVar(value="Titular: —")
        self._var_saldo = tk.StringVar(value="—")
        self._var_mensaje = tk.StringVar(value="Listo. Abre una cuenta o busca una existente.")

    # ------------------------------------------------------------ construcción
    def _construir_interfaz(self) -> None:
        ttk.Label(self, text="Operaciones bancarias", style="Titulo.TLabel").pack(anchor="w", pady=(0, 8))

        fila_superior = ttk.Frame(self)
        fila_superior.pack(fill="x")
        fila_superior.columnconfigure((0, 1), weight=1, uniform="mitad")
        self._construir_apertura(fila_superior).grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self._construir_consulta(fila_superior).grid(row=0, column=1, sticky="nsew", padx=(6, 0))

        self._construir_operaciones().pack(fill="x", pady=8)
        self._construir_historial().pack(fill="both", expand=True)

        self._etiqueta_mensaje = tk.Label(
            self, textvariable=self._var_mensaje, anchor="w", bg=COLOR_FONDO, fg=COLOR_EXITO
        )
        self._etiqueta_mensaje.pack(fill="x", pady=(8, 0))

    def _construir_apertura(self, padre: tk.Misc) -> ttk.LabelFrame:
        marco = ttk.LabelFrame(padre, text="Abrir cuenta", style="Panel.TLabelframe")
        ttk.Label(marco, text="Nombre del titular", style="Panel.TLabel").pack(anchor="w")
        entrada = ttk.Entry(marco, textvariable=self._var_titular)
        entrada.pack(fill="x", pady=4)
        entrada.bind("<Return>", lambda _e: self._al_crear_cuenta())
        ttk.Button(
            marco, text="Crear cuenta", style="Accent.TButton", command=self._al_crear_cuenta
        ).pack(anchor="w", pady=(4, 0))
        return marco

    def _construir_consulta(self, padre: tk.Misc) -> ttk.LabelFrame:
        marco = ttk.LabelFrame(padre, text="Consultar cuenta", style="Panel.TLabelframe")
        ttk.Label(marco, text="Número de cuenta", style="Panel.TLabel").pack(anchor="w")
        fila = ttk.Frame(marco, style="Panel.TFrame")
        fila.pack(fill="x", pady=4)
        entrada = ttk.Entry(fila, textvariable=self._var_numero)
        entrada.pack(side="left", fill="x", expand=True)
        entrada.bind("<Return>", lambda _e: self._al_buscar())
        ttk.Button(fila, text="Buscar", command=self._al_buscar).pack(side="left", padx=(6, 0))
        ttk.Label(marco, textvariable=self._var_titular_consulta, style="Titular.TLabel").pack(
            anchor="w", pady=(6, 0)
        )
        return marco

    def _construir_operaciones(self) -> ttk.LabelFrame:
        marco = ttk.LabelFrame(self, text="Operaciones", style="Panel.TLabelframe")
        columna_saldo = ttk.Frame(marco, style="Panel.TFrame")
        columna_saldo.pack(side="left", padx=(0, 40))
        ttk.Label(columna_saldo, text="Saldo disponible", style="Panel.TLabel").pack(anchor="w")
        ttk.Label(columna_saldo, textvariable=self._var_saldo, style="Saldo.TLabel").pack(anchor="w")

        columna_importe = ttk.Frame(marco, style="Panel.TFrame")
        columna_importe.pack(side="left", fill="x", expand=True)
        ttk.Label(columna_importe, text="Importe (MXN)", style="Panel.TLabel").pack(anchor="w")
        fila = ttk.Frame(columna_importe, style="Panel.TFrame")
        fila.pack(fill="x")
        entrada = ttk.Entry(fila, textvariable=self._var_importe, width=18)
        entrada.pack(side="left")
        entrada.bind("<Return>", lambda _e: self._al_depositar())
        ttk.Button(
            fila, text="Depositar", style="Accent.TButton", command=self._al_depositar
        ).pack(side="left", padx=(10, 0))
        ttk.Button(fila, text="Retirar", command=self._al_retirar).pack(side="left", padx=(6, 0))
        return marco

    def _construir_historial(self) -> ttk.LabelFrame:
        marco = ttk.LabelFrame(self, text="Historial de movimientos", style="Panel.TLabelframe")
        columnas = ("fecha", "operacion", "importe", "saldo")
        self._tabla = ttk.Treeview(marco, columns=columnas, show="headings", height=8)
        encabezados = {
            "fecha": ("Fecha y hora", 160, "w"),
            "operacion": ("Operación", 140, "w"),
            "importe": ("Importe (MXN)", 140, "e"),
            "saldo": ("Saldo (MXN)", 140, "e"),
        }
        for clave, (texto, ancho, ancla) in encabezados.items():
            self._tabla.heading(clave, text=texto)
            self._tabla.column(clave, width=ancho, anchor=ancla)
        barra = ttk.Scrollbar(marco, orient="vertical", command=self._tabla.yview)
        self._tabla.configure(yscrollcommand=barra.set)
        self._tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return marco

    # ---------------------------------------------------------------- mensajes
    def _mostrar_mensaje(self, texto: str, es_error: bool = False) -> None:
        self._var_mensaje.set(texto)
        self._etiqueta_mensaje.configure(fg=COLOR_ERROR if es_error else COLOR_EXITO)

    # ------------------------------------------------------- refresco de vistas
    def _mostrar_cuenta(self, cuenta: Cuenta) -> None:
        """Actualiza titular, saldo e historial con los datos de la cuenta."""
        self._cuenta_activa = cuenta
        self._var_numero.set(cuenta.numero_cuenta)
        self._var_titular_consulta.set(f"Titular: {cuenta.titular}")
        self._var_saldo.set(centavos_a_texto(cuenta.saldo_centavos))
        self._tabla.delete(*self._tabla.get_children())
        for mov in self._servicio.consultar_historial(cuenta.numero_cuenta):
            self._tabla.insert(
                "",
                "end",
                values=(
                    fecha_iso_a_texto(mov.fecha),
                    tipo_a_texto(mov.tipo_operacion.value),
                    centavos_a_texto(mov.importe_centavos),
                    centavos_a_texto(mov.saldo_resultante_centavos),
                ),
            )
        hijos = self._tabla.get_children()
        if hijos:
            self._tabla.see(hijos[-1])

    def _limpiar_cuenta(self) -> None:
        self._cuenta_activa = None
        self._var_titular_consulta.set("Titular: —")
        self._var_saldo.set("—")
        self._tabla.delete(*self._tabla.get_children())

    # ----------------------------------------------------------------- eventos
    def _al_crear_cuenta(self) -> None:
        try:
            cuenta = self._servicio.abrir_cuenta(self._var_titular.get())
            self._mostrar_cuenta(cuenta)
            self._var_titular.set("")
            self._mostrar_mensaje(
                f"Cuenta creada. Número de cuenta: {cuenta.numero_cuenta}. Saldo inicial $0.00."
            )
        except ErrorBancario as error:
            self._mostrar_mensaje(str(error), es_error=True)

    def _al_buscar(self) -> None:
        try:
            cuenta = self._servicio.buscar_cuenta(self._var_numero.get())
            self._mostrar_cuenta(cuenta)
            self._mostrar_mensaje(f"Cuenta {cuenta.numero_cuenta} localizada.")
        except ErrorBancario as error:
            self._limpiar_cuenta()
            self._mostrar_mensaje(str(error), es_error=True)

    def _al_depositar(self) -> None:
        self._ejecutar_operacion(self._servicio.depositar, "depósito registrado correctamente")

    def _al_retirar(self) -> None:
        self._ejecutar_operacion(self._servicio.retirar, "retiro registrado correctamente")

    def _ejecutar_operacion(self, operacion, mensaje_exito: str) -> None:
        if self._cuenta_activa is None:
            self._mostrar_mensaje("Primero busca o crea una cuenta.", es_error=True)
            return
        try:
            cuenta = operacion(self._cuenta_activa.numero_cuenta, self._var_importe.get())
            self._mostrar_cuenta(cuenta)
            self._var_importe.set("")
            self._mostrar_mensaje(f"Última operación: {mensaje_exito}.")
        except ErrorBancario as error:
            self._mostrar_mensaje(f"Operación rechazada. {error}", es_error=True)

    def _al_cerrar(self) -> None:
        self._servicio.cerrar()
        self.destroy()
