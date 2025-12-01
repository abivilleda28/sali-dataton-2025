import json
import pandas as pd
import numpy as np
from concurrent.futures import ThreadPoolExecutor
from tqdm import tqdm
import os
import sqlite3
from datetime import datetime

# Intentar importar sklearn para One-Class SVM (opcional)
try:
    from sklearn.svm import OneClassSVM
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except (ImportError, ValueError):
    SKLEARN_AVAILABLE = False


def obtener_valor_anidado(diccionario, ruta):
    """
    Obtiene un valor de un diccionario anidado usando una ruta en formato 'clave1.clave2.clave3'
    Retorna None si no existe
    """
    if diccionario is None:
        return None
    
    claves = ruta.split('.')
    valor = diccionario
    
    for clave in claves:
        if isinstance(valor, dict) and clave in valor:
            valor = valor[clave]
        elif isinstance(valor, list) and len(valor) > 0:
            # Si encontramos una lista, intentar acceder al primer elemento
            valor = valor[0] if isinstance(valor[0], dict) else None
            if valor is None:
                return None
            if clave in valor:
                valor = valor[clave]
            else:
                return None
        else:
            return None
    
    return valor


def convertir_a_numero(valor):
    """
    Convierte un valor a número si es posible, retorna None si no es posible.
    Maneja diccionarios, strings y tipos numéricos.
    """
    if valor is None:
        return None
    
    if isinstance(valor, (int, float)):
        return float(valor)
    
    if isinstance(valor, dict):
        # Si es un diccionario, intentar obtener el valor numérico
        # Buscar claves comunes que puedan contener valores numéricos
        claves_comunes = ['valor', 'value', 'amount', 'monto', 'importe', 'total']
        for clave in claves_comunes:
            if clave in valor:
                resultado = convertir_a_numero(valor[clave])
                if resultado is not None:
                    return resultado
        # Si no encuentra claves comunes, buscar cualquier valor numérico
        valores = [v for v in valor.values() if isinstance(v, (int, float))]
        if valores:
            return float(valores[0])
        return None
    
    if isinstance(valor, str):
        # Intentar convertir string a número
        try:
            # Remover espacios y caracteres comunes
            valor_limpio = valor.strip().replace(',', '').replace('$', '').replace(' ', '').replace('USD', '')
            if valor_limpio:
                return float(valor_limpio)
        except:
            pass
    
    return None


def extraer_anio(fecha_str):
    """Extrae el año de una fecha en formato ISO (ej: '2021-05-19T20:53:58Z') como int"""
    if fecha_str:
        try:
            return int(fecha_str[:4])
        except:
            return None
    return None


def extraer_mes(fecha_str):
    """Extrae el mes de una fecha en formato ISO (ej: '2021-05-19T20:53:58Z') como int"""
    if fecha_str and len(fecha_str) >= 7:
        try:
            return int(fecha_str[5:7])
        except:
            pass
    return None


# Constantes de salarios mínimos
SALARIOS_MINIMOS = {
    2020: 123.22,
    2021: 141.70,
    2022: 172.87,
    2023: 207.44,
    2024: 248.93,
    2025: 278.80
}

FACTOR_INTEGRADOR_2020_2022 = 1.0452
FACTOR_INTEGRADOR_2023_2025 = 1.0493
SALARIO_MAXIMO_MENSUAL = 133000
SALARIO_MAXIMO_ANUAL = (SALARIO_MAXIMO_MENSUAL * 12) + 575364


def calcular_salario_minimo(anio, tipo_declaracion):
    """
    Calcula el salario mínimo según el año y tipo de declaración.
    Para INICIAL: multiplica por 30 (mensual)
    Para MODIFICACIÓN: multiplica por 365 (anual)
    Para CONCLUSIÓN: retorna None (no se verifica)
    """
    if tipo_declaracion == 'CONCLUSIÓN':
        return None
    
    if anio not in SALARIOS_MINIMOS:
        return None
    
    salario_minimo = SALARIOS_MINIMOS[anio]
    
    # Aplicar factor integrador según el año
    if 2020 <= anio <= 2022:
        salario_minimo *= FACTOR_INTEGRADOR_2020_2022
    elif 2023 <= anio <= 2025:
        salario_minimo *= FACTOR_INTEGRADOR_2023_2025
    
    # Multiplicar según el tipo de declaración
    if tipo_declaracion == 'INICIAL':
        return salario_minimo * 30  # Mensual
    elif tipo_declaracion == 'MODIFICACIÓN':
        return salario_minimo * 365  # Anual
    
    return None


def verificar_alertas_salario(remuneracion, anio, tipo_declaracion):
    """
    Verifica si la remuneración está fuera de los parámetros de salario.
    No verifica para CONCLUSIÓN.
    """
    if remuneracion is None or anio is None or tipo_declaracion == 'CONCLUSIÓN':
        return None
    
    salario_minimo = calcular_salario_minimo(anio, tipo_declaracion)
    
    if salario_minimo is None:
        return None
    
    if remuneracion < salario_minimo:
        return "es menor al salario minimo"
    elif remuneracion > SALARIO_MAXIMO_ANUAL:
        return "es mayor al salario maximo"
    
    return None


def obtener_valor_y_moneda(diccionario, ruta_base):
    """
    Obtiene el valor y la moneda de una ruta base.
    Retorna (valor_numero, moneda_string)
    """
    valor = convertir_a_numero(obtener_valor_anidado(diccionario, f'{ruta_base}.valor'))
    moneda = obtener_valor_anidado(diccionario, f'{ruta_base}.moneda')
    if moneda is None:
        moneda = 'N/A'
    return valor, str(moneda) if moneda else 'N/A'


def procesar_actividades_lista(diccionario, ruta_base):
    """
    Procesa una lista de actividades y retorna:
    - conteo: número de elementos en la lista
    - max_remuneracion: máximo valor de remuneracion.valor en la lista
    """
    actividades = obtener_valor_anidado(diccionario, f'{ruta_base}.actividades')
    
    if not actividades:
        return 0, None
    
    if isinstance(actividades, list):
        conteo = len(actividades)
        max_remuneracion = None
        
        for actividad in actividades:
            if isinstance(actividad, dict):
                remuneracion = convertir_a_numero(
                    obtener_valor_anidado(actividad, 'remuneracion.valor')
                )
                if remuneracion is not None:
                    if max_remuneracion is None or remuneracion > max_remuneracion:
                        max_remuneracion = remuneracion
        
        return conteo, max_remuneracion
    elif isinstance(actividades, dict):
        # Si es un solo diccionario, contar como 1
        remuneracion = convertir_a_numero(
            obtener_valor_anidado(actividades, 'remuneracion.valor')
        )
        return 1, remuneracion
    
    return 0, None


def contar_elementos(lista_o_dict):
    """Cuenta el número de elementos en una lista o dict"""
    if isinstance(lista_o_dict, list):
        return len(lista_o_dict)
    elif isinstance(lista_o_dict, dict):
        return 1 if lista_o_dict else 0
    return 0


