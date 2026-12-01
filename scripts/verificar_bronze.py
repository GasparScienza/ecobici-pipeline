"""Chequeos de la capa Bronze (se corre aparte, no forma parte del pipeline)."""
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

BRONZE = Path(__file__).resolve().parents[1] / "data" / "bronze"

# Cantidades de filas anotadas en la Tarea 1.
FILAS_ESPERADAS = {
    ("recorridos", 2016): 596_807,
    ("recorridos", 2019): 6_217_004,
    ("recorridos", 2024): 3_559_284,
    ("usuarios", 2016): 39_481,
    ("usuarios", 2019): 83_600,
    ("usuarios", 2024): 197_077,
}

# Nombres de columnas originales, tal como se anotaron en la Tarea 1.
COLUMNAS_ORIGINALES = {
    ("recorridos", 2016): [
        "periodo", "genero_usuario", "fecha_origen_recorrido",
        "id_estacion_origen", "nombre_estacion_origen", "long_estacion_origen",
        "lat_estacion_origen", "domicilio_estacion_origen", "duracion_recorrido",
        "fecha_destino_recorrido", "id_estacion_destino",
        "nombre_estacion_destino", "long_estacion_destino",
        "lat_estacion_destino", "domicilio_estacion_destino",
    ],
    ("recorridos", 2019): [
        "Unnamed: 0", "Id_recorrido", "duracion_recorrido",
        "fecha_origen_recorrido", "id_estacion_origen", "nombre_estacion_origen",
        "direccion_estacion_origen", "long_estacion_origen",
        "lat_estacion_origen", "fecha_destino_recorrido", "id_estacion_destino",
        "nombre_estacion_destino", "direccion_estacion_destino",
        "long_estacion_destino", "lat_estacion_destino", "id_usuario",
        "modelo_bicicleta", "género",
    ],
    ("recorridos", 2024): [
        "id_recorrido", "duracion_recorrido", "fecha_origen_recorrido",
        "id_estacion_origen", "nombre_estacion_origen",
        "direccion_estacion_origen", "long_estacion_origen",
        "lat_estacion_origen", "fecha_destino_recorrido", "id_estacion_destino",
        "nombre_estacion_destino", "direccion_estacion_destino",
        "long_estacion_destino", "lat_estacion_destino", "id_usuario",
        "modelo_bicicleta", "genero",
    ],
    ("usuarios", 2016): [
        "id_usuario", "genero_usuario", "edad_usuario", "fecha_alta", "hora_alta",
    ],
    ("usuarios", 2019): [
        "ID_usuario", "genero_usuario", "edad_usuario", "fecha_alta", "hora_alta",
    ],
    ("usuarios", 2024): [
        "id_usuario", "genero_usuario", "edad_usuario", "fecha_alta", "hora_alta",
    ],
}

METADATOS = ["_archivo_origen", "_fecha_ingesta", "_anio"]


def verificar() -> None:
    todo_ok = True
    for (tipo, anio), esperadas in FILAS_ESPERADAS.items():
        ruta = BRONZE / tipo / f"anio={anio}" / "data.parquet"
        if not ruta.exists():
            print(f"FALTA  {tipo} {anio}: no existe {ruta}")
            todo_ok = False
            continue

        archivo = pq.ParquetFile(ruta)
        filas = archivo.metadata.num_rows
        esquema = archivo.schema_arrow

        # Originales + las tres de metadatos, en ese orden.
        columnas_ok = esquema.names == COLUMNAS_ORIGINALES[(tipo, anio)] + METADATOS
        todo_texto = all(pa.types.is_string(t) for t in esquema.types)

        ok = filas == esperadas and columnas_ok and todo_texto
        todo_ok = todo_ok and ok
        estado = "OK    " if ok else "ERROR "
        print(
            f"{estado}{tipo} {anio}: {filas:,} filas (esperadas {esperadas:,}) | "
            f"columnas originales + metadatos: {columnas_ok} | todo texto: {todo_texto}"
        )

    print()
    print("Todo en orden." if todo_ok else "Hay algo para revisar.")


if __name__ == "__main__":
    verificar()