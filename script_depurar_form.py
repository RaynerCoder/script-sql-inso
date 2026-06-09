import pandas as pd

archivo_entrada = r"D:\INSO SERVICIO 3\2_UTMT_MINISTERIO_2020_2026\2026\registros_2026_v1.xlsx"
archivo_salida_limpio = r"D:\INSO SERVICIO 3\2_UTMT_MINISTERIO_2020_2026\2026\registros_2026_v2.xlsx"
archivo_salida_eliminados = r"D:\INSO SERVICIO 3\2_UTMT_MINISTERIO_2020_2026\2026\registros_2026_v1_eliminados.xlsx"

df = pd.read_excel(archivo_entrada)
df.columns = df.columns.str.strip()

columnas_originales = df.columns.tolist()

df["fecha_registro_examen"] = pd.to_datetime(
    df["fecha_registro_examen"],
    errors="coerce"
)

df["fecha_eliminacion_examen"] = pd.to_datetime(
    df["fecha_eliminacion_examen"],
    errors="coerce"
)

df["fecha_examen_dia"] = df["fecha_registro_examen"].dt.date

# Prioridad:
# 0 = examen válido, sin fecha de eliminación
# 1 = examen eliminado
df["prioridad"] = df["fecha_eliminacion_examen"].notna().astype(int)

df = df.sort_values(
    by=[
        "nro_historia_clinica",
        "fecha_examen_dia",
        "codigo_tipo_formulario",
        "prioridad",
        "id_formulario"
    ],
    ascending=[True, True, True, True, False]
)

df["se_conserva"] = ~df.duplicated(
    subset=[
        "nro_historia_clinica",
        "fecha_examen_dia",
        "codigo_tipo_formulario"
    ],
    keep="first"
)

df_limpio = df[df["se_conserva"]].copy()
df_eliminados = df[~df["se_conserva"]].copy()

df_limpio = df_limpio[columnas_originales]
df_eliminados = df_eliminados[columnas_originales]

df_limpio.to_excel(archivo_salida_limpio, index=False)
df_eliminados.to_excel(archivo_salida_eliminados, index=False)

print("Registros originales:", len(df))
print("Registros conservados:", len(df_limpio))
print("Registros eliminados:", len(df_eliminados))