def procesar_declaracion(declaracion):
    """
    Procesa una declaración individual y retorna un diccionario con los datos extraídos.
    """
    try:
        # Extraer campos básicos
        tipo = obtener_valor_anidado(declaracion, 'metadata.tipo')
        id_declaracion = obtener_valor_anidado(declaracion, 'id')
        institucion = obtener_valor_anidado(declaracion, 'metadata.institucion')
        
        # Extraer fecha de actualización, año y mes
        fecha_actualizacion = obtener_valor_anidado(declaracion, 'metadata.actualizacion')
        anio = extraer_anio(fecha_actualizacion)
        mes = extraer_mes(fecha_actualizacion)
        
        # Extraer datos generales
        nombre = obtener_valor_anidado(declaracion, 'declaracion.situacionPatrimonial.datosGenerales.nombre')
        primer_apellido = obtener_valor_anidado(declaracion, 'declaracion.situacionPatrimonial.datosGenerales.primerApellido')
        segundo_apellido = obtener_valor_anidado(declaracion, 'declaracion.situacionPatrimonial.datosGenerales.segundoApellido')
        
        # Extraer campos según el tipo de declaración
        otros_ingresos_total = None
        total_ingresos_netos = None
        ingreso_neto_declarante = None
        remuneracion_cargo_publico = None
        total_ingresos_conclusion = None  # Para calcular ingresoParejaDependiente
        
        if tipo == 'MODIFICACIÓN':
            otros_ingresos_total, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.otrosIngresosAnualesTotal'
            )
            total_ingresos_netos, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.totalIngresosAnualesNetos'
            )
            ingreso_neto_declarante, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.ingresoAnualNetoDeclarante'
            )
            remuneracion_cargo_publico, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.remuneracionAnualCargoPublico'
            )
        
        elif tipo == 'INICIAL':
            otros_ingresos_total = None  # N/A para inicial
            total_ingresos_netos, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.totalIngresosMensualesNetos'
            )
            ingreso_neto_declarante, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.ingresoMensualNetoDeclarante'
            )
            remuneracion_cargo_publico, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.remuneracionMensualCargoPublico'
            )
        
        elif tipo == 'CONCLUSIÓN':
            otros_ingresos_total = None  # N/A para conclusión
            total_ingresos_netos, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.totalIngresosConclusionNetos'
            )
            total_ingresos_conclusion = total_ingresos_netos  # Guardar para cálculo
            ingreso_neto_declarante, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.ingresoConclusionNetoDeclarante'
            )
            remuneracion_cargo_publico, _ = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.remuneracionConclusionCargoPublico'
            )
        
        # Extraer otros ingresos con moneda
        otros_ingresos, otros_ingresos_moneda = obtener_valor_y_moneda(
            declaracion, 'declaracion.situacionPatrimonial.ingresos.otrosIngresos.remuneracionTotal'
        )
        
        # Extraer actividad industrial con moneda y procesar actividades
        actividad_industrial, actividad_industrial_moneda = obtener_valor_y_moneda(
            declaracion, 'declaracion.situacionPatrimonial.ingresos.actividadIndustrialComercialEmpresarial.remuneracionTotal'
        )
        conteo_act_industrial, max_act_industrial = procesar_actividades_lista(
            declaracion, 'declaracion.situacionPatrimonial.ingresos.actividadIndustrialComercialEmpresarial'
        )
        
        # Extraer actividad financiera con moneda y procesar actividades
        actividad_financiera, actividad_financiera_moneda = obtener_valor_y_moneda(
            declaracion, 'declaracion.situacionPatrimonial.ingresos.actividadFinanciera.remuneracionTotal'
        )
        conteo_act_financiera, max_act_financiera = procesar_actividades_lista(
            declaracion, 'declaracion.situacionPatrimonial.ingresos.actividadFinanciera'
        )
        
        # Extraer servicios profesionales con moneda y procesar actividades
        servicios_profesionales, servicios_profesionales_moneda = obtener_valor_y_moneda(
            declaracion, 'declaracion.situacionPatrimonial.ingresos.serviciosProfesionales.remuneracionTotal'
        )
        conteo_serv_prof, max_serv_prof = procesar_actividades_lista(
            declaracion, 'declaracion.situacionPatrimonial.ingresos.serviciosProfesionales'
        )
        
        # Extraer enajenación de bienes (solo MODIFICACIÓN y CONCLUSIÓN)
        enajenacion_bienes = None
        enajenacion_bienes_moneda = 'N/A'
        conteo_enajenacion = 0
        max_enajenacion = None
        
        if tipo in ['MODIFICACIÓN', 'CONCLUSIÓN']:
            enajenacion_bienes, enajenacion_bienes_moneda = obtener_valor_y_moneda(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.enajenacionBienes'
            )
            conteo_enajenacion, max_enajenacion = procesar_actividades_lista(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.enajenacionBienes'
            )
        
        # Procesar actividades de otros ingresos
        conteo_otros_ingresos, max_otros_ingresos = procesar_actividades_lista(
            declaracion, 'declaracion.situacionPatrimonial.ingresos.otrosIngresos'
        )
        
        # Calcular ingreso pareja dependiente (solo para CONCLUSIÓN)
        ingreso_pareja_dependiente = None
        if tipo == 'CONCLUSIÓN' and ingreso_neto_declarante is not None and total_ingresos_conclusion is not None:
            ingreso_pareja_dependiente = total_ingresos_conclusion - ingreso_neto_declarante
        
        # Contar vehículos e inmuebles
        vehiculos = obtener_valor_anidado(declaracion, 'declaracion.situacionPatrimonial.vehiculos.vehiculo')
        num_vehiculos = contar_elementos(vehiculos)
        
        bienes_inmuebles = obtener_valor_anidado(declaracion, 'declaracion.situacionPatrimonial.bienesInmuebles.bienInmueble')
        num_bienes_inmuebles = contar_elementos(bienes_inmuebles)
        
        # Extraer datos de empleo/cargo/comisión
        area_adscripcion = obtener_valor_anidado(declaracion, 'declaracion.situacionPatrimonial.datosEmpleoCargoComision.areaAdscripcion')
        fecha_toma_posesion = obtener_valor_anidado(declaracion, 'declaracion.situacionPatrimonial.datosEmpleoCargoComision.fechaTomaPosesion')
        nombre_ente_publico = obtener_valor_anidado(declaracion, 'declaracion.situacionPatrimonial.datosEmpleoCargoComision.nombreEntePublico')
        empleo_cargo_comision = obtener_valor_anidado(declaracion, 'declaracion.situacionPatrimonial.datosEmpleoCargoComision.empleoCargoComision')
        
        # Crear registro con el orden especificado
        registro = {
            'id': id_declaracion,
            'tipo': tipo,
            'institucion': institucion,
            'anio': anio,
            'mes': mes,
            'id_persona': None,  # Se asignará después
            'nombre': nombre,
            'primerApellido': primer_apellido,
            'segundoApellido': segundo_apellido,
            'remuneracionCargoPublico': remuneracion_cargo_publico,
            'remuneracionCargoPublico_moneda': obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.remuneracionAnualCargoPublico.moneda'
            ) or obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.remuneracionMensualCargoPublico.moneda'
            ) or obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.remuneracionConclusionCargoPublico.moneda'
            ) or 'N/A',
            'otrosIngresosTotal': otros_ingresos_total if otros_ingresos_total is not None else 'N/A',
            'otrosIngresosTotal_moneda': obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.otrosIngresosAnualesTotal.moneda'
            ) or 'N/A',
            'actividadIndustrialComercialEmpresarial': actividad_industrial,
            'actividadIndustrialComercialEmpresarial_moneda': actividad_industrial_moneda,
            'conteoActividadIndustrial': conteo_act_industrial,
            'maxActividadIndustrial': max_act_industrial,
            'actividadFinanciera': actividad_financiera,
            'actividadFinanciera_moneda': actividad_financiera_moneda,
            'conteoActividadFinanciera': conteo_act_financiera,
            'maxActividadFinanciera': max_act_financiera,
            'serviciosProfesionales': servicios_profesionales,
            'serviciosProfesionales_moneda': servicios_profesionales_moneda,
            'conteoServiciosProfesionales': conteo_serv_prof,
            'maxServiciosProfesionales': max_serv_prof,
            'enajenacionBienes': enajenacion_bienes if enajenacion_bienes is not None else 'N/A',
            'enajenacionBienes_moneda': enajenacion_bienes_moneda,
            'conteoEnajenacionBienes': conteo_enajenacion,
            'maxEnajenacionBienes': max_enajenacion,
            'otrosIngresos': otros_ingresos,
            'otrosIngresos_moneda': otros_ingresos_moneda,
            'conteoOtrosIngresos': conteo_otros_ingresos,
            'maxOtrosIngresos': max_otros_ingresos,
            'ingresoNetoDeclarante': ingreso_neto_declarante,
            'ingresoNetoDeclarante_moneda': obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.ingresoAnualNetoDeclarante.moneda'
            ) or obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.ingresoMensualNetoDeclarante.moneda'
            ) or obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.ingresoConclusionNetoDeclarante.moneda'
            ) or 'N/A',
            'ingresoParejaDependiente': ingreso_pareja_dependiente,
            'totalIngresosNetos': total_ingresos_netos,
            'totalIngresosNetos_moneda': obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.totalIngresosAnualesNetos.moneda'
            ) or obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.totalIngresosMensualesNetos.moneda'
            ) or obtener_valor_anidado(
                declaracion, 'declaracion.situacionPatrimonial.ingresos.totalIngresosConclusionNetos.moneda'
            ) or 'N/A',
            'Crecimiento': None,  # Se calculará después
            'remuneracionCargoPublico_crecimiento': None,  # Se calculará después
            'otrosIngresosTotal_crecimiento': None,  # Se calculará después
            'totalIngresosNetos_crecimiento': None,  # Se calculará después
            'vehiculo': num_vehiculos,
            'bienInmueble': num_bienes_inmuebles,
            'areaAdscripcion': area_adscripcion,
            'fechatomaposesion': fecha_toma_posesion,
            'nombreEntePublico': nombre_ente_publico,
            'empleoCargoComision': empleo_cargo_comision,
            'mensajeError': None,  # Se calculará después
        }
        
        return registro
    
    except Exception as e:
        print(f"Error procesando declaración: {e}")
        import traceback
        traceback.print_exc()
        return None


