


# =====================================================
# OBJETIVO DEL SCRIPT
#
# Separar diagnósticos escritos juntos en una celda.
# Soporta separadores como viñetas, punto y coma,
# coma, numeración 1), 1. y guiones con espacios.
# No rompe decimales como IMC 25,1 ni textos como L4-L5.
#
# =====================================================

import pandas as pd
import os
import re

# 1. Carpeta donde está el Excel
carpeta = r"D:\INSO SERVICIO 3\2_UTMT_MINISTERIO_2020_2026\UNION DE PACIENTES+DIAGNOSTICO"

# 2. Archivo de entrada
archivo_entrada = os.path.join(
    carpeta,
    "registros_2020_2026_v5.xlsx"
)

# 3. Archivo de salida
archivo_salida = os.path.join(
    carpeta,
    "registros_2020_2026_v6.xlsx"
)

#columna_diagnostico = "enfermedad_comun"
columna_diagnostico = "enfermedad_profesional"

df = pd.read_excel(archivo_entrada)
df.columns = df.columns.str.strip()

if columna_diagnostico not in df.columns:
    raise ValueError(f"No existe la columna: {columna_diagnostico}")

# 5. Función para separar diagnósticos
def separar_diagnosticos(texto):

    # 1. Mantener vacíos
    if pd.isna(texto):
        return [pd.NA]

    texto = str(texto).strip()

    if texto == "":
        return [pd.NA]

    # 2. Normalizar espacios
    texto = re.sub(r"[\r\n\t]+", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()

    # 3. Proteger contenido entre paréntesis
    parentesis = {}

    def proteger_parentesis(match):
        clave = f"###PAREN{len(parentesis)}###"
        parentesis[clave] = match.group(0)
        return clave

    texto = re.sub(r"\([^)]*\)", proteger_parentesis, texto)

    # 4. Proteger casos médicos que NO deben cortarse
    protecciones = {
        "L4-L5": "L4###GUION###L5",
        "L5-S1": "L5###GUION###S1",
        "L3-L4": "L3###GUION###L4",
        "L1-L2": "L1###GUION###L2",
        "I/IV": "I###BARRA###IV",
        "II/IV": "II###BARRA###IV",
        "III/IV": "III###BARRA###IV",
        "CEAP-1": "CEAP###GUION###1",
        "CEAP-2": "CEAP###GUION###2",
        "CEAP-3": "CEAP###GUION###3",
        "CEAP-4": "CEAP###GUION###4",
        "COVID-19": "COVID###GUION###19",
        "POST-COVID": "POST###GUION###COVID",
        "L2-L3": "L2###GUION###L3",
        "HER2-": "HER2###GUION###",
        "HOEHN-YAHR": "HOEHN###GUION###YAHR",
        "B-LIKE": "B###GUION###LIKE",
    }

    for original, protegido in protecciones.items():
        texto = texto.replace(original, protegido)

    # 5. Proteger decimales
    texto = re.sub(r"(\d),(\d)", r"\1###COMA###\2", texto)
    texto = re.sub(r"(\d)\.(\d)", r"\1###PUNTO###\2", texto)

    # 6. Separar diagnósticos
    
    partes = re.split(
        r"\s*(?:"
        r"•|"
        r";|"
        r"\||"
        r"/|"
        r",|"
        r"[‐-‒–—−-]|"
        r"\.\s+(?=[A-ZÁÉÍÓÚÑ])|"
        r"\.$"
        r")\s*",
        texto
    )

    # 7. Limpiar y restaurar valores protegidos
    resultado = []

    for p in partes:
        p = p.strip()

        if p == "":
            continue

        p = p.replace("###COMA###", ",")
        p = p.replace("###PUNTO###", ".")
        p = p.replace("###GUION###", "-")
        p = p.replace("###BARRA###", "/")

        for clave, valor in parentesis.items():
            p = p.replace(clave, valor)

        resultado.append(p.strip())

    return resultado if resultado else [pd.NA]


df[columna_diagnostico] = df[columna_diagnostico].apply(separar_diagnosticos)

df = df.explode(columna_diagnostico)

df.to_excel(archivo_salida, index=False)

print("Archivo generado:")
print(archivo_salida)
print("Registros finales:", len(df))
