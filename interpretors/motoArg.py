# procesadores.py
import pandas as pd
import requests
import tabula
from utils.loading import mostrar_cargando,cerrar_cargando
import pdfplumber
import re

def pdf_para_dataframe_mejorado(ruta):
    # Leer el archivo saltando las filas iniciales
    df = pd.read_excel(ruta, skiprows=4, usecols=[0, 2], header=None)

    # Renombrar las columnas para mayor claridad
    df.columns = ["Código de producto", "Precio"]
    
    # Eliminar filas vacías o con encabezados erróneos
    df = df.dropna(subset=["Código de producto", "Precio"])
    
    # Limpiar datos (quitar espacios, convertir precios a número)
    df["Código de producto"] = df["Código de producto"].astype(str).str.strip()
    df["Precio"] = pd.to_numeric(df["Precio"], errors="coerce")
    
    # Quitar filas sin precio válido
    df = df.dropna(subset=["Precio"])
    
    return df


def pdf_para_dataframe(ruta_arquivo):
    # Extrai tabelas do arquivo PDF
    tabelas = tabula.read_pdf(
        ruta_arquivo, pages='all', 
    )

    # Inicializa um DataFrame vazio para armazenar as tabelas combinadas
    dataframe_combinado = pd.DataFrame()

    # Combina todas as tabelas em um único DataFrame
    for tabela in tabelas:
        df = tabela.copy()
        dataframe_combinado = pd.concat([dataframe_combinado, df], ignore_index=True)

    return dataframe_combinado


def interpretar_motoArg(archivo_path):
    """Procesa un archivo para el proveedor Moto ARG."""
    print(f"--- Ejecutando el procesamiento para Moto ARG ---")

    # 1. MOSTRAR MENSAJE DE CARGA
    root_temp, ventana_carga = mostrar_cargando()

    try:
        # 2. EJECUTAR LÍNEA BLOQUEANTE
        dataframe_combinado = pdf_para_dataframe_mejorado(archivo_path)

        # 3. CERRAR MENSAJE DE CARGA
        cerrar_cargando(root_temp, ventana_carga)
        
        # --- CONTINUAR CON EL RESTO DE LA LÓGICA ---
        dataframe_combinado
        df = dataframe_combinado.copy()
        df

        dataframe_combinado.to_excel('precios_motoArg.xlsx',index=False)
        
        return f"Procesamiento de 'Moto ARG' completado para: {archivo_path}"

    except Exception as e:
        # 4. CERRAR MENSAJE DE CARGA INCLUSO SI HAY UN ERROR
        cerrar_cargando(root_temp, ventana_carga)
        # Re-lanzar la excepción para que sea manejada por el llamador
        raise e