def normalizar_nombre(nombre):
    """Normaliza nombres para comparación (minúsculas y sin espacios extra)"""
    if nombre:
        return str(nombre).strip().lower()
    return ""


def asignar_id_persona(registros):
    """
    Asigna id_persona basado en nombre, primerApellido y segundoApellido.
    Retorna id_persona como int.
    """
    personas_map = {}
    id_persona_counter = 1
    
    for registro in registros:
        nombre = normalizar_nombre(registro.get('nombre'))
        primer_apellido = normalizar_nombre(registro.get('primerApellido'))
        segundo_apellido = normalizar_nombre(registro.get('segundoApellido'))
        
        clave_persona = (nombre, primer_apellido, segundo_apellido)
        
        if clave_persona not in personas_map:
            personas_map[clave_persona] = id_persona_counter
            id_persona_counter += 1
        
        registro['id_persona'] = personas_map[clave_persona]
    
    return registros


def calcular_crecimiento_campo_registro(args):
    """
    Calcula el crecimiento para un campo específico de un registro.
    Args: (idx, id_persona, anio, tipo, valor_actual, campo, historial_persona)
    Retorna: valor de crecimiento o None
    Solo calcula para MODIFICACIÓN.
    
    IMPORTANTE: 
    - Busca el año anterior INMEDIATO del mismo declarante (anio - 1)
    - Solo usa MODIFICACIÓN
    - Si no hay año anterior de MODIFICACIÓN, retorna None (se convertirá a 'N/A')
    - Fórmula: ((valor_final - valor_inicial) / valor_inicial) * 100
    - El historial debe estar ordenado por año y solo contiene registros anteriores (idx_hist < idx)
    """
    idx, id_persona, anio, tipo, valor_actual, campo, historial_persona = args
    
    # Solo calcular para MODIFICACIÓN
    if tipo != 'MODIFICACIÓN':
        return None
    
    if id_persona not in historial_persona or campo not in historial_persona[id_persona]:
        return None
    
    # Validar que anio sea numérico
    if anio is None:
        return None
    
    # Buscar el valor del año anterior INMEDIATO (anio - 1) del mismo declarante
    # Solo MODIFICACIÓN, y que haya sido procesado ANTES (idx_hist < idx)
    anio_anterior = anio - 1
    valor_anterior = None
    
    # Buscar en el historial el valor del año anterior inmediato
    # El historial está ordenado por año, así que podemos buscar directamente
    for anio_hist, tipo_hist, valor_hist, idx_hist in historial_persona[id_persona][campo]:
        # CRÍTICO: Solo considerar registros procesados ANTES del actual (idx_hist < idx)
        # Esto asegura que solo usemos datos históricos, no datos futuros
        if idx_hist >= idx:
            continue  # Saltar registros que se procesaron después o al mismo tiempo
        
        # Debe ser MODIFICACIÓN y del año anterior inmediato
        if (tipo_hist == 'MODIFICACIÓN' and 
            anio_hist is not None and 
            anio_hist == anio_anterior):
            valor_anterior = valor_hist
            break  # Tomar el primero que encuentre (ya está ordenado por año)
    
    # Si no hay año anterior de MODIFICACIÓN, retornar None (se convertirá a 'N/A')
    if valor_anterior is None:
        return None
    
    # Convertir valores a números
    valor_anterior_num = convertir_a_numero(valor_anterior)
    valor_actual_num = convertir_a_numero(valor_actual)
    
    # Validar que ambos valores sean numéricos y válidos
    if valor_anterior_num is None or valor_actual_num is None:
        return None
    
    # Validar que el valor anterior no sea 0 (evitar división por cero)
    if valor_anterior_num == 0:
        return None
    
    # Calcular crecimiento
    # Fórmula: ((valor_final - valor_inicial) / valor_inicial) * 100
    # donde:
    #   - valor_final = valor_actual_num (año actual, ej: 2023)
    #   - valor_inicial = valor_anterior_num (año anterior inmediato, ej: 2022)
    # El resultado se asigna al año final (2023) porque refleja el crecimiento
    crecimiento = ((valor_actual_num - valor_anterior_num) / valor_anterior_num) * 100
    
    return crecimiento


