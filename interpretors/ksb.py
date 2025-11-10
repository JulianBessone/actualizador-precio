# procesadores.py
import pandas as pd
import requests
import tabula
from utils.loading import mostrar_cargando,cerrar_cargando
import pdfplumber
import re



def pdf_para_dataframe(ruta_arquivo):
    with pdfplumber.open(ruta_arquivo) as pdf:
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
                while i < len(partes):
                    parte = partes[i]

                    # Verificar si podría ser un código (10-14 caracteres, mix de letras/números/guiones)
                    if (
                            len(parte) == 8 and 
                            re.match(r'^[A-Za-z0-9\-]+$', parte) and not
                            re.search(r'[A-Za-z]{6,}', parte)
                        ) or '/' in parte and len(parte) >= 6 or ( len(parte) > 10 and 
                        parte.endswith('K') and
                        re.match(r'^[A-Za-z0-9\-]+$', parte)):  # No es solo números

                        if i + 1 < len(partes):
                        
                            siguiente = partes[ -1]
                            precio_posible = siguiente.replace(',', '.')
                            
                            # Verificar si el siguiente es un número (precio)
                            if re.match(r'^\d+\.?\d*$', precio_posible):
                                codigo = parte
                                precio = precio_posible
                                productos.append((codigo, precio))
                                i += 1  # Saltar código y precio
                                continue
                    i += 1
    print(productos)
    return pd.DataFrame(productos)
    


def interpretar_ksb(archivo_path):

    """Procesa un archivo para el proveedor KSB."""
    print(f"--- Ejecutando el procesamiento para KSB ---")

    # 1. MOSTRAR MENSAJE DE CARGA
    root_temp, ventana_carga = mostrar_cargando()

    try:
        # 2. EJECUTAR LÍNEA BLOQUEANTE
        dataframe_combinado = pdf_para_dataframe(archivo_path)

        # 3. CERRAR MENSAJE DE CARGA
        cerrar_cargando(root_temp, ventana_carga)
        
        # --- CONTINUAR CON EL RESTO DE LA LÓGICA ---
        dataframe_combinado
        df = dataframe_combinado.copy()
        df

        dataframe_combinado.to_excel('precios_KSB.xlsx',index=False)
        
        return f"Procesamiento de 'KSB' completado para: {archivo_path}"

    except Exception as e:
        # 4. CERRAR MENSAJE DE CARGA INCLUSO SI HAY UN ERROR
        cerrar_cargando(root_temp, ventana_carga)
        # Re-lanzar la excepción para que sea manejada por el llamador
        raise e





    






