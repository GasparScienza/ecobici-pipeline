"""Reportes: los cinco CSV de resultados, en data/gold/reportes/.

Los reportes 1 a 4 salen SOLO de las tablas de gold. El reporte 5 (calidad)
es la excepción que pide el enunciado: usa los conteos de bronze, silver y
la cuarentena.
"""
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

# Hace que las columnas de texto ("string") ocupen mucha menos memoria.
pd.options.mode.string_storage = "pyarrow"

RAIZ = Path(__file__).resolve().parents[1]
BRONZE = RAIZ / "data" / "bronze"
SILVER = RAIZ / "data" / "silver"
GOLD = RAIZ / "data" / "gold"
REPORTES = GOLD / "reportes"

TOP_ESTACIONES = 10

# Orden en que se muestran las filas del reporte 3.
ORDEN_RANGO = ["16-25", "26-35", "36-50", "51+", "DESCONOCIDO"]
ORDEN_GENERO = ["F", "M", "OTRO", "DESCONOCIDO"]


def leer_gold(nombre: str, columnas: list = None) -> pd.DataFrame:
    return pd.read_parquet(GOLD / f"{nombre}.parquet", columns=columnas)


# ---------------------------------------------------------------------------
# Reporte 1: viajes por año y mes
# ---------------------------------------------------------------------------
def reporte_viajes_por_mes(fact: pd.DataFrame, dim_fecha: pd.DataFrame) -> pd.DataFrame:
    # Primero se cuenta por día (pocas filas) y recién después se agrupa por mes.
    por_dia = fact.groupby("fecha_key").size().rename("cantidad_viajes").reset_index()
    con_fecha = por_dia.merge(dim_fecha[["fecha_key", "anio", "mes"]], on="fecha_key", how="left")
    reporte = con_fecha.groupby(["anio", "mes"], as_index=False)["cantidad_viajes"].sum()
    return reporte.sort_values(["anio", "mes"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Reporte 2: las 10 estaciones con más viajes iniciados, por año
# ---------------------------------------------------------------------------
def reporte_top_estaciones(fact: pd.DataFrame, dim_fecha: pd.DataFrame,
                           dim_estacion: pd.DataFrame) -> pd.DataFrame:
    por_dia = (fact.groupby(["fecha_key", "id_estacion_origen"]).size()
               .rename("cantidad_viajes").reset_index())
    con_fecha = por_dia.merge(dim_fecha[["fecha_key", "anio"]], on="fecha_key", how="left")
    por_anio = con_fecha.groupby(["anio", "id_estacion_origen"], as_index=False)["cantidad_viajes"].sum()

    # Si dos estaciones empatan, va primero la de id más chico (así el resultado es siempre el mismo).
    por_anio = por_anio.sort_values(["anio", "cantidad_viajes", "id_estacion_origen"],
                                    ascending=[True, False, True])
    top = por_anio.groupby("anio").head(TOP_ESTACIONES).copy()
    top["ranking"] = top.groupby("anio").cumcount() + 1

    top = top.merge(dim_estacion[["id_estacion", "nombre_estacion"]],
                    left_on="id_estacion_origen", right_on="id_estacion", how="left")
    top = top[["anio", "ranking", "nombre_estacion", "cantidad_viajes"]]
    return top.sort_values(["anio", "ranking"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# Reporte 3: duración promedio por rango etario y género
# ---------------------------------------------------------------------------
def reporte_duracion_por_rango_y_genero(fact: pd.DataFrame, dim_usuario: pd.DataFrame) -> pd.DataFrame:
    viajes = fact[["id_usuario", "duracion_min"]].merge(
        dim_usuario[["id_usuario", "rango_etario", "genero"]], on="id_usuario", how="left")
    # Viajes sin usuario conocido (todo 2016 y muchos de 2019 y 2024): se cuentan como DESCONOCIDO.
    viajes["rango_etario"] = viajes["rango_etario"].fillna("DESCONOCIDO")
    viajes["genero"] = viajes["genero"].fillna("DESCONOCIDO")

    reporte = viajes.groupby(["rango_etario", "genero"], as_index=False).agg(
        cantidad_viajes=("duracion_min", "size"),
        duracion_promedio_min=("duracion_min", "mean"),
    )
    reporte["duracion_promedio_min"] = reporte["duracion_promedio_min"].round(1)

    orden = (reporte["rango_etario"].map({v: i for i, v in enumerate(ORDEN_RANGO)}) * 10
             + reporte["genero"].map({v: i for i, v in enumerate(ORDEN_GENERO)}))
    return reporte.loc[orden.sort_values().index].reset_index(drop=True)


# ---------------------------------------------------------------------------
# Reporte 4: viajes circulares por año
# ---------------------------------------------------------------------------
def reporte_viajes_circulares(fact: pd.DataFrame, dim_fecha: pd.DataFrame) -> pd.DataFrame:
    por_dia = fact.groupby("fecha_key").agg(
        total_viajes=("es_circular", "size"),
        viajes_circulares=("es_circular", "sum"),
    ).reset_index()
    con_fecha = por_dia.merge(dim_fecha[["fecha_key", "anio"]], on="fecha_key", how="left")
    reporte = con_fecha.groupby("anio", as_index=False)[["total_viajes", "viajes_circulares"]].sum()
    reporte["porcentaje_circulares"] = (
        reporte["viajes_circulares"] / reporte["total_viajes"] * 100).round(1)
    return reporte.sort_values("anio").reset_index(drop=True)


# ---------------------------------------------------------------------------
# Reporte 5: calidad de datos por año de origen (excepción: usa bronze y silver)
# ---------------------------------------------------------------------------
def reporte_calidad() -> pd.DataFrame:
    filas = []
    en_silver = pd.read_parquet(SILVER / "viajes.parquet", columns=["anio_fuente"])["anio_fuente"].value_counts()
    en_cuarentena = pd.read_parquet(SILVER / "viajes_cuarentena.parquet", columns=["anio_fuente"])["anio_fuente"].value_counts()

    for carpeta in sorted((BRONZE / "recorridos").glob("anio=*")):
        anio = int(carpeta.name.split("=")[1])
        filas_bronze = pq.ParquetFile(carpeta / "data.parquet").metadata.num_rows
        filas_silver = int(en_silver.get(anio, 0))
        filas_cuarentena = int(en_cuarentena.get(anio, 0))
        filas.append({
            "anio": anio,
            "filas_bronze": filas_bronze,
            "filas_silver": filas_silver,
            "filas_cuarentena": filas_cuarentena,
            "porcentaje_cuarentena": round(filas_cuarentena / filas_bronze * 100, 2),
        })
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
def guardar(reporte: pd.DataFrame, nombre: str) -> None:
    # utf-8-sig: para que Excel muestre bien las tildes de los nombres de estación.
    reporte.to_csv(REPORTES / f"{nombre}.csv", index=False, encoding="utf-8-sig")
    print(f"[reportes] {nombre}.csv: {len(reporte):,} filas")


def ejecutar_reportes() -> None:
    REPORTES.mkdir(parents=True, exist_ok=True)

    fact = leer_gold("fact_viajes", ["fecha_key", "id_estacion_origen", "id_usuario",
                                     "duracion_min", "es_circular"])
    dim_fecha = leer_gold("dim_fecha")
    dim_estacion = leer_gold("dim_estacion")
    dim_usuario = leer_gold("dim_usuario")

    r1 = reporte_viajes_por_mes(fact, dim_fecha)
    r2 = reporte_top_estaciones(fact, dim_fecha, dim_estacion)
    r3 = reporte_duracion_por_rango_y_genero(fact, dim_usuario)
    r4 = reporte_viajes_circulares(fact, dim_fecha)
    r5 = reporte_calidad()

    guardar(r1, "viajes_por_mes")
    guardar(r2, "top10_estaciones_por_anio")
    guardar(r3, "duracion_por_rango_y_genero")
    guardar(r4, "viajes_circulares")
    guardar(r5, "calidad_por_anio")

    # Los reportes chicos se muestran completos, para poder revisarlos de un vistazo.
    for titulo, reporte in (("top10_estaciones_por_anio", r2), ("duracion_por_rango_y_genero", r3),
                            ("viajes_circulares", r4), ("calidad_por_anio", r5)):
        print(f"\n--- {titulo} ---")
        print(reporte.to_string(index=False))


if __name__ == "__main__":
    ejecutar_reportes()