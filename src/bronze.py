from datetime import datetime
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# Rutas calculadas desde la ubicación de este archivo, así funciona
# sin importar desde qué carpeta se ejecute el programa.
RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"
BRONZE = RAIZ / "data" / "bronze"

# Cuántas filas se leen de una vez (para no llenar la memoria).
TAMANO_TROZO = 500_000

# Los nombres de archivo no siguen un patrón, así que se listan a mano.
ARCHIVOS = {
    "recorridos": {
        2016: "recorridos-realizados-2016.zip",
        2019: "recorridos-realizados-2019.zip",
        2024: "recorridos-realizados-2024.zip",
    },
    "usuarios": {
        2016: "usuarios-ecobici-2016.csv",
        2019: "usuarios_ecobici_2019.csv",
        2024: "usuarios_ecobici_2024.csv",
    },
}


def ingestar_archivo(ruta: Path, anio: int, destino: Path) -> int:
    carpeta = destino / f"anio={anio}"
    carpeta.mkdir(parents=True, exist_ok=True)
    salida = carpeta / "data.parquet"

    fecha_ingesta = datetime.now().isoformat(timespec="seconds")

    escritor = None
    esquema = None
    total = 0
    try:
        # dtype=str: todo se lee como texto, sin interpretar nada.
        # La compresión (ZIP o ninguna) se detecta sola por la extensión.
        for trozo in pd.read_csv(ruta, dtype=str, chunksize=TAMANO_TROZO):
            trozo["_archivo_origen"] = ruta.name
            trozo["_fecha_ingesta"] = fecha_ingesta
            trozo["_anio"] = str(anio)

            if escritor is None:
                esquema = pa.schema([(c, pa.string()) for c in trozo.columns])
                escritor = pq.ParquetWriter(salida, esquema)

            tabla = pa.Table.from_pandas(trozo, schema=esquema, preserve_index=False)
            escritor.write_table(tabla)
            total += len(trozo)
    finally:
        if escritor is not None:
            escritor.close()
    return total


def ejecutar_bronze() -> None:
    """Ingesta los archivos de recorridos y de usuarios de todos los años."""
    for tipo, por_anio in ARCHIVOS.items():
        for anio, nombre in por_anio.items():
            filas = ingestar_archivo(RAW / nombre, anio, BRONZE / tipo)
            print(f"[bronze] {tipo} {anio}: {filas:,} filas")


if __name__ == "__main__":
    ejecutar_bronze()