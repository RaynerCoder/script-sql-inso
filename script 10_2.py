# =====================================================
# OBJETIVO DEL SCRIPT
#
# ESTE SCRIPT PERMITE:
#
# ✔ MANTENER TODAS LAS FILAS Y COLUMNAS
#   DEL ARCHIVO BASE.
#
# ✔ AGREGAR TODAS LAS COLUMNAS DEL
#   ARCHIVO CONSULTA CUANDO EXISTE
#   COINCIDENCIA ENTRE:
#
#     - nro_historia_clinica
#     - fecha_registro_examen
#
# ✔ NORMALIZAR LAS FECHAS PARA EVITAR
#   PROBLEMAS ENTRE FECHA Y FECHA+HORA.
#
# ✔ PRIORIZAR REGISTROS DE LA EMPRESA
#   COLQUIRI CUANDO EXISTEN VARIAS
#   COINCIDENCIAS PARA EL MISMO PACIENTE
#   Y LA MISMA FECHA DE EXAMEN.
#
# ✔ ELIMINAR DUPLICADOS MANTENIENDO
#   EL PRIMER REGISTRO DESPUÉS DEL
#   ORDENAMIENTO.
#
# ✔ REALIZAR UN LEFT JOIN:
#
#     BASE ← CONSULTA
#
# ✔ SI NO EXISTE COINCIDENCIA:
#
#     EL REGISTRO DEL BASE
#     SE CONSERVA IGUAL.
#
# ✔ UTIL PARA:
#
#     - CRUCE DE EXÁMENES MÉDICOS
#     - FORMULARIOS JSON
#     - HISTORIAL AUDIOLOGICO
#     - ANALISIS UTMT
#     - COMPLETAR INFORMACIÓN
#
# =====================================================

import pandas as pd

# =====================================================
# RUTAS
# =====================================================

ruta_base = r"D:\INSO SERVICIO 3\1_UTMT_ANALISIS DE DATOS\SM-2556-INSO\registros_2023_sep_oct_v6.xlsx"
ruta_consulta = r"D:\INSO SERVICIO 3\1_UTMT_ANALISIS DE DATOS\SM-2556-INSO\form_aud_historial_audiologico.xlsx"
salida = r"D:\INSO SERVICIO 3\1_UTMT_ANALISIS DE DATOS\SM-2556-INSO\registros_2023_sep_oct_v7_1.xlsx"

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
# CLAVES + TODAS LAS COLUMNAS DE CONSULTA
# =====================================================

consulta = consulta[
    columnas_clave + columnas_consulta
].copy()

# =====================================================
# PRIORIZAR REGISTROS DE EMPRESA COLQUIRI
#
# SI EXISTEN VARIAS COINCIDENCIAS PARA:
#
# nro_historia_clinica
# +
# fecha_registro_examen
#
# SE MANTENDRÁ PRIMERO EL REGISTRO
# DONDE LA EMPRESA SEA COLQUIRI
# =====================================================

# Cambia "nombre_empresa" por "empresa" si tu columna se llama así
columna_empresa = "EMPRESA MINERA COLQUIRI"

if columna_empresa not in consulta.columns:
    columna_empresa = "empresa"

if columna_empresa in consulta.columns:

    consulta["prioridad_colquiri"] = (
        consulta[columna_empresa]
        .astype(str)
        .str.upper()
        .str.contains("COLQUIRI", na=False)
    )

    consulta = consulta.sort_values(
        by=[
            "nro_historia_clinica",
            "fecha_registro_examen",
            "prioridad_colquiri"
        ],
        ascending=[True, True, False]
    )

else:
    print("ADVERTENCIA: No se encontró columna de empresa para priorizar COLQUIRI.")
    consulta["prioridad_colquiri"] = False

# =====================================================
# ELIMINAR DUPLICADOS
#
# keep="first"
#
# MANTIENE LA PRIMERA FILA DESPUÉS DEL ORDENAMIENTO.
# COMO COLQUIRI QUEDÓ PRIMERO, PRIORIZA COLQUIRI.
#
# SI QUIERES MANTENER TODAS LAS COINCIDENCIAS,
# COMENTA ESTE BLOQUE COMPLETO.
# =====================================================

consulta = consulta.drop_duplicates(
    subset=columnas_clave,
    keep="first"
)

# =====================================================
# ELIMINAR COLUMNA AUXILIAR
# =====================================================

consulta = consulta.drop(
    columns=["prioridad_colquiri"],
    errors="ignore"
)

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