def convertir_valor_para_verificacion(valor):
    """
    Convierte un valor a número para verificación, tratando 'N/A' y None como 0.
    """
    if valor is None or valor == 'N/A' or (isinstance(valor, str) and valor.strip().upper() == 'N/A'):
        return 0.0
    
    return convertir_a_numero(valor) or 0.0


def verificar_alertas_fila(args):
    """
    Verifica alertas para una sola fila del DataFrame.
    Args: (idx, row_dict, declaraciones_anteriores_dict, ids_duplicados_set)
    Retorna: (idx, mensaje_error)
    """
    idx, row_dict, declaraciones_anteriores_dict, ids_duplicados_set = args
    
    alertas = []
    tipo_declaracion = row_dict.get('tipo')
    
    # 1. Verificar salario mínimo/máximo (no para CONCLUSIÓN)
    remuneracion = row_dict.get('remuneracionCargoPublico')
    anio = row_dict.get('anio')
    
    if remuneracion is not None and anio is not None and tipo_declaracion != 'CONCLUSIÓN':
        alerta_salario = verificar_alertas_salario(remuneracion, anio, tipo_declaracion)
        if alerta_salario:
            alertas.append(f"El ingreso del declarante {alerta_salario}")
    
    # 2. Verificar concordancia de sumas (tratando N/A como 0)
    remuneracion_val = convertir_valor_para_verificacion(row_dict.get('remuneracionCargoPublico'))
    otros_ingresos_total_val = convertir_valor_para_verificacion(row_dict.get('otrosIngresosTotal'))
    ingreso_neto_val = convertir_valor_para_verificacion(row_dict.get('ingresoNetoDeclarante'))
    ingreso_pareja_val = convertir_valor_para_verificacion(row_dict.get('ingresoParejaDependiente'))
    total_ingresos_val = convertir_valor_para_verificacion(row_dict.get('totalIngresosNetos'))
    
    # Verificar: remuneracionCargoPublico + otrosIngresosTotal = ingresoNetoDeclarante
    # Solo verificar si al menos uno de los valores no es 0 (para evitar falsos positivos)
    if (remuneracion_val != 0 or otros_ingresos_total_val != 0 or ingreso_neto_val != 0):
        suma_esperada = remuneracion_val + otros_ingresos_total_val
        # Tolerancia aumentada para diferencias de redondeo (hasta 2 unidades)
        if abs(suma_esperada - ingreso_neto_val) > 2.0:
            alertas.append("Los valores no son concordantes")
    
    # Verificar: ingresoNetoDeclarante + ingresoParejaDependiente = totalIngresosNetos
    # Solo verificar si al menos uno de los valores no es 0
    if (ingreso_neto_val != 0 or ingreso_pareja_val != 0 or total_ingresos_val != 0):
        suma_esperada = ingreso_neto_val + ingreso_pareja_val
        # Tolerancia aumentada para diferencias de redondeo (hasta 2 unidades)
        if abs(suma_esperada - total_ingresos_val) > 2.0:
            alertas.append("Los valores no son concordantes")
    
    # 3. Advertencia por más de 3 vehículos
    num_vehiculos = row_dict.get('vehiculo', 0)
    if isinstance(num_vehiculos, (int, float)) and num_vehiculos > 3:
        alertas.append("Se encuentra fuera del parametro de referencia")
    
    # 4. Verificar incremento de bienes inmuebles y vehículos (solo para MODIFICACIÓN)
    if row_dict.get('tipo') == 'MODIFICACIÓN':
        id_persona = row_dict.get('id_persona')
        anio_actual = row_dict.get('anio')
        
        if id_persona is not None and anio_actual is not None:
            # Buscar declaración MODIFICACIÓN del año anterior de la misma persona
            clave_busqueda = (id_persona, anio_actual - 1)
            declaracion_anterior = declaraciones_anteriores_dict.get(clave_busqueda)
            
            if declaracion_anterior is not None:
                
                # Verificar incremento de vehículos
                vehiculos_anterior = declaracion_anterior.get('vehiculo', 0)
                vehiculos_actual = row_dict.get('vehiculo', 0)
                if isinstance(vehiculos_anterior, (int, float)) and isinstance(vehiculos_actual, (int, float)):
                    incremento_vehiculos = vehiculos_actual - vehiculos_anterior
                    if incremento_vehiculos > 1:
                        alertas.append("El incremento se encuentra fuera del parametro de referencia")
                
                # Verificar incremento de bienes inmuebles
                inmuebles_anterior = declaracion_anterior.get('bienInmueble', 0)
                inmuebles_actual = row_dict.get('bienInmueble', 0)
                if isinstance(inmuebles_anterior, (int, float)) and isinstance(inmuebles_actual, (int, float)):
                    incremento_inmuebles = inmuebles_actual - inmuebles_anterior
                    if incremento_inmuebles > 1:
                        alertas.append("El incremento se encuentra fuera del parametro de referencia")
    
    # 5. Verificar ID repetido
    id_declaracion = row_dict.get('id')
    if id_declaracion is not None and id_declaracion in ids_duplicados_set:
        alertas.append("El id de la declaracion se repite")
    
    # Unir todas las alertas
    mensaje_error = '; '.join(alertas) if alertas else None
    
    return (idx, mensaje_error)


