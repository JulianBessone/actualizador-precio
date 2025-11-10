import tkinter as tk
import pandas as pd
from tkinter import filedialog, messagebox, ttk
from selects.selectProvider import seleccionar_proveedor_dialogo
from utils.utils import providers as proveedores
from controllers.selectorInterprete import ejecutar_procesamiento

def seleccionar_archivo():
    archivo_path = filedialog.askopenfilename(
        filetypes=[("Todos los archivos", "*.*")]
    )

    if archivo_path:
        try:
            # MOSTRAR EL CUADRO DE DIÁLOGO PARA SELECCIONAR EL PROVEEDOR
            proveedor_seleccionado = seleccionar_proveedor_dialogo(proveedores)
            # Leer el archivo PDF


            resultado_procesamiento = ejecutar_procesamiento(proveedor_seleccionado, archivo_path)
                
            # 2. MUESTRA EL RESULTADO DE LA FUNCIÓN EN EL MENSAJE:
            messagebox.showinfo("Proceso Terminado", resultado_procesamiento)

            # Guardar los datos agrupados en un nuevo archivoExcel
            ##nuevo_archivo_path = filedialog.asksaveasfilename(
                #defaultextension = ".xlsx",
                #filetypes=[("Archivos de Excel", "*.xlsx")]
            #)
        except Exception as e:
            messagebox.showerror("Error", f"Hubo un problema al procesar el archivo: {e}")
