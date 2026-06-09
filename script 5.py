# Este script clasifica el genero de los registros en un Excel:
# 1. Revisa los nombres registrados en la columna 'nombres'
# 2. Intenta identificar el genero usando el primer nombre
# 3. Si no puede reconocerlo, mantiene el valor original de la columna 'sexo'
# 4. Guarda el resultado en un nuevo archivo Excel

import pandas as pd
import gender_guesser.detector as gender
import unicodedata

# Archivos de entrada y salida
archivo_entrada = r"D:\INSO SERVICIO\2026-enero-marzo\registros_2026_enero_marzo_v2.xlsx"
archivo_salida  = r"D:\INSO SERVICIO\2026-enero-marzo\registros_2026_enero_marzo_v3.xlsx"

# Columnas a utilizar
columna_nombres = "nombres"
columna_sexo = "sexo"

# Cargar archivo Excel
df = pd.read_excel(archivo_entrada)

# Crear detector de genero
detector = gender.Detector(case_sensitive=False)

# Limpiar texto del nombre
def limpiar_nombre(texto):
    if pd.isna(texto):
        return ""
    texto = str(texto).strip()
    texto = ''.join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )
    texto = ''.join(c for c in texto if c.isalpha() or c == " ")
    return texto.capitalize()

# Clasificar genero usando el primer nombre
def obtener_genero(nombre, sexo_actual):
    nombre = limpiar_nombre(nombre)
    sexo_actual = str(sexo_actual).strip().upper()

    if not nombre:
        return sexo_actual

    primer_nombre = nombre.split()[0]
    genero = detector.get_gender(primer_nombre)

    if genero in ["female", "mostly_female"]:
        return "FEMENINO"
    elif genero in ["male", "mostly_male"]:
        return "MASCULINO"
    else:
        return sexo_actual

# Aplicar clasificacion
df["GENERO"] = df.apply(
    lambda fila: obtener_genero(fila[columna_nombres], fila[columna_sexo]),
    axis=1
)

# Guardar resultado final
df.to_excel(archivo_salida, index=False)

print("Listo. Archivo creado en:", archivo_salida)
