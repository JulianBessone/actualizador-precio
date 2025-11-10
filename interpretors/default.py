# procesadores.py
import pandas as pd
import requests
import tabula
from utils.loading import mostrar_cargando,cerrar_cargando

def pdf_para_dataframe(ruta_arquivo):
    # Extrai tabelas do arquivo PDF
    tabelas = tabula.read_pdf(ruta_arquivo, pages='all')

    # Inicializa um DataFrame vazio para armazenar as tabelas combinadas
    dataframe_combinado = pd.DataFrame()

    # Combina todas as tabelas em um único DataFrame
    for tabela in tabelas:
        df = tabela.copy()
        dataframe_combinado = pd.concat([dataframe_combinado, df], ignore_index=True)

    return dataframe_combinado


def interpretar_default(proveedor, archivo_path):
    """Función de manejo por defecto para proveedores no mapeados."""
    return f"No hay una función específica para el proveedor '{proveedor}'. Archivo: {archivo_path}"