"""Diagnóstico (se corre aparte, no forma parte del pipeline).

Responde dos preguntas sobre la cuarentena de viajes:
  1. ¿Por qué hay fechas inválidas? ¿Están vacías en el origen, o vienen con
     otro formato que silver no reconoce? (mira los textos originales en bronze)
  2. ¿El id_viaje duplicado también existe en otro año?
"""
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

RAIZ = Path(__file__).resolve().parents[1]
BRONZE = RAIZ / "data" / "bronze" / "recorridos"
SILVER = RAIZ / "data" / "silver"

FORMATO = "%Y-%m-%d %H:%M:%S"
COLUMNAS_FECHA = ("fecha_origen_recorrido", "fecha_destino_recorrido")
ANIOS = (2016, 2019, 2024)


def forma(textos: pd.Series) -> pd.Series:
    """Reemplaza cada dígito por un 9, para ver el 'molde' del texto."""
    return textos.str.replace(r"\d", "9", regex=True)


def diagnosticar_fechas(anio: int) -> None:
    ruta = BRONZE / f"anio={anio}" / "data.parquet"
    df = pq.read_table(ruta, columns=list(COLUMNAS_FECHA)).to_pandas()
    print("=" * 70)
    print(f"Año {anio}: {len(df):,} filas en bronze")

    filas_con_problema = pd.Series(False, index=df.index)
    for columna in COLUMNAS_FECHA:
        texto = df[columna]
        convertido = pd.to_datetime(texto, format=FORMATO, errors="coerce")
        vacias = texto.isna()
        no_encajan = convertido.isna() & texto.notna()
        filas_con_problema |= convertido.isna()

        print(f"\n  {columna}")
        print(f"    vacías en el origen:                  {int(vacias.sum()):,}")
        print(f"    con texto que no encaja en el formato: {int(no_encajan.sum()):,}")
        if no_encajan.any():
            print("    moldes más frecuentes de los textos que fallan:")
            print(forma(texto[no_encajan]).value_counts().head(5).to_string())
            print("    ejemplos:", texto[no_encajan].head(5).tolist())

    print(f"\n  Filas con al menos una fecha inválida: {int(filas_con_problema.sum()):,}")


def diagnosticar_duplicados() -> None:
    print("=" * 70)
    print("id_viaje duplicados")
    cuarentena = pd.read_parquet(SILVER / "viajes_cuarentena.parquet")
    duplicados = cuarentena[cuarentena["motivo"] == "DUPLICADO"]
    if duplicados.empty:
        print("  No hay duplicados en cuarentena.")
        return
    validos = pd.read_parquet(SILVER / "viajes.parquet", columns=["id_viaje", "anio_fuente"])
    for fila in duplicados.itertuples():
        en_validos = validos.loc[validos["id_viaje"] == fila.id_viaje, "anio_fuente"].tolist()
        en_cuarentena = cuarentena.loc[
            (cuarentena["id_viaje"] == fila.id_viaje) & (cuarentena["motivo"] != "DUPLICADO"),
            "anio_fuente",
        ].tolist()
        print(f"  id {fila.id_viaje} (año {fila.anio_fuente}): "
              f"ya está en viajes válidos de los años {en_validos} "
              f"y en cuarentena por otro motivo de los años {en_cuarentena}")


if __name__ == "__main__":
    for anio in ANIOS:
        diagnosticar_fechas(anio)
    diagnosticar_duplicados()
