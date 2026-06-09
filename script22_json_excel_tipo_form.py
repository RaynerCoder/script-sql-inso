import pandas as pd
import json
import os

# ------------------------------
# 1️⃣ Configuración
# ------------------------------
#archivo_entrada = r"D:\INSO SERVICIO\2026-enero-marzo\registros_2026_bd_data.xlsx"
#carpeta_salida = r"D:\INSO SERVICIO\2026-enero-marzo\TIPOS FORMULARIOS"

archivo_entrada = r"D:\INSO SERVICIO 3\2_UTMT_MINISTERIO_2020_2026\2026\registros_2026_v2.xlsx"
carpeta_salida = r"D:\INSO SERVICIO 3\2_UTMT_MINISTERIO_2020_2026\2026\TIPOS FORMULARIOS"

os.makedirs(carpeta_salida, exist_ok=True)

# ------------------------------
# 2️⃣ Leer Excel y parsear JSON
# ------------------------------
df = pd.read_excel(archivo_entrada)
df.columns = df.columns.str.strip()

if 'data' not in df.columns:
    raise ValueError("No se encontró la columna 'data' en el Excel.")

if 'codigo_tipo_formulario' not in df.columns:
    raise ValueError("No se encontró la columna 'codigo_tipo_formulario' en el Excel.")

def parsear_json(valor):
    """Parsea JSON y devuelve el objeto + estado de desglose"""
    if pd.isna(valor) or str(valor).strip() == "":
        return {}, "VACÍO"

    valor_str = str(valor).replace('\0', '').replace('\n', '').replace('\r', '').strip()

    try:
        parsed = json.loads(valor_str)
        return parsed, "OK"
    except json.JSONDecodeError:
        return {}, "ERROR_JSON"

resultados = df["data"].apply(parsear_json)
df["data_parsed"] = resultados.apply(lambda x: x[0])
df["estado_desglose"] = resultados.apply(lambda x: x[1])

# ------------------------------
# 3️⃣ Detectar arrays dentro del JSON
# ------------------------------
def detectar_arrays(json_obj):
    if isinstance(json_obj, dict):
        return [k for k, v in json_obj.items() if isinstance(v, list)]
    return []

# ------------------------------
# 4️⃣ Columnas base según TU nuevo archivo
# ------------------------------
COLUMNAS_PRINCIPAL = [
    'id_paciente',
    'nro_historia_clinica',
    'ci_pasaporte',
    'nombre',
    'ap_paterno',
    'ap_materno',
    'fecha_nacimiento',
    'id_examen',
    'id_paciente_examen',
    'id_tipo_examen',
    'tipo_examen',
    'fecha_registro_examen',
    'fecha_eliminacion_examen',
    'id_formulario',
    'codigo_tipo_formulario',
    'nombre_tipo_formulario',
    'informacion_adicional',
    'titulo',
    'fecha_registro_formulario',
    'fecha_eliminacion_formulario',
    'empresa',
    'gestion',
    'estado_desglose'
]

def preparar_hoja_principal(df_subset):
    """Normaliza campos simples del JSON y devuelve hoja principal"""
    df_json = pd.json_normalize(df_subset['data_parsed']).reset_index(drop=True)

    for c in COLUMNAS_PRINCIPAL:
        if c not in df_subset.columns:
            df_subset[c] = pd.NA

    df_principal = pd.concat([
        df_subset[COLUMNAS_PRINCIPAL].reset_index(drop=True),
        df_json.reset_index(drop=True)
    ], axis=1)

    return df_principal

# ------------------------------
# 5️⃣ Expandir arrays en hojas secundarias
# ------------------------------
def expandir_y_guardar_arrays(df_tipo, nombre_formulario, writer):
    all_arrays = set()
    for parsed in df_tipo['data_parsed']:
        all_arrays.update(detectar_arrays(parsed))

    hojas_creadas = []

    for array_name in sorted(all_arrays):
        try:
            registros_con_array = []

            for _, r in df_tipo.iterrows():
                parsed = r['data_parsed']
                if isinstance(parsed, dict) and array_name in parsed:
                    meta = {col: r.get(col) for col in COLUMNAS_PRINCIPAL}
                    registro = {"meta": meta, **parsed}
                    registros_con_array.append(registro)

            if registros_con_array:
                df_array = pd.json_normalize(
                    registros_con_array,
                    record_path=[array_name],
                    meta=[["meta", col] for col in COLUMNAS_PRINCIPAL],
                    errors="ignore"
                )

                df_array.columns = [
                    c.replace("meta.", "") if isinstance(c, str) and c.startswith("meta.") else c
                    for c in df_array.columns
                ]

                sheet_name = str(array_name)[:31].replace("/", "_").replace("\\", "_").replace("?", "_")
                df_array.to_excel(writer, sheet_name=sheet_name, index=False)
                hojas_creadas.append(sheet_name)

        except Exception as e:
            print(f"⚠️ Error expandiendo array '{array_name}' en formulario {nombre_formulario}: {e}")

    return hojas_creadas

# ------------------------------
# 6️⃣ Generar Excel por tipo de formulario
# ------------------------------
tipos_formulario = df['codigo_tipo_formulario'].dropna().unique()

for t in tipos_formulario:
    df_tipo = df[df['codigo_tipo_formulario'] == t].copy()
    nombre_formulario = str(t).strip() or "SIN_CODIGO"

    # limpiar nombre de archivo
    nombre_archivo = (
        nombre_formulario.replace("/", "_")
        .replace("\\", "_")
        .replace(":", "_")
        .replace("*", "_")
        .replace("?", "_")
        .replace('"', "_")
        .replace("<", "_")
        .replace(">", "_")
        .replace("|", "_")
    )

    archivo_salida = os.path.join(carpeta_salida, f"formulario_{nombre_archivo}.xlsx")

    with pd.ExcelWriter(archivo_salida, engine='xlsxwriter') as writer:
        df_principal = preparar_hoja_principal(df_tipo)
        df_principal.to_excel(writer, sheet_name='principal', index=False)
        hojas_creadas = expandir_y_guardar_arrays(df_tipo, nombre_formulario, writer)

    print(f"🟢 Generado: {archivo_salida} | hojas arrays: {', '.join(hojas_creadas) if hojas_creadas else 'ninguna'}")

# ------------------------------
# 7️⃣ Archivo para formularios sin tipo
# ------------------------------
df_sin_tipo = df[df['codigo_tipo_formulario'].isna()].copy()

if not df_sin_tipo.empty:
    archivo_salida = os.path.join(carpeta_salida, "sin_tipo_formulario.xlsx")

    with pd.ExcelWriter(archivo_salida, engine='xlsxwriter') as writer:
        df_principal = preparar_hoja_principal(df_sin_tipo)
        df_principal.to_excel(writer, sheet_name='principal', index=False)
        hojas_creadas = expandir_y_guardar_arrays(df_sin_tipo, "SIN_TIPO", writer)

    print(f"🟡 Generado: {archivo_salida} | hojas arrays: {', '.join(hojas_creadas) if hojas_creadas else 'ninguna'}")

print(f"✅ Archivos generados correctamente en: {carpeta_salida}")