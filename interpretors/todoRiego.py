# procesadores.py
import pandas as pd
import requests
import tabula
import numpy as np
from utils.loading import mostrar_cargando,cerrar_cargando

def pdf_para_dataframe(ruta_arquivo):
    """
    Extrae tablas de un PDF, las combina y aplica múltiples condiciones de limpieza.
    """
    tabelas = tabula.read_pdf(ruta_arquivo, pages='all')
    dataframe_combinado = pd.DataFrame()

    # Combina todas las tablas en un único DataFrame
    for tabela in tabelas:
        df = tabela.copy()
        dataframe_combinado = pd.concat([dataframe_combinado, df], ignore_index=True)

    # --- INICIO DE LA LIMPIEZA DE DATOS ---

    # 1. Definir los nombres de las columnas
    COLUMNA_CODIGO = 'CÓDIGO' 
    COLUMNAS_VALOR = [
        "U$S", 
        "PACK U$S", 
        "U$S Serie 5000", 
        "Qmax", 
        "U$S/m", 
        "U$S 19", 
        "DESCRIPCIÓN MODELO"
    ]

    # 🚨 Lista FINAL de columnas que DEBEN quedar
    COLUMNAS_FINALES_REQUERIDAS = [COLUMNA_CODIGO] + COLUMNAS_VALOR

    df = dataframe_combinado.copy()
    
    # 2. Convertir valores vacíos a NaN para un manejo consistente (especialmente con strings)
    # Reemplazamos celdas que solo contienen espacios o están vacías con NaN
    df = df.replace(r'^\s*$', np.nan, regex=True)

    # 3. Construir la condición lógica compleja
    
    # Condición A: La fila debe tener un valor en la columna 'Codigo'
    condicion_codigo = df[COLUMNA_CODIGO].notna()

    # Condición B: La fila debe tener un valor (no NaN) en AL MENOS UNA de las columnas de valor
    # Creamos un chequeo de 'no nulo' para cada columna y las combinamos con el operador OR (|)
    
    # Inicializamos la condición B como False
    condicion_valor = pd.Series([False] * len(df))

    # Iteramos sobre las columnas de valor y acumulamos la condición OR
    for col in COLUMNAS_VALOR:
        if col in df.columns:
            # Acumulamos: condicion_valor = condicion_valor OR (columna_actual NO ES NaN)
            condicion_valor = condicion_valor | df[col].notna()

    # 4. Aplicar el filtro final: (Codigo NO es NaN) AND (Cualquiera de las columnas de valor NO es NaN)
    # Usamos el operador lógico AND (&)
    filtro_final = condicion_codigo & condicion_valor
    
    dataframe_limpio = df[filtro_final].reset_index(drop=True)

    # 1. Identificar qué columnas requeridas existen realmente en el DataFrame limpio
    columnas_a_mantener = [col for col in COLUMNAS_FINALES_REQUERIDAS if col in dataframe_limpio.columns]
    
    print(f"Columnas finales seleccionadas: {columnas_a_mantener}")

    # --- TRANSFORMACIÓN ESPECÍFICA DE 'PACK U$S' ---
    COLUMNA_PACK = "PACK U$S"
    # 2. Seleccionar solo las columnas deseadas
    dataframe_proceso = dataframe_limpio[columnas_a_mantener]
    

    if COLUMNA_PACK in dataframe_proceso.columns:
        print(f"Aplicando split(' ') y seleccionando el segundo valor en la columna '{COLUMNA_PACK}'.")
        
        # 1. Aplicamos el split
        split_df = dataframe_proceso[COLUMNA_PACK].astype(str).str.split(" ", expand=True)
        
        # 2. Reemplazamos los valores donde no hay al menos 2 partes con NaN
        #    Esto previene errores si la columna [1] no existe o si el valor es 'nan'
        if 1 in split_df.columns:
            # Si el split tiene éxito y la columna [1] existe, la usamos
            # Si la columna [0] es 'nan', significa que el valor original era NaN, lo dejamos NaN
            dataframe_proceso[COLUMNA_PACK] = np.where(
                split_df[0] == 'nan',  # Si el valor original era NaN
                np.nan,                # Dejarlo como NaN
                split_df[1]            # Si no, usar el segundo valor
            )
        else:
            # Si el split no generó columna [1], el valor original probablemente no contenía espacios
            dataframe_proceso[COLUMNA_PACK] = np.nan

    COLUMNA_SERIE = "U$S Serie 5000"

    if COLUMNA_SERIE in dataframe_proceso.columns:
        print(f"Aplicando split(' ') y seleccionando el segundo valor en la columna '{COLUMNA_SERIE}'.")
        
        # 1. Aplicamos el split
        split_df = dataframe_proceso[COLUMNA_SERIE].astype(str).str.split(" ", expand=True)
        
        # 2. Reemplazamos los valores donde no hay al menos 2 partes con NaN
        #    Esto previene errores si la columna [1] no existe o si el valor es 'nan'
        if 0 in split_df.columns:
            # Si el split tiene éxito y la columna [1] existe, la usamos
            # Si la columna [0] es 'nan', significa que el valor original era NaN, lo dejamos NaN
            dataframe_proceso[COLUMNA_SERIE] = np.where(
                split_df[0] == 'nan',  # Si el valor original era NaN
                np.nan,                # Dejarlo como NaN
                split_df[0]            # Si no, usar el segundo valor
            )
        else:
            # Si el split no generó columna [1], el valor original probablemente no contenía espacios
            dataframe_proceso[COLUMNA_SERIE] = np.nan

    COLUMNA_DECINUEVE = "U$S 19"

    if COLUMNA_DECINUEVE in dataframe_proceso.columns:
        print(f"Aplicando split(' ') y seleccionando el segundo valor en la columna '{COLUMNA_DECINUEVE}'.")
        
        # 1. Aplicamos el split
        split_df = dataframe_proceso[COLUMNA_DECINUEVE].astype(str).str.split(" ", expand=True)
        
        # 2. Reemplazamos los valores donde no hay al menos 2 partes con NaN
        #    Esto previene errores si la columna [1] no existe o si el valor es 'nan'
        if 0 in split_df.columns:
            # Si el split tiene éxito y la columna [1] existe, la usamos
            # Si la columna [0] es 'nan', significa que el valor original era NaN, lo dejamos NaN
            dataframe_proceso[COLUMNA_DECINUEVE] = np.where(
                split_df[0] == 'nan',  # Si el valor original era NaN
                np.nan,                # Dejarlo como NaN
                split_df[0]            # Si no, usar el segundo valor
            )
        else:
            # Si el split no generó columna [1], el valor original probablemente no contenía espacios
            dataframe_proceso[COLUMNA_DECINUEVE] = np.nan
    

    # --- CONSOLIDACIÓN FINAL DE PRECIOS ---
    
    # 1. Identificar las columnas de precio que existen en el DataFrame
    columnas_precio_existentes = [col for col in COLUMNAS_VALOR if col in dataframe_proceso.columns]
    
    if not columnas_precio_existentes:
        raise ValueError("Error: No se encontró ninguna de las columnas de precio requeridas para consolidar.")

    print(f"Consolidando precios desde: {columnas_precio_existentes}")

    # 2. Usar .bfill(axis=1) para mover el primer valor NO NULO a la derecha (eje de las columnas).
    #    Luego, tomamos el valor de la primera columna (el resultado del bfill).
    #    La columna 'Precio' se crea tomando el primer valor no nulo de las columnas de precio.
    dataframe_proceso['Precio'] = dataframe_proceso[columnas_precio_existentes].bfill(axis=1).iloc[:, 0]
    
    # --- CREACIÓN DEL DATAFRAME FINAL DE 2 COLUMNAS ---
    
    # 3. Eliminar filas donde el precio consolidado sea nulo (por seguridad)
    dataframe_final = dataframe_proceso.dropna(subset=['Precio']).copy()
    
    # 4. Seleccionar solo las dos columnas requeridas: Codigo y Precio
    dataframe_final = dataframe_final[[COLUMNA_CODIGO, 'Precio']]

    # Opcional: Mostrar estadísticas de limpieza
    filas_originales = len(dataframe_combinado)
    filas_limpias = len(dataframe_limpio)
    print(f"Limpiando datos: Aplicando filtro de Código Y Valor.")
    print(f"Filas originales: {filas_originales}. Filas después de limpieza: {filas_limpias}. ({filas_originales - filas_limpias} removidas)")
        
    return dataframe_proceso



def interpretar_todoRiego(archivo_path):
    """Procesa un archivo para el proveedor Todo Riego."""
    print(f"--- Ejecutando el procesamiento para Todo Riego ---")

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

        dataframe_combinado.to_excel('precios_todoRiego.xlsx',index=False)
        
        return f"Procesamiento de 'Todo Riego' completado para: {archivo_path}"

    except Exception as e:
        # 4. CERRAR MENSAJE DE CARGA INCLUSO SI HAY UN ERROR
        cerrar_cargando(root_temp, ventana_carga)
        # Re-lanzar la excepción para que sea manejada por el llamador
        raise e