def verificar_alertas(df, num_workers=None):
    """
    Verifica y genera alertas para todas las declaraciones usando procesamiento paralelo.
    Retorna DataFrame con columna mensajeError actualizada.
    """
    print("    Verificando alertas (procesamiento paralelo)...")
    
    # Inicializar columna de mensajes de error
    df['mensajeError'] = None
    
    # Obtener año actual
    anio_actual = datetime.now().year
    
    # Pre-calcular IDs duplicados para eficiencia
    ids_duplicados = df[df.duplicated(subset=['id'], keep=False)]['id'].unique()
    ids_duplicados_set = set(ids_duplicados)
    
    # Pre-calcular declaraciones anteriores por (id_persona, anio) para acceso rápido
    declaraciones_anteriores_dict = {}
    df_modificacion = df[df['tipo'] == 'MODIFICACIÓN']
    for idx, row in df_modificacion.iterrows():
        id_persona = row.get('id_persona')
        anio = row.get('anio')
        if id_persona is not None and anio is not None:
            clave = (id_persona, anio)
            if clave not in declaraciones_anteriores_dict:
                declaraciones_anteriores_dict[clave] = row.to_dict()
    
    # Convertir DataFrame a diccionario para acceso rápido en paralelo
    df_dict = {idx: row.to_dict() for idx, row in df.iterrows()}
    
    # Determinar número de workers
    if num_workers is None:
        num_workers = min(os.cpu_count() or 1, 8)
    
    # Preparar argumentos para procesamiento paralelo
    args_list = [
        (idx, row_dict, declaraciones_anteriores_dict, ids_duplicados_set)
        for idx, row_dict in df_dict.items()
    ]
    
    # Procesar en paralelo con barra de progreso
    resultados_alertas = {}
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        resultados = list(tqdm(
            executor.map(verificar_alertas_fila, args_list),
            total=len(args_list),
            desc="    Verificando alertas",
            unit=" registros"
        ))
        
        # Guardar resultados
        for idx, mensaje_error in resultados:
            if mensaje_error:
                resultados_alertas[idx] = mensaje_error
    
    # Asignar mensajes de error al DataFrame
    for idx, mensaje_error in resultados_alertas.items():
        df.at[idx, 'mensajeError'] = mensaje_error
    
    # 6. Verificar registro actualizado (después de procesar todas las declaraciones)
    print("    Verificando registros actualizados...")
    personas_unicas = df['id_persona'].unique()
    
    for id_persona in tqdm(personas_unicas, desc="    Verificando actualizaciones", unit=" personas"):
        if pd.isna(id_persona):
            continue
        
        # Obtener todas las declaraciones de esta persona
        declaraciones_persona = df[df['id_persona'] == id_persona].copy()
        
        if len(declaraciones_persona) == 0:
            continue
        
        # Encontrar la declaración más reciente
        declaraciones_persona = declaraciones_persona.sort_values('anio', ascending=False)
        ultima_declaracion = declaraciones_persona.iloc[0]
        
        anio_ultima = ultima_declaracion.get('anio')
        tipo_ultima = ultima_declaracion.get('tipo')
        
        # Si la última declaración no es CONCLUSIÓN y es de un año anterior al actual
        if (anio_ultima is not None and tipo_ultima != 'CONCLUSIÓN' and 
            anio_ultima < anio_actual):
            # Marcar todas las declaraciones de esta persona
            indices_persona = declaraciones_persona.index
            for idx_persona in indices_persona:
                mensaje_actual = df.at[idx_persona, 'mensajeError']
                nuevo_mensaje = "No cuenta con un registro actualizado"
                if mensaje_actual:
                    df.at[idx_persona, 'mensajeError'] = f"{mensaje_actual}; {nuevo_mensaje}"
                else:
                    df.at[idx_persona, 'mensajeError'] = nuevo_mensaje
    
    return df


def obtener_declaraciones_con_errores(df):
    """
    Obtiene todas las declaraciones que tienen errores, incluyendo todas las
    declaraciones del mismo declarante si alguna tiene error.
    """
    # Encontrar IDs de personas con errores
    personas_con_errores = df[df['mensajeError'].notna() & (df['mensajeError'] != '')]['id_persona'].unique()
    
    # Obtener todas las declaraciones de esas personas
    df_errores = df[df['id_persona'].isin(personas_con_errores)].copy()
    
    return df_errores


def separar_errores_por_tipo(df_errores):
    """
    Separa los errores en dos categorías:
    1. Errores de vehículos: relacionados con vehículos
    2. Errores de ingresos: todos los demás errores (salario, concordancia, ID repetido, registro actualizado)
    """
    # Errores relacionados con vehículos
    errores_vehiculos = [
        "Se encuentra fuera del parametro de referencia",  # Más de 3 vehículos
        "El incremento se encuentra fuera del parametro de referencia"  # Incremento de vehículos/inmuebles
    ]
    
    # Errores relacionados con ingresos
    errores_ingresos = [
        "salario minimo",
        "salario maximo",
        "valores no son concordantes",
        "id de la declaracion se repite",
        "No cuenta con un registro actualizado"
    ]
    
    # Filtrar declaraciones que tienen errores de vehículos
    mask_vehiculos = df_errores['mensajeError'].str.contains(
        '|'.join(errores_vehiculos), case=False, na=False
    )
    df_errores_solo_vehiculos = df_errores[mask_vehiculos].copy()
    
    # Obtener IDs de personas con errores de vehículos
    personas_con_errores_vehiculos = df_errores_solo_vehiculos['id_persona'].unique()
    
    # Incluir todas las declaraciones de esas personas
    df_errores_vehiculos_completo = df_errores[
        df_errores['id_persona'].isin(personas_con_errores_vehiculos)
    ].copy()
    
    # Filtrar declaraciones que tienen errores de ingresos
    mask_ingresos = df_errores['mensajeError'].str.contains(
        '|'.join(errores_ingresos), case=False, na=False
    )
    df_errores_solo_ingresos = df_errores[mask_ingresos].copy()
    
    # Obtener IDs de personas con errores de ingresos
    personas_con_errores_ingresos = df_errores_solo_ingresos['id_persona'].unique()
    
    # Incluir todas las declaraciones de esas personas
    df_errores_ingresos_completo = df_errores[
        df_errores['id_persona'].isin(personas_con_errores_ingresos)
    ].copy()
    
    return df_errores_vehiculos_completo, df_errores_ingresos_completo


def guardar_en_sql(df, nombre_archivo, tabla='declaraciones'):
    """
    Guarda el DataFrame en un archivo SQLite.
    """
    conn = sqlite3.connect(nombre_archivo)
    
    # Convertir DataFrame a SQL
    df.to_sql(tabla, conn, if_exists='replace', index=False)
    
    conn.close()


