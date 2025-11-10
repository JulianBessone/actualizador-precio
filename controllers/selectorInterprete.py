from interpretors.default import interpretar_default
from interpretors.wilo import interpretar_wilo
from interpretors.franklin import interpretar_franklinElectric
from interpretors.todoRiego import interpretar_todoRiego
from interpretors.ksb import interpretar_ksb
from interpretors.villaZappa import interpretar_villaZappa
from interpretors.villaZappaRepuestos import interpretar_villaZappaR
from interpretors.todoValvulas import interpretar_todoValvulas
from interpretors.pearl import interpretar_pearl
from interpretors.motoArg import interpretar_motoArg

def ejecutar_procesamiento(proveedor, archivo_path):
    """
    Actúa como un 'switch' para ejecutar la función de procesamiento
    correcta basada en el proveedor seleccionado.
    """
    
    # Mapeo de proveedor (llave del diccionario) a función (valor del diccionario)
    mapeo_funciones = {
        "Todo Riego": interpretar_todoRiego,
        "Villa Zappa": interpretar_villaZappa,
        "Villa Zappa (Repuestos)": interpretar_villaZappaR,
        "Wilo": interpretar_wilo,
        "Franklin Electric": interpretar_franklinElectric,
        "KSB": interpretar_ksb,
        "Todo Valvulas": interpretar_todoValvulas,
        "Pearl": interpretar_pearl,
        "Moto ARG": interpretar_motoArg,
        
        # Agrega el resto de proveedores aquí (Pearl, KSB, etc.)
        # Por ejemplo:
        # "Pearl": interpretar_pearl, 
        # "KSB": interpretar_ksb,
    }

    # 1. Obtiene la función del diccionario.
    #    Si el proveedor no está en el diccionario, usa interpretar_default como fallback.
    funcion_a_ejecutar = mapeo_funciones.get(proveedor, interpretar_default)

    # 2. Ejecuta la función seleccionada, pasándole el archivo_path.
    #    La función devuelve un mensaje de resultado/éxito.
    mensaje_resultado = funcion_a_ejecutar(archivo_path)
    
    return mensaje_resultado