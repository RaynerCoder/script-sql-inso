# Este script limpia el campo 'nombres' en un Excel:
# 1. Revisa el campo 'nombres'
# 2. Si el nombre tiene mas de tres palabras, elimina los apellidos paterno y materno si aparecen en el nombre
# 3. Crea una nueva columna 'nombre_limpio'
# 4. Guarda el resultado en un nuevo archivo Excel

import pandas as pd

# Archivos de entrada y salida
archivo_entrada = r"D:\INSO SERVICIO\2021\registros_2021_v2.xlsx"
archivo_salida  = r"D:\INSO SERVICIO\2021\registros_2021_v3.xlsx"

# Cargar archivo Excel
df = pd.read_excel(archivo_entrada)

# Limpiar el campo 'nombres'
def limpiar_nombre(fila):
    nombre_completo = str(fila["nombres"])
    apellido_paterno = str(fila["apellido_paterno"])
    apellido_materno = str(fila["apellido_materno"])
    cantidad_palabras = fila["cantidad_palabras_nombres"]

    # Aplicar limpieza solo si el nombre tiene mas de tres palabras
    if cantidad_palabras >= 3:
        palabras = nombre_completo.split()
        palabras_filtradas = [
            p for p in palabras
            if p.lower() not in [apellido_paterno.lower(), apellido_materno.lower()]
        ]
        return " ".join(palabras_filtradas)
    else:
        return nombre_completo

# Crear la columna 'nombre_limpio'
df["nombre_limpio"] = df.apply(limpiar_nombre, axis=1)

# Guardar archivo final
df.to_excel(archivo_salida, index=False)

print("Listo. Archivo creado en:", archivo_salida)