def calcular_rangos_normales_crecimientos(df):
    """
    Calcula los rangos normales para los crecimientos usando One-Class SVM o Z-score.
    Retorna un diccionario con los rangos (percentil 5 y 95) para cada columna de crecimiento.
    """
    # Columnas de crecimiento
    columnas_crecimiento = [
        'Crecimiento',  # ingresoNetoDeclarante
        'remuneracionCargoPublico_crecimiento',
        'otrosIngresosTotal_crecimiento',
        'totalIngresosNetos_crecimiento'
    ]
    
    # Filtrar solo MODIFICACIÓN con crecimientos válidos
    df_mod = df[df['tipo'] == 'MODIFICACIÓN'].copy()
    
    if len(df_mod) == 0:
        return {}
    
    # Función para convertir valores a numérico
    def convertir_crecimiento(valor):
        """Convierte valores de crecimiento a float, manejando 'N/A' y None"""
        if pd.isna(valor) or valor is None or valor == 'N/A':
            return np.nan
        try:
            return float(valor)
        except (ValueError, TypeError):
            return np.nan
    
    # Preparar datos de crecimientos
    df_crecimientos = pd.DataFrame()
    for col in columnas_crecimiento:
        if col in df_mod.columns:
            df_crecimientos[col] = df_mod[col].apply(convertir_crecimiento)
    
    # Filtrar filas que tengan al menos un crecimiento válido
    df_crecimientos = df_crecimientos.dropna(how='all')
    
    if len(df_crecimientos) == 0:
        return {}
    
    # Eliminar filas con cualquier NaN (para análisis completo)
    df_crecimientos_completo = df_crecimientos.dropna()
    
    if len(df_crecimientos_completo) < 10:  # Mínimo de datos para análisis
        return {}
    
    rangos_normales = {}
    
    # Detectar anomalías usando One-Class SVM o Z-score
    if SKLEARN_AVAILABLE:
        try:
            # Estandarizar los datos
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(df_crecimientos_completo.values)
            
            # Crear y entrenar One-Class SVM
            clf_svm = OneClassSVM(kernel='rbf', nu=0.05, gamma='auto')
            clf_svm.fit(X_scaled)
            
            # Predecir si cada registro es anómalo
            y_pred = clf_svm.predict(X_scaled)
            y_pred_binary = np.where(y_pred == -1, 1, 0)  # 1 = outlier, 0 = normal
            
            # Filtrar solo datos normales
            df_normales = df_crecimientos_completo[y_pred_binary == 0].copy()
        except Exception as e:
            print(f"    ⚠️ Error con One-Class SVM: {e}. Usando método estadístico alternativo.")
            df_normales = df_crecimientos_completo.copy()
    else:
        # Método estadístico alternativo (Z-score)
        z_scores = np.abs((df_crecimientos_completo - df_crecimientos_completo.mean()) / df_crecimientos_completo.std())
        threshold = 3.0
        es_anomalia = (z_scores > threshold).any(axis=1) | (z_scores.sum(axis=1) > threshold * len(columnas_crecimiento))
        df_normales = df_crecimientos_completo[~es_anomalia].copy()
    
    if len(df_normales) == 0:
        # Si no hay datos normales, usar todos los datos
        df_normales = df_crecimientos_completo.copy()
    
    # Calcular percentiles para cada columna
    for col in columnas_crecimiento:
        if col in df_normales.columns:
            valores = df_normales[col].values
            if len(valores) > 0:
                p5 = np.percentile(valores, 5)
                p95 = np.percentile(valores, 95)
                rangos_normales[col] = {
                    'percentil_5': p5,
                    'percentil_95': p95
                }
    
    return rangos_normales


def verificar_crecimientos_fuera_rango(df, rangos_normales):
    """
    Verifica si los crecimientos están fuera del rango normal y agrega alertas.
    Modifica el DataFrame agregando alertas a la columna mensajeError.
    """
    if not rangos_normales:
        return df
    
    # Función para convertir valores a numérico
    def convertir_crecimiento(valor):
        if pd.isna(valor) or valor is None or valor == 'N/A':
            return None
        try:
            return float(valor)
        except (ValueError, TypeError):
            return None
    
    # Mapeo de nombres de columnas para mensajes
    nombres_columnas = {
        'Crecimiento': 'ingresoNetoDeclarante',
        'remuneracionCargoPublico_crecimiento': 'remuneracionCargoPublico',
        'otrosIngresosTotal_crecimiento': 'otrosIngresosTotal',
        'totalIngresosNetos_crecimiento': 'totalIngresosNetos'
    }
    
    # Verificar cada fila
    for idx, row in df.iterrows():
        alertas_crecimiento = []
        
        # Solo verificar para MODIFICACIÓN
        if row.get('tipo') != 'MODIFICACIÓN':
            continue
        
        # Verificar cada columna de crecimiento
        for col, rango in rangos_normales.items():
            if col in df.columns:
                valor_crecimiento = convertir_crecimiento(row.get(col))
                
                if valor_crecimiento is not None:
                    p5 = rango['percentil_5']
                    p95 = rango['percentil_95']
                    
                    # Verificar si está fuera del rango
                    if valor_crecimiento < p5 or valor_crecimiento > p95:
                        nombre_columna = nombres_columnas.get(col, col)
                        alertas_crecimiento.append(
                            f"El crecimiento de {nombre_columna} esta fuera del rango"
                        )
        
        # Agregar alertas a mensajeError
        if alertas_crecimiento:
            mensaje_actual = row.get('mensajeError')
            nuevo_mensaje = '; '.join(alertas_crecimiento)
            
            if mensaje_actual and pd.notna(mensaje_actual) and mensaje_actual != '':
                df.at[idx, 'mensajeError'] = f"{mensaje_actual}; {nuevo_mensaje}"
            else:
                df.at[idx, 'mensajeError'] = nuevo_mensaje
    
    return df


def obtener_errores_crecimiento(df):
    """
    Obtiene todas las declaraciones que tienen errores de crecimiento fuera del rango.
    Retorna un DataFrame con solo esas declaraciones.
    """
    # Buscar declaraciones con mensajes de error relacionados con crecimiento
    mask_crecimiento = df['mensajeError'].str.contains(
        'crecimiento.*fuera del rango', 
        case=False, 
        na=False
    )
    
    df_errores_crecimiento = df[mask_crecimiento].copy()
    
    return df_errores_crecimiento


