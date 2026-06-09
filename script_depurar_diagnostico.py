import pandas as pd
import os

# ==============================
# RUTAS
# ==============================

carpeta = r"D:\INSO SERVICIO 3\2_UTMT_MINISTERIO_2020_2026\2021\2_TIPOS FORMULARIOS"

archivo_entrada = os.path.join(
    carpeta,
    "formulario_MED_2021_diagnostico.xlsx"
)

archivo_salida = os.path.join(
    carpeta,
    "formulario_MED_2021_diagnostico_v2.xlsx"
)

# ==============================
# COLUMNAS A CONSERVAR
# ==============================

columnas_mantener = [
    "id_paciente",
    "nro_historia_clinica",
    "nombre",
    "ap_paterno",
    "ap_materno",
    "fecha_registro_examen",

    "enfermedad_profesional",
    "enfermedad_profesional_cie",
    "cie_profesional",

    "enfermedad_comun",
    "enfermedad_comun_cie",
    "cie_comun",
]

# ==============================
# LEER EXCEL
# ==============================

df = pd.read_excel(archivo_entrada)
df.columns = df.columns.str.strip()

# ==============================
# VALIDAR COLUMNAS
# ==============================

for col in columnas_mantener:
    if col not in df.columns:
        raise ValueError(f"No existe la columna: {col}")

# ==============================
# CONSERVAR SOLO COLUMNAS
# ==============================

df = df[columnas_mantener].copy()

# ==============================
# GUARDAR
# ==============================

df.to_excel(
    archivo_salida,
    index=False
)

print("======================================")
print("PROCESO TERMINADO")
print("Registros:", len(df))
print("Archivo generado:")
print(archivo_salida)
print("======================================")