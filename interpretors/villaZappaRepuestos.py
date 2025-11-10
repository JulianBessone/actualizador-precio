# procesadores.py
import pandas as pd
import requests
import tabula
from utils.loading import mostrar_cargando,cerrar_cargando
import pdfplumber
import re

def pdf_para_dataframe_lumber(ruta_arquivo):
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
                            len(parte) > 4 and 
                            re.match(r'^[A-Za-z0-9\-]+$', parte) and not
                            re.search(r'[A-Za-z]{4,}', parte)
                        ) or (
                            '/' in parte and 
                            len(parte) >= 6 
                        )or ( 
                            len(parte) > 10 and 
                            parte.endswith('K') and
                            re.match(r'^[A-Za-z0-9\-]+$', parte)
                        ):  # No es solo números

                        if i + 1 < len(partes):
                        
                            siguiente = partes[ i + 1]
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

def detectar_precio(partes):
    """
    Detecta el precio en una lista de partes de texto.
    Retorna el precio y el índice donde se encontró.
    """
    patrones_precio = [
        r'^\d{1,3}(?:\.\d{3})*(?:,\d{2})?$',  # 1.522.223 o 1.522.223,00
        r'^\d+(?:,\d{2})?$',  # 4189 o 4189,00
        r'^\d{1,3}(?:\.\d{3})*,\d{2}$',  # 1.522.223,00
    ]
    
    # Buscar desde el final hacia el inicio (los precios suelen estar al final)
    for i in range(len(partes)-1, -1, -1):
        parte = partes[i].replace('USS', '').replace('USD', '').replace('$', '').strip()
        
        for patron in patrones_precio:
            if re.match(patron, parte):
                # Verificar que no sea un valor de caudal/altura
                if not es_valor_tecnico(parte, i, partes):
                    return parte, i
    
    return None, -1

def es_valor_tecnico(parte, indice, partes):
    """
    Determina si un valor es técnico (caudal, altura) en lugar de precio
    """
    # Valores técnicos suelen tener comas y estar en posiciones específicas
    if ',' in parte and indice < len(partes) - 3:
        # Si hay muchos valores con comas antes, probablemente sea técnico
        valores_con_comas = sum(1 for p in partes[max(0,indice-5):indice+1] if ',' in p)
        return valores_con_comas > 2
    
    # Si está cerca de unidades de medida, probablemente sea técnico
    unidades = ['"', "'", 'm.c.a.', 'm3', 'l/min', 'H.P.', 'R.P.M.']
    for j in range(max(0, indice-2), min(len(partes), indice+2)):
        if any(unidad in partes[j] for unidad in unidades):
            return True
    
    return False

def extraer_observaciones(partes, indice_precio):
    """Extrae las observaciones después del precio"""
    if indice_precio == -1 or indice_precio >= len(partes) - 1:
        return ""
    
    observaciones = " ".join(partes[indice_precio + 1:])
    # Limpiar observaciones comunes
    observaciones = re.sub(r'^(Con|Sin|Para|Opcional|Bronce|Fundición)\s*', '', observaciones)
    return observaciones.strip()

def pdf_para_data(ruta_archivos):
    with pdfplumber.open(ruta_archivos) as pdf:
        productos = []
        all_text = ""

        for page in pdf.pages:
            text = page.extract_text()
            all_text += text + "\n"

        lines = all_text.split('\n')
        print(f"Total de líneas: {len(lines)}")

        for linea in lines:
            ##if re.match(r'^\d{5}', linea):  # Líneas que empiezan con código
                partes = linea.split()
                if len(partes) >= 9:
                    # Detectar precio
                    precio, indice_precio = detectar_precio(partes)
                    
                    # Extraer campos básicos (primeros 9 campos)
                    producto = {
                        'codigo': partes[0],
                        'modelo': partes[1],
                        
                        'precio': precio if precio else "No encontrado",
                        'observaciones': extraer_observaciones(partes, indice_precio),
                        'linea_completa': linea
                    }
                    productos.append(producto)
                    print(f"Procesado: {producto['codigo']} - Precio: {producto['precio']}")
    
    return pd.DataFrame(productos)

