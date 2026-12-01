"""Capa Gold: modelo estrella listo para el negocio.

Lee silver (nunca bronze ni los archivos originales) y genera cuatro tablas:
    gold/dim_fecha.parquet     una fila por día del período cubierto
    gold/dim_estacion.parquet  una fila por estación
    gold/dim_usuario.parquet   una fila por usuario
    gold/fact_viajes.parquet   una fila por viaje válido

Acá no se limpia nada: si hay que corregir fechas o nombres, eso es de silver.
Se usan los ids naturales (id_estacion, id_usuario) como claves.
"""
import gc
from pathlib import Path

import pandas as pd

# Hace que las columnas de texto ("string") ocupen mucha menos memoria.
pd.options.mode.string_storage = "pyarrow"

RAIZ = Path(__file__).resolve().parents[1]
SILVER = RAIZ / "data" / "silver"
GOLD = RAIZ / "data" / "gold"

# Se arma a mano (en vez de usar el idioma de la computadora) para que el
# resultado sea siempre el mismo, en cualquier máquina.
DIAS_SEMANA = {0: "lunes", 1: "martes", 2: "miércoles", 3: "jueves",
               4: "viernes", 5: "sábado", 6: "domingo"}

# Rangos etarios: (edad máxima del rango, nombre). Debajo de 16 no hay edades
# (silver ya las reemplazó por nulo).
LIMITES_RANGO_ETARIO = [(25, "16-25"), (35, "26-35"), (50, "36-50")]
RANGO_MAYORES = "51+"
RANGO_DESCONOCIDO = "DESCONOCIDO"


# ---------------------------------------------------------------------------
# Funciones auxiliares
# ---------------------------------------------------------------------------
def clave_fecha(fechas: pd.Series) -> pd.Series:
    """Fecha -> entero AAAAMMDD (ej. 2019-03-15 -> 20190315)."""
    clave = fechas.dt.year * 10_000 + fechas.dt.month * 100 + fechas.dt.day
    return clave.astype("Int64")


def calcular_rango_etario(edad: pd.Series) -> pd.Series:
    """Edad -> '16-25', '26-35', '36-50', '51+' o 'DESCONOCIDO' (si no hay edad)."""
    rango = pd.Series(RANGO_MAYORES, index=edad.index, dtype="object")
    for maximo, nombre in reversed(LIMITES_RANGO_ETARIO):
        rango = rango.where(~(edad <= maximo).fillna(False).astype(bool), nombre)
    rango = rango.where(edad.notna(), RANGO_DESCONOCIDO)
    return rango.astype("string")


# ---------------------------------------------------------------------------
# Dimensiones
# ---------------------------------------------------------------------------
def construir_dim_fecha(primer_dia: pd.Timestamp, ultimo_dia: pd.Timestamp) -> pd.DataFrame:
    """Un día por fila, sin saltos, desde el primer hasta el último día con viajes."""
    dias = pd.date_range(primer_dia.normalize(), ultimo_dia.normalize(), freq="D")
    dim = pd.DataFrame({"fecha": dias.astype("datetime64[ns]")})
    dim.insert(0, "fecha_key", clave_fecha(dim["fecha"]))
    dim["anio"] = dim["fecha"].dt.year.astype("Int64")
    dim["mes"] = dim["fecha"].dt.month.astype("Int64")
    dim["dia"] = dim["fecha"].dt.day.astype("Int64")
    dia_de_la_semana = dim["fecha"].dt.day_of_week
    dim["dia_semana"] = dia_de_la_semana.map(DIAS_SEMANA).astype("string")
    dim["es_fin_de_semana"] = (dia_de_la_semana >= 5)
    return dim


def contar_apariciones(viajes: pd.DataFrame, col_id: str, col_nombre: str) -> pd.DataFrame:
    """Cuántas veces aparece cada combinación (id, nombre, año de archivo)."""
    cuentas = viajes.groupby([col_id, col_nombre, "anio_fuente"], dropna=False).size()
    cuentas = cuentas.rename("n").reset_index()
    cuentas.columns = ["id_estacion", "nombre_estacion", "anio", "n"]
    return cuentas


def construir_dim_estacion(viajes: pd.DataFrame) -> pd.DataFrame:
    """Una fila por estación, mirando tanto el origen como el destino de los viajes."""
    apariciones = pd.concat([
        contar_apariciones(viajes, "id_estacion_origen", "nombre_estacion_origen"),
        contar_apariciones(viajes, "id_estacion_destino", "nombre_estacion_destino"),
    ], ignore_index=True).dropna(subset=["id_estacion"])

    anios = apariciones.groupby("id_estacion")["anio"].agg(primer_anio="min", ultimo_anio="max")

    # Nombre: el del año más reciente. Si en ese año hubo varios nombres, el más usado.
    por_nombre = (apariciones.dropna(subset=["nombre_estacion"])
                  .groupby(["id_estacion", "anio", "nombre_estacion"], as_index=False)["n"].sum())
    por_nombre = por_nombre.sort_values(["id_estacion", "anio", "n", "nombre_estacion"])
    elegido = por_nombre.groupby("id_estacion").tail(1).set_index("id_estacion")["nombre_estacion"]

    cambian = int((por_nombre.groupby("id_estacion")["nombre_estacion"].nunique() > 1).sum())
    print(f"[gold] estaciones: {len(anios):,} | con más de un nombre a lo largo de los años: {cambian:,}")

    dim = anios.join(elegido).reset_index()
    dim = dim[["id_estacion", "nombre_estacion", "primer_anio", "ultimo_anio"]]
    dim["id_estacion"] = dim["id_estacion"].astype("Int64")
    dim["nombre_estacion"] = dim["nombre_estacion"].astype("string")
    dim["primer_anio"] = dim["primer_anio"].astype("Int64")
    dim["ultimo_anio"] = dim["ultimo_anio"].astype("Int64")
    return dim.sort_values("id_estacion").reset_index(drop=True)


