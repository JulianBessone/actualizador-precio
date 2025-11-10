import tkinter as tk
from tkinter import filedialog
from tkinter import messagebox
from selects.selectDoc import seleccionar_archivo


root = tk.Tk()
root.title("Adapatador lista de precios")
root.geometry("500x400")

# Crear el botón para seleccionar archivo
seleccionar_archivo_padron_button = tk.Button(root, text="Seleccionar Lista de Precios", command=seleccionar_archivo, bg="lightgreen", font=("Arial", 12))
seleccionar_archivo_padron_button.pack(pady=80, expand=True)

# Agregar texto en la parte inferior
credit_label = tk.Label(root, text="Made with <3 by Bessone TI", font=("Arial", 8))
credit_label.pack(side="bottom", pady=10)


# Ejecutar la aplicación
root.mainloop()