def calcular_crecimientos(df, num_workers=None):
    """
    Calcula el crecimiento para ingresoNetoDeclarante, remuneracionCargoPublico,
    otrosIngresosTotal y totalIngresosNetos usando procesamiento paralelo.
    Solo calcula para MODIFICACIÓN.
    
    IMPORTANTE:
    - Ordena primero por id_persona y luego por anio para asegurar orden cronológico
    - Solo calcula crecimiento si existe año anterior inmediato de MODIFICACIÓN
    - El historial se construye en orden cronológico para cada persona
    """
    # Inicializar columnas de crecimiento
    df['Crecimiento'] = None
    df['remuneracionCargoPublico_crecimiento'] = None
    df['otrosIngresosTotal_crecimiento'] = None
    df['totalIngresosNetos_crecimiento'] = None
    
    # Filtrar solo MODIFICACIÓN para el cálculo
    df_modificacion = df[df['tipo'] == 'MODIFICACIÓN'].copy()
    
    if len(df_modificacion) == 0:
        return df
    
    # Guardar índices originales ANTES de ordenar (índices en el DataFrame completo)
    # Agregar una columna temporal con los índices originales
    df_modificacion['_idx_original'] = df_modificacion.index
    
    # CRÍTICO: Ordenar primero por id_persona y luego por anio
    # Esto asegura que los datos estén en orden cronológico por persona
    df_modificacion = df_modificacion.sort_values(['id_persona', 'anio']).reset_index(drop=True)
    
    # Construir mapeo de índices nuevos (después de ordenar) a índices originales del DataFrame completo
    # Los índices nuevos son 0, 1, 2, ... después de reset_index(drop=True)
    indice_mapping = {}  # nuevo_idx -> orig_idx (índice en df completo)
    for nuevo_idx, orig_idx in enumerate(df_modificacion['_idx_original']):
        indice_mapping[nuevo_idx] = orig_idx
    
    # Eliminar la columna temporal
    df_modificacion = df_modificacion.drop(columns=['_idx_original'])
    
    # Construir historial por persona y campo
    # El historial se construye en orden cronológico (ya está ordenado)
    historial_persona = {}
    campos = ['ingresoNetoDeclarante', 'remuneracionCargoPublico', 
              'otrosIngresosTotal', 'totalIngresosNetos']
    
    # Construir historial por persona y campo
    # El historial se construye en orden cronológico (ya está ordenado por id_persona y anio)
    for nuevo_idx, row in df_modificacion.iterrows():
        id_persona = row['id_persona']
        anio = row['anio']
        tipo = row['tipo']
        
        if id_persona not in historial_persona:
            historial_persona[id_persona] = {campo: [] for campo in campos}
        
        for campo in campos:
            valor = row.get(campo)
            # Guardar: (anio, tipo, valor, nuevo_idx)
            # nuevo_idx es la posición en el DataFrame ordenado (0, 1, 2, ...)
            # Se usa para asegurar que solo se busquen registros anteriores (idx_hist < idx)
            historial_persona[id_persona][campo].append((anio, tipo, valor, nuevo_idx))
    
    # El historial ya está ordenado por año porque iteramos sobre df_modificacion ordenado
    # Pero asegurémonos de que esté ordenado explícitamente por año y luego por índice
    for id_persona in historial_persona:
        for campo in campos:
            historial_persona[id_persona][campo].sort(key=lambda x: (x[0] if x[0] is not None else 0, x[3]))
    
    # Preparar argumentos para procesamiento paralelo
    if num_workers is None:
        num_workers = min(os.cpu_count() or 1, 8)
    
    # Calcular crecimiento para cada campo
    for campo in campos:
        args_list = []
        for nuevo_idx, row in df_modificacion.iterrows():
            args_list.append((
                nuevo_idx,
                row['id_persona'],
                row['anio'],
                row['tipo'],
                row.get(campo),
                campo,
                historial_persona
            ))
        
        # Procesar en paralelo
        crecimiento_values = []
        with ThreadPoolExecutor(max_workers=num_workers) as executor:
            resultados = list(tqdm(
                executor.map(calcular_crecimiento_campo_registro, args_list),
                total=len(args_list),
                desc=f"    Calculando crecimiento {campo}",
                unit=" registros"
            ))
            crecimiento_values = resultados
        
        # Asignar valores al DataFrame completo usando índices originales
        for nuevo_idx, crecimiento in enumerate(crecimiento_values):
            orig_idx = indice_mapping.get(nuevo_idx)
            if orig_idx is not None:
                if campo == 'ingresoNetoDeclarante':
                    df.at[orig_idx, 'Crecimiento'] = crecimiento
                else:
                    nombre_columna = f'{campo}_crecimiento'
                    df.at[orig_idx, nombre_columna] = crecimiento
    
    return df


