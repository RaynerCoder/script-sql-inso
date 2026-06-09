# =====================================================
#
# ESTE SCRIPT:
#
# ✔ MANTIENE TODAS LAS FILAS Y COLUMNAS
#   DEL ARCHIVO BASE.
#
# ✔ AGREGA TODAS LAS COLUMNAS DEL
#   ARCHIVO CONSULTA CUANDO EXISTE
#   COINCIDENCIA ENTRE:
#
#     - nro_historia_clinica
#     - fecha_registro_examen
#
# ✔ NORMALIZA LAS FECHAS PARA EVITAR
#   PROBLEMAS ENTRE FECHA Y FECHA+HORA.
#
# ✔ REALIZA UN LEFT JOIN:
#
#     BASE ← CONSULTA
#
# ✔ SI NO EXISTE COINCIDENCIA:
#
#     EL REGISTRO DEL BASE
#     SE MANTIENE IGUAL.
#
# ✔ OPCIONALMENTE:
#
#     PUEDE ELIMINAR DUPLICADOS
#     DE CONSULTA PARA EVITAR
#     MULTIPLICAR FILAS.
#
# ✔ SI SE COMENTA EL BLOQUE
#   drop_duplicates():
#
#     SE MANTENDRÁN TODAS LAS
#     COINCIDENCIAS ENCONTRADAS.
#
# EJEMPLO DE USO:
#
# - COMPLETAR DATOS DE PACIENTES
# - AGREGAR JSON DESGLOSADOS
# - UNIR RESULTADOS DE FORMULARIOS
# - CRUZAR EXÁMENES MÉDICOS
# - ANÁLISIS UTMT / AUDIOLOGÍA
#
# =====================================================

# copiamos todas las columnas del archivo bases, manteniendo duplicados por eso esta comentado
import pandas as pd
import os

# =====================================================
# RUTAS
# =====================================================


carpeta = r"D:\INSO SERVICIO 3\2_UTMT_MINISTERIO_2020_2026\2026\3_PACIENTES+OCUPACION+RIESGOS+ENFERMEDAD_PROFESIONAL"

ruta_base = os.path.join(
    carpeta,
    "registros_2026.xlsx"
)

ruta_consulta = os.path.join(
    carpeta,
    "formulario_MED_2026_historial_ocupacional_v2.xlsx"
)

salida = os.path.join(
    carpeta,
    "registros_2026_v1.xlsx"
)

# =====================================================
# COLUMNAS CLAVE PARA RELACIONAR
# =====================================================

columnas_clave = [
    "nro_historia_clinica",
    "fecha_registro_examen"
]

# =====================================================
# LEER ARCHIVOS
# =====================================================

base = pd.read_excel(ruta_base)
consulta = pd.read_excel(ruta_consulta)

# =====================================================
# LIMPIAR NOMBRES DE COLUMNAS
# =====================================================

base.columns = base.columns.str.strip()
consulta.columns = consulta.columns.str.strip()

# =====================================================
# VALIDAR COLUMNAS CLAVE
# =====================================================

for col in columnas_clave:

    if col not in base.columns:
        raise ValueError(
            f"La columna clave '{col}' no existe en el archivo BASE."
        )

    if col not in consulta.columns:
        raise ValueError(
            f"La columna clave '{col}' no existe en el archivo CONSULTA."
        )

# =====================================================
# NORMALIZAR FECHAS
# SOLO FECHA SIN HORA
# =====================================================

base["fecha_registro_examen"] = pd.to_datetime(
    base["fecha_registro_examen"],
    errors="coerce"
).dt.date

consulta["fecha_registro_examen"] = pd.to_datetime(
    consulta["fecha_registro_examen"],
    errors="coerce"
).dt.date

# =====================================================
# COPIAR TODAS LAS COLUMNAS DE CONSULTA
# EXCEPTO LAS CLAVES
# =====================================================

columnas_consulta = [

    col for col in consulta.columns

    if col not in columnas_clave
]

# =====================================================
# DEJAR SOLO:
# CLAVES + TODAS LAS COLUMNAS
# =====================================================

consulta = consulta[
    columnas_clave + columnas_consulta
].copy()

# =====================================================
# OPCIONAL:
# ELIMINAR DUPLICADOS
#
# SI TIENES VARIOS FORMULARIOS
# EL MISMO DIA:
#
# MED
# FIS
# LAB
#
# SOLO MANTENDRÁ EL PRIMERO
#
# SI QUIERES MANTENER TODOS
# COMENTA ESTA LINEA
# =====================================================

"""
consulta = consulta.drop_duplicates(
    subset=columnas_clave,
    keep="first"
)
"""

# =====================================================
# MERGE
#
# how="left"
#
# MANTIENE TODO EL ARCHIVO BASE
# Y AGREGA LAS COLUMNAS DE CONSULTA
# CUANDO COINCIDE:
#
# nro_historia_clinica
# +
# fecha_registro_examen
# =====================================================

base_actualizada = pd.merge(
    base,
    consulta,
    on=columnas_clave,
    how="left",
    suffixes=("", "_consulta")
)

# =====================================================
# GUARDAR RESULTADO
# =====================================================

base_actualizada.to_excel(
    salida,
    index=False
)

# =====================================================
# FINAL
# =====================================================

print("===================================")
print("ARCHIVO GENERADO CORRECTAMENTE")
print("===================================")
print(salida)