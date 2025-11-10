import tkinter as tk
from tkinter import messagebox, ttk

def mostrar_cargando():
    """Crea y muestra una ventana simple de 'Cargando...'."""
    # Necesitamos una instancia de tk.Tk() para crear un Toplevel,
    # ya que no tenemos acceso a la raíz principal de la aplicación.
    root_temp = tk.Tk()
    root_temp.withdraw() # Oculta la ventana raíz principal

    ventana_carga = tk.Toplevel(root_temp)
    ventana_carga.title("Procesando...")
    ventana_carga.geometry("300x70")
    ventana_carga.resizable(False, False)
    ventana_carga.attributes("-topmost", True) # Mantener la ventana siempre arriba

    # Centrar el diálogo (mejora la UX)
    dialog_width = 300
    dialog_height = 70
    screen_width = ventana_carga.winfo_screenwidth()
    screen_height = ventana_carga.winfo_screenheight()
    x = int((screen_width / 2) - (dialog_width / 2))
    y = int((screen_height / 2) - (dialog_height / 2))
    ventana_carga.geometry(f"{dialog_width}x{dialog_height}+{x}+{y}")
    
    # Mensaje
    tk.Label(ventana_carga, text="Cargando datos del PDF, por favor espere...", font=('Arial', 10, 'bold')).pack(pady=15)
    
    # 🚨 LÍNEA CRUCIAL: Forzamos la actualización de la UI para que la ventana se dibuje
    # ANTES de que comience el proceso de larga duración (que es bloqueante).
    ventana_carga.update()
    
    # Devolvemos ambas referencias para poder cerrarlas más tarde
    return root_temp, ventana_carga

def cerrar_cargando(root_temp, ventana_carga):
    """Destruye la ventana de carga y la raíz temporal."""
    if ventana_carga.winfo_exists():
        ventana_carga.destroy()
    if root_temp.winfo_exists():
        root_temp.destroy()