def analizar_declaraciones(archivo_json, archivo_excel, num_workers=None):
    """
    Analiza el archivo JSON de declaraciones y genera un DataFrame con la información solicitada.
    
    Args:
        archivo_json: Ruta al archivo JSON de declaraciones
        archivo_excel: Ruta donde se guardará el archivo Excel
        num_workers: Número de workers para procesamiento paralelo (None = automático)
    """
    
    print("=" * 80)
    print("INICIANDO ANÁLISIS DE DECLARACIONES")
    print("=" * 80)
    
    # Leer el archivo JSON
    print(f"\n[1/5] Leyendo archivo JSON: {archivo_json}")
    with open(archivo_json, 'r', encoding='utf-8') as f:
        datos = json.load(f)
    
    total_declaraciones = len(datos)
    print(f"    Total de declaraciones encontradas: {total_declaraciones}")
    
    # Procesar declaraciones en paralelo
    print(f"\n[2/5] Procesando declaraciones (procesamiento paralelo)...")
    
    # Determinar número de workers
    if num_workers is None:
        num_workers = min(os.cpu_count() or 1, 8)  # Máximo 8 workers
    
    print(f"    Usando {num_workers} workers")
    
    # Procesar con ThreadPoolExecutor (mejor para I/O bound y acceso a diccionarios)
    registros = []
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        # Usar tqdm para mostrar progreso
        resultados = list(tqdm(
            executor.map(procesar_declaracion, datos),
            total=total_declaraciones,
            desc="    Procesando",
            unit=" declaraciones"
        ))
    
    # Filtrar resultados None
    registros = [r for r in resultados if r is not None]
    print(f"    Declaraciones procesadas exitosamente: {len(registros)}")
    
    # Asignar id_persona
    print(f"\n[3/5] Asignando identificadores de persona...")
    registros = asignar_id_persona(registros)
    num_personas = len(set(r['id_persona'] for r in registros))
    print(f"    Personas únicas identificadas: {num_personas}")
    
    # Crear DataFrame
    print(f"\n[4/5] Creando DataFrame...")
    df = pd.DataFrame(registros)
    
    # Calcular crecimientos con procesamiento paralelo (solo MODIFICACIÓN)
    print(f"    Calculando crecimientos (procesamiento paralelo, solo MODIFICACIÓN)...")
    df = calcular_crecimientos(df, num_workers=num_workers)
    
    # Reemplazar None con 'N/A' para mejor visualización
    df['Crecimiento'] = df['Crecimiento'].apply(
        lambda x: 'N/A' if pd.isna(x) or x is None else round(x, 2)
    )
    df['remuneracionCargoPublico_crecimiento'] = df['remuneracionCargoPublico_crecimiento'].apply(
        lambda x: 'N/A' if pd.isna(x) or x is None else round(x, 2)
    )
    df['otrosIngresosTotal_crecimiento'] = df['otrosIngresosTotal_crecimiento'].apply(
        lambda x: 'N/A' if pd.isna(x) or x is None else round(x, 2)
    )
    df['totalIngresosNetos_crecimiento'] = df['totalIngresosNetos_crecimiento'].apply(
        lambda x: 'N/A' if pd.isna(x) or x is None else round(x, 2)
    )
    
    # Verificar alertas con procesamiento paralelo
    df = verificar_alertas(df, num_workers=num_workers)
    
    # Calcular rangos normales de crecimientos y verificar si están fuera del rango
    print(f"\n[4.5/6] Calculando rangos normales de crecimientos...")
    rangos_normales = calcular_rangos_normales_crecimientos(df)
    
    if rangos_normales:
        print(f"    Rangos normales calculados para {len(rangos_normales)} columnas")
        for col, rango in rangos_normales.items():
            print(f"    {col}: [{rango['percentil_5']:.2f}%, {rango['percentil_95']:.2f}%]")
        
        print(f"    Verificando crecimientos fuera del rango...")
        df = verificar_crecimientos_fuera_rango(df, rangos_normales)
    else:
        print(f"    ⚠️ No se pudieron calcular rangos normales (datos insuficientes)")
    
    # Reordenar columnas según el orden especificado (con crecimientos al lado de monedas)
    columnas_orden = [
        'id', 'tipo', 'institucion', 'anio', 'mes', 'id_persona',
        'nombre', 'primerApellido', 'segundoApellido',
        'remuneracionCargoPublico', 'remuneracionCargoPublico_moneda', 'remuneracionCargoPublico_crecimiento',
        'otrosIngresosTotal', 'otrosIngresosTotal_moneda', 'otrosIngresosTotal_crecimiento',
        'actividadIndustrialComercialEmpresarial', 'actividadIndustrialComercialEmpresarial_moneda',
        'conteoActividadIndustrial', 'maxActividadIndustrial',
        'actividadFinanciera', 'actividadFinanciera_moneda',
        'conteoActividadFinanciera', 'maxActividadFinanciera',
        'serviciosProfesionales', 'serviciosProfesionales_moneda',
        'conteoServiciosProfesionales', 'maxServiciosProfesionales',
        'enajenacionBienes', 'enajenacionBienes_moneda',
        'conteoEnajenacionBienes', 'maxEnajenacionBienes',
        'otrosIngresos', 'otrosIngresos_moneda',
        'conteoOtrosIngresos', 'maxOtrosIngresos',
        'ingresoNetoDeclarante', 'ingresoNetoDeclarante_moneda', 'Crecimiento',
        'ingresoParejaDependiente',
        'totalIngresosNetos', 'totalIngresosNetos_moneda', 'totalIngresosNetos_crecimiento',
        'mensajeError',
        'vehiculo', 'bienInmueble',
        'areaAdscripcion', 'fechatomaposesion', 'nombreEntePublico', 'empleoCargoComision'
    ]
    
    # Asegurar que todas las columnas existan (agregar las que falten con None)
    for col in columnas_orden:
        if col not in df.columns:
            df[col] = None
    
    # Reordenar según el orden especificado
    columnas_existentes = [col for col in columnas_orden if col in df.columns]
    columnas_restantes = [col for col in df.columns if col not in columnas_orden]
    df = df[columnas_existentes + columnas_restantes]
    
    # Reemplazar None con 'N/A' en columnas que puedan ser None
    columnas_para_na = ['otrosIngresosTotal', 'enajenacionBienes', 'ingresoParejaDependiente']
    for col in columnas_para_na:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: 'N/A' if pd.isna(x) or x is None else x)
    
    # Guardar en Excel
    print(f"\n[5/6] Guardando resultados en Excel: {archivo_excel}")
    df.to_excel(archivo_excel, index=False, engine='openpyxl')
    
    # Guardar en SQL
    archivo_sql = archivo_excel.replace('.xlsx', '.db')
    print(f"[6/6] Guardando resultados en SQL: {archivo_sql}")
    guardar_en_sql(df, archivo_sql, tabla='declaraciones')
    
    # Obtener declaraciones con errores
    df_errores = obtener_declaraciones_con_errores(df)
    df_errores_vehiculos = pd.DataFrame()  # Inicializar
    df_errores_ingresos = pd.DataFrame()  # Inicializar
    df_errores_crecimiento = pd.DataFrame()  # Inicializar
    
    if len(df_errores) > 0:
        # Separar errores por tipo
        df_errores_vehiculos, df_errores_ingresos = separar_errores_por_tipo(df_errores)
        
        # Guardar errores de vehículos
        if len(df_errores_vehiculos) > 0:
            archivo_sql_alertas_vehiculos = archivo_excel.replace('.xlsx', '_alertas_vehiculos.db')
            print(f"    Guardando alertas de vehículos en SQL: {archivo_sql_alertas_vehiculos}")
            guardar_en_sql(df_errores_vehiculos, archivo_sql_alertas_vehiculos, tabla='alertas_vehiculos')
            print(f"    Total de declaraciones con alertas de vehículos: {len(df_errores_vehiculos)}")
        
        # Guardar errores de ingresos
        if len(df_errores_ingresos) > 0:
            archivo_sql_alertas_ingresos = archivo_excel.replace('.xlsx', '_alertas_ingresos.db')
            print(f"    Guardando alertas de ingresos en SQL: {archivo_sql_alertas_ingresos}")
            guardar_en_sql(df_errores_ingresos, archivo_sql_alertas_ingresos, tabla='alertas_ingresos')
            print(f"    Total de declaraciones con alertas de ingresos: {len(df_errores_ingresos)}")
        
        # Guardar todas las alertas (para compatibilidad)
        archivo_sql_alertas = archivo_excel.replace('.xlsx', '_alertas.db')
        print(f"    Guardando todas las alertas en SQL: {archivo_sql_alertas}")
        guardar_en_sql(df_errores, archivo_sql_alertas, tabla='alertas')
        print(f"    Total de declaraciones con alertas: {len(df_errores)}")
    
    # Obtener y guardar errores de crecimiento fuera del rango
    df_errores_crecimiento = obtener_errores_crecimiento(df)
    if len(df_errores_crecimiento) > 0:
        archivo_sql_alertas_crecimiento = archivo_excel.replace('.xlsx', '_alertas_crecimiento.db')
        print(f"\n    Guardando alertas de crecimiento fuera del rango en SQL: {archivo_sql_alertas_crecimiento}")
        guardar_en_sql(df_errores_crecimiento, archivo_sql_alertas_crecimiento, tabla='alertas_crecimiento')
        print(f"    Total de declaraciones con crecimiento fuera del rango: {len(df_errores_crecimiento)}")
    
    print("\n" + "=" * 80)
    print("ANÁLISIS COMPLETADO EXITOSAMENTE")
    print("=" * 80)
    print(f"✓ Total de declaraciones procesadas: {len(df)}")
    print(f"✓ Total de personas únicas: {num_personas}")
    print(f"✓ Archivo Excel guardado en: {archivo_excel}")
    print(f"✓ Archivo SQL guardado en: {archivo_sql}")
    if len(df_errores) > 0:
        print(f"✓ Archivo SQL de alertas guardado en: {archivo_sql_alertas}")
        if len(df_errores_vehiculos) > 0:
            print(f"✓ Archivo SQL de alertas de vehículos guardado en: {archivo_sql_alertas_vehiculos}")
        if len(df_errores_ingresos) > 0:
            print(f"✓ Archivo SQL de alertas de ingresos guardado en: {archivo_sql_alertas_ingresos}")
    if len(df_errores_crecimiento) > 0:
        print(f"✓ Archivo SQL de alertas de crecimiento guardado en: {archivo_sql_alertas_crecimiento}")
    print("=" * 80)
    
    return df


if __name__ == "__main__":
    # Ejecutar análisis
    archivo_json = 'declaraciones\AGUASCALIENTEScompleto.json'
    archivo_excel = 'analisis_declaraciones.xlsx'
    
    try:
        df = analizar_declaraciones(archivo_json, archivo_excel)
        
        # Mostrar resumen
        print("\n\nPRIMERAS FILAS DEL DATAFRAME:")
        print(df.head(10))
        print("\n\nINFORMACIÓN DEL DATAFRAME:")
        print(df.info())
        print("\n\nCOLUMNAS DEL DATAFRAME:")
        print(df.columns.tolist())
        
    except FileNotFoundError:
        print(f"\nERROR: No se encontró el archivo '{archivo_json}'")
        print("Por favor, asegúrate de que el archivo existe en el directorio actual.")
    except Exception as e:
        print(f"\nERROR durante el procesamiento: {e}")
        import traceback
        traceback.print_exc()