# Versión alternativa más específica para diferentes tipos de bombas
def pdf_para_data_mejorado(ruta_archivos):
    with pdfplumber.open(ruta_archivos) as pdf:
        productos = []
        
        for page in pdf.pages:
            text = page.extract_text()
            lines = text.split('\n')
            
            for linea in lines:
                ##if re.match(r'^\d{5}', linea):  # Líneas que empiezan con código
                    producto = parsear_linea_bomba(linea)
                    if producto:
                        productos.append(producto)
    
    return pd.DataFrame(productos)

def parsear_linea_bomba(linea):
    """Parsea una línea individual de bomba"""
    partes = linea.split()
    if len(partes) < 9:
        return None
    
    # Buscar patrones específicos según el tipo de bomba
    precio, indice_precio = detectar_precio_avanzado(partes)
    
    # Determinar campos según la posición del precio
    campos_base = extraer_campos_base(partes, indice_precio)
    
    if campos_base:
        producto = {
            **campos_base,
            'precio': precio if precio else "No encontrado",
            'observaciones': extraer_observaciones(partes, indice_precio),
            'linea_completa': linea
        }
        if producto['precio'] == 'No encontrado':
            return None
        else:
            return producto
    
    return None

def detectar_precio_avanzado(partes):
    """Detección más avanzada de precios"""
    # Patrones más específicos
    patrones = [
        r'^\d{1,3}(?:\.\d{3})*$',  # 1.522.223
        r'^\d{4,}$',  # 4189 (4 o más dígitos)
        r'^\d{1,3}(?:\.\d{3})*,\d{2}$',  # 1.522.223,00
    ]
    
    # Buscar desde el final
    for i in range(len(partes)-1, -1, -1):
        parte_limpia = partes[i].replace('USS', '').replace('USD', '').replace('$', '').strip()
        
        for patron in patrones:
            if re.match(patron, parte_limpia):
                # Validaciones adicionales
                if es_precio_valido(parte_limpia, i, partes):
                    return parte_limpia, i
    
    return None, -1

def es_precio_valido(valor, indice, partes):
    """Valida si un valor detectado es realmente un precio"""
    # No puede ser muy temprano en la línea (los precios están al final)
    if indice < len(partes) / 2:
        return False
    
    # No puede seguir inmediatamente a "USS", "USD" o "$" (ya los removimos)
    
    # Verificar que no sea parte de medidas técnicas
    if indice > 0:
        anterior = partes[indice-1].lower()
        if any(palabra in anterior for palabra in ['r.p.m.', 'h.p.', 'm.c.a.', 'm3', 'l/min']):
            return False
    
    # Los precios suelen ser números más grandes
    try:
        num = float(valor.replace('.', '').replace(',', '.'))
        return num > 100  # Los precios generalmente son mayores a 100
    except:
        return False

def extraer_campos_base(partes, indice_precio):
    """Extrae los campos base según la estructura esperada"""
    try:
        # Los primeros campos son generalmente fijos
        campos = {
            'codigo': partes[0],
            'modelo': partes[1],
        }
        
        # Los campos de caudal dependen de cuántos hay antes del precio
        
        return campos
        
    except IndexError:
        return None


def interpretar_villaZappaR(archivo_path):

    """Procesa un archivo para el proveedor Villa Zapa."""
    print(f"--- Ejecutando el procesamiento para Villa Zapa ---")

    # 1. MOSTRAR MENSAJE DE CARGA
    root_temp, ventana_carga = mostrar_cargando()

    try:
        # 2. EJECUTAR LÍNEA BLOQUEANTE
        dataframe_combinado = pdf_para_dataframe_lumber(archivo_path)

        # 3. CERRAR MENSAJE DE CARGA
        cerrar_cargando(root_temp, ventana_carga)
        
        # --- CONTINUAR CON EL RESTO DE LA LÓGICA ---
        dataframe_combinado
        df = dataframe_combinado.copy()
        df

        dataframe_combinado.to_excel('precios_villaZappaRepuestos.xlsx',index=False)
        
        return f"Procesamiento de 'Villa Zapa' completado para: {archivo_path}"

    except Exception as e:
        # 4. CERRAR MENSAJE DE CARGA INCLUSO SI HAY UN ERROR
        cerrar_cargando(root_temp, ventana_carga)
        # Re-lanzar la excepción para que sea manejada por el llamador
        raise e