def construir_dim_usuario(usuarios: pd.DataFrame) -> pd.DataFrame:
    """Una fila por usuario, con rango etario y año de alta."""
    dim = usuarios[["id_usuario", "genero", "edad"]].copy()
    dim["rango_etario"] = calcular_rango_etario(usuarios["edad"])
    dim["anio_alta"] = usuarios["fecha_alta"].dt.year.astype("Int64")
    return dim.reset_index(drop=True)


# ---------------------------------------------------------------------------
# Tabla de hechos
# ---------------------------------------------------------------------------
def construir_fact_viajes(viajes: pd.DataFrame) -> pd.DataFrame:
    """Una fila por viaje válido de silver, con las columnas derivadas."""
    inicio = viajes["fecha_hora_inicio"]
    return pd.DataFrame({
        "id_viaje": viajes["id_viaje"],
        "fecha_key": clave_fecha(inicio),
        "hora_inicio": inicio.dt.hour.astype("Int64"),
        "id_estacion_origen": viajes["id_estacion_origen"],
        "id_estacion_destino": viajes["id_estacion_destino"],
        "id_usuario": viajes["id_usuario"],
        "duracion_min": (viajes["duracion_seg"].astype("float64") / 60).round(1),
        "es_circular": (viajes["id_estacion_origen"] == viajes["id_estacion_destino"])
                       .fillna(False).astype(bool),
    })


# ---------------------------------------------------------------------------
# Verificaciones
# ---------------------------------------------------------------------------
def verificar_gold(filas_silver: int, fact, dim_fecha, dim_estacion, dim_usuario) -> None:
    """Falla (con un error claro) si el modelo estrella no es consistente."""
    if len(fact) != filas_silver:
        raise ValueError(f"fact_viajes tiene {len(fact)} filas y silver/viajes {filas_silver}")

    for nombre, dim, clave in (("dim_fecha", dim_fecha, "fecha_key"),
                               ("dim_estacion", dim_estacion, "id_estacion"),
                               ("dim_usuario", dim_usuario, "id_usuario")):
        if not dim[clave].is_unique:
            raise ValueError(f"{nombre}: la clave {clave} no es única")

    if not fact["fecha_key"].isin(dim_fecha["fecha_key"]).all():
        raise ValueError("Hay fecha_key de fact_viajes que no existen en dim_fecha")
    for columna in ("id_estacion_origen", "id_estacion_destino"):
        if not fact[columna].isin(dim_estacion["id_estacion"]).all():
            raise ValueError(f"Hay {columna} de fact_viajes que no existen en dim_estacion")


def resumir_usuarios_sin_dimension(viajes: pd.DataFrame, dim_usuario: pd.DataFrame) -> None:
    """Cuenta, por año de archivo, los viajes sin id_usuario y los que tienen un
    id_usuario que no aparece en dim_usuario. No es un error, solo se informa."""
    sin_id = viajes["id_usuario"].isna()
    no_encontrado = viajes["id_usuario"].notna() & ~viajes["id_usuario"].isin(dim_usuario["id_usuario"])
    resumen = pd.DataFrame({
        "anio_fuente": viajes["anio_fuente"],
        "viajes": 1,
        "sin_id_usuario": sin_id,
        "id_usuario_no_esta_en_dim_usuario": no_encontrado,
    }).groupby("anio_fuente").sum()
    print("[gold] viajes y usuarios, por año de archivo:")
    print(resumen.to_string())
    print(f"[gold] total con id_usuario que no está en dim_usuario: {int(no_encontrado.sum()):,}")


# ---------------------------------------------------------------------------
def ejecutar_gold() -> None:
    GOLD.mkdir(parents=True, exist_ok=True)

    viajes = pd.read_parquet(SILVER / "viajes.parquet", columns=[
        "id_viaje", "fecha_hora_inicio", "duracion_seg",
        "id_estacion_origen", "nombre_estacion_origen",
        "id_estacion_destino", "nombre_estacion_destino",
        "id_usuario", "anio_fuente",
    ])
    usuarios = pd.read_parquet(SILVER / "usuarios.parquet")
    print(f"[gold] silver/viajes: {len(viajes):,} filas | silver/usuarios: {len(usuarios):,} filas")

    primer_dia = viajes["fecha_hora_inicio"].min()
    ultimo_dia = viajes["fecha_hora_inicio"].max()
    print(f"[gold] período cubierto por los viajes: {primer_dia.date()} a {ultimo_dia.date()}")

    dim_fecha = construir_dim_fecha(primer_dia, ultimo_dia)
    dim_estacion = construir_dim_estacion(viajes)
    dim_usuario = construir_dim_usuario(usuarios)
    fact_viajes = construir_fact_viajes(viajes)

    verificar_gold(len(viajes), fact_viajes, dim_fecha, dim_estacion, dim_usuario)
    resumir_usuarios_sin_dimension(viajes, dim_usuario)
    del viajes
    gc.collect()

    for nombre, tabla in (("dim_fecha", dim_fecha), ("dim_estacion", dim_estacion),
                          ("dim_usuario", dim_usuario), ("fact_viajes", fact_viajes)):
        tabla.to_parquet(GOLD / f"{nombre}.parquet", index=False)
        print(f"[gold] {nombre}: {len(tabla):,} filas")


if __name__ == "__main__":
    ejecutar_gold()