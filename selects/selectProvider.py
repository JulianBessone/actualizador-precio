import tkinter as tk
import pandas as pd
from tkinter import filedialog, messagebox, ttk

def seleccionar_proveedor_dialogo(opciones):
    """Muestra un diálogo para seleccionar un proveedor de una lista."""
    root = tk.Tk()
    root.withdraw()  # Oculta la ventana principal de tkinter

    dialogo = tk.Toplevel(root)
    dialogo.title("Seleccionar Proveedor")
    dialogo.geometry("300x130")
    dialogo.resizable(False, False)

    seleccion_hecha = tk.StringVar(dialogo)
    seleccion_hecha.set(opciones[0])  # Establece la primera opción como predeterminada
    resultado = None

    def aceptar():
        nonlocal resultado
        resultado = seleccion_hecha.get()
        dialogo.destroy()

    # Etiqueta
    tk.Label(dialogo, text="Seleccione un proveedor:").pack(pady=5)

    # Combobox (Menú desplegable)
    combo_proveedores = ttk.Combobox(dialogo, textvariable=seleccion_hecha, values=opciones, state="readonly")
    combo_proveedores.pack(pady=5)
    
    # Botón de Aceptar
    tk.Button(dialogo, text="Aceptar", command=aceptar).pack(pady=10)

    # Espera a que el diálogo se cierre
    root.wait_window(dialogo)
    root.destroy() # Cierra la instancia de tkinter root

    return resultado