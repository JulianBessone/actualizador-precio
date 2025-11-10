# procesadores.py
import pandas as pd
import requests
import tabula
from utils.loading import mostrar_cargando,cerrar_cargando
import pdfplumber
import re

def pdf_para_dataframe_mejorado(ruta):
    with pdfplumber.open(ruta) as pdf:
        productos = []

        for page in pdf.pages:
            text = page.extract_text()
            lines = text.split('\n')

            for linea in lines:
                    ##if re.match(r'^\d{5}', linea):  # Líneas que empiezan con código
                    # Dividir linea
                    partes = linea.split()
                    # Buscar patrones de código-precio en la línea
                    i = 0
                    codigoActual = ''
                    while i < len(partes):

                        parte = partes[i]

                        # Verificar si podría ser un código (10-14 caracteres, mix de letras/números/guiones)
                        if (
                            len(parte) >= 7 and
                            re.match(r'^[A-Za-z0-9\-]+$', parte) and not
                            re.search(r'[A-Za-z]{4,}', parte)
                        ):  # No es solo números
                            codigo = parte
                            precio = None

                            # Buscar en las próximas 3 columnas un número que parezca precio
                            for j in range(1, 6):
                                if i + j >= len(partes):  # no pasarse del final
                                   break
                                if i + j < len(partes):
                                    candidato = partes[i + j].replace(',', '.')
                                    if re.match(r'^\d+\.?\d*$', candidato) and float(candidato) > 2:
                                        precio = candidato
                                        break
                            
                            if precio:
                                productos.append((codigo, precio))
                                # Saltar hasta la posición después del precio encontrado
                                i += j
                                continue
                        i += 1
    print(productos)
    return pd.DataFrame(productos)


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


def interpretar_todoValvulas(archivo_path):
    """Procesa un archivo para el proveedor Todo Valvulas."""
    print(f"--- Ejecutando el procesamiento para Todo Valvulas ---")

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

        dataframe_combinado.to_excel('precios_todovalvulas.xlsx',index=False)
        
        return f"Procesamiento de 'Todo Valvulas' completado para: {archivo_path}"

    except Exception as e:
        # 4. CERRAR MENSAJE DE CARGA INCLUSO SI HAY UN ERROR
        cerrar_cargando(root_temp, ventana_carga)
        # Re-lanzar la excepción para que sea manejada por el llamador
        raise e


