"""Capa Silver: datos limpios, tipados, unificados y validados.

Lee bronze (nunca los archivos originales) y genera tres tablas:
    silver/viajes.parquet             viajes que pasan los controles de calidad
    silver/viajes_cuarentena.parquet  viajes rechazados, con el motivo
    silver/usuarios.parquet           un registro por usuario

Todo lo que cambia de un año a otro vive en las tablas de configuración de
abajo (mapeos y formatos). Si llega un año nuevo, se agrega acá y nada más.
"""
import gc
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

# Hace que las columnas de texto ("string") ocupen mucha menos memoria.
pd.options.mode.string_storage = "pyarrow"

RAIZ = Path(__file__).resolve().parents[1]
BRONZE = RAIZ / "data" / "bronze"
SILVER = RAIZ / "data" / "silver"

TAMANO_TROZO = 100_000  # filas de bronze que se procesan de una vez (más chico = menos memoria)

# Decisión: se quita el código del inicio del nombre ("005 - Plaza Italia"
# pasa a "PLAZA ITALIA"). Poné False para conservarlo.
QUITAR_CODIGO_ESTACION = True

DURACION_MAXIMA_SEG = 86_400  # 24 horas
EDAD_MINIMA = 16
EDAD_MAXIMA = 90

# ---------------------------------------------------------------------------
# Esquema canónico (el formato al que tienen que llegar todos los años)
# ---------------------------------------------------------------------------
ESQUEMA_VIAJES = {
    "id_viaje": "string",
    "fecha_hora_inicio": "datetime64[ns]",
    "fecha_hora_fin": "datetime64[ns]",
    "duracion_seg": "Int64",
    "id_estacion_origen": "Int64",
    "nombre_estacion_origen": "string",
    "id_estacion_destino": "Int64",
    "nombre_estacion_destino": "string",
    "id_usuario": "string",
    "anio_fuente": "Int64",
}
ESQUEMA_CUARENTENA = {**ESQUEMA_VIAJES, "motivo": "string"}
ESQUEMA_USUARIOS = {
    "id_usuario": "string",
    "genero": "string",
    "edad": "Int64",
    "fecha_alta": "datetime64[ns]",
    "anio_fuente": "Int64",
}

# ---------------------------------------------------------------------------
# Mapeos: columna original -> columna canónica, para cada año.
# Lo que un año no trae (id_viaje e id_usuario en 2016, la duración en todos)
# no figura acá: se genera o se calcula más abajo.
# ---------------------------------------------------------------------------
_COMUN_VIAJES = {
    "fecha_origen_recorrido": "fecha_hora_inicio",
    "fecha_destino_recorrido": "fecha_hora_fin",
    "id_estacion_origen": "id_estacion_origen",
    "nombre_estacion_origen": "nombre_estacion_origen",
    "id_estacion_destino": "id_estacion_destino",
    "nombre_estacion_destino": "nombre_estacion_destino",
}
MAPEO_VIAJES = {
    2016: {**_COMUN_VIAJES},
    2019: {"Id_recorrido": "id_viaje", **_COMUN_VIAJES, "id_usuario": "id_usuario"},
    2024: {"id_recorrido": "id_viaje", **_COMUN_VIAJES, "id_usuario": "id_usuario"},
}

MAPEO_USUARIOS = {
    2016: {"id_usuario": "id_usuario", "genero_usuario": "genero",
           "edad_usuario": "edad", "fecha_alta": "fecha_alta", "hora_alta": "hora_alta"},
    2019: {"ID_usuario": "id_usuario", "genero_usuario": "genero",
           "edad_usuario": "edad", "fecha_alta": "fecha_alta", "hora_alta": "hora_alta"},
    2024: {"id_usuario": "id_usuario", "genero_usuario": "genero",
           "edad_usuario": "edad", "fecha_alta": "fecha_alta", "hora_alta": "hora_alta"},
}

# Formatos de fecha de cada año (se anotaron en la Tarea 1).
FORMATO_FECHA_VIAJES = {
    2016: "%Y-%m-%d %H:%M:%S",
    2019: "%Y-%m-%d %H:%M:%S",
    2024: "%Y-%m-%d %H:%M:%S",
}
# En usuarios la fecha y la hora vienen separadas; se unen con un espacio.
FORMATO_FECHA_ALTA = {
    2016: "%d-%m-%y %I:%M:%S %p",
    2019: "%Y-%m-%d %H:%M:%S",
    2024: "%Y-%m-%d %H:%M:%S",
}

# Género: cualquier valor que no esté acá termina en DESCONOCIDO.
MAPEO_GENERO = {
    "F": "F", "FEMALE": "F", "FEMENINO": "F",
    "M": "M", "MALE": "M", "MASCULINO": "M",
    "OTHER": "OTRO", "OTRO": "OTRO", "X": "OTRO",
}


# ---------------------------------------------------------------------------
# Funciones auxiliares
# ---------------------------------------------------------------------------
def renombrar(df: pd.DataFrame, anio: int, mapeo_por_anio: dict) -> pd.DataFrame:
    """Renombra a los nombres canónicos y descarta lo que no está en el mapeo."""
    mapeo = mapeo_por_anio[anio]
    df = df.rename(columns=mapeo)
    return df[list(mapeo.values())].copy()


def limpiar_id(serie: pd.Series) -> pd.Series:
    """Deja el id como número en texto: quita espacios, el sufijo 'BAEcobici'
    (2019) y el '.0' final (2024). Un id vacío queda nulo."""
    limpio = serie.str.strip()
    limpio = limpio.str.replace(r"BAEcobici$", "", regex=True)
    limpio = limpio.str.replace(r"\.0$", "", regex=True)
    return limpio.where(limpio != "")


def a_entero(serie: pd.Series) -> pd.Series:
    """Texto -> Int64. Lo que no se pueda convertir queda nulo."""
    numeros = pd.to_numeric(serie, errors="coerce")
    numeros = numeros.where(numeros == numeros.round())  # descarta decimales raros
    return numeros.astype("Int64")


def a_fecha(serie: pd.Series, formato: str) -> pd.Series:
    """Texto -> datetime. Lo que no se pueda interpretar queda como NaT."""
    return pd.to_datetime(serie, format=formato, errors="coerce").astype("datetime64[ns]")


def normalizar_nombre(serie: pd.Series) -> pd.Series:
    """Sin espacios de más, en mayúsculas (y sin el código inicial, si se decidió así)."""
    limpio = serie.str.strip().str.replace(r"\s+", " ", regex=True).str.upper()
    if QUITAR_CODIGO_ESTACION:
        limpio = limpio.str.replace(r"^\d+\s*-\s*", "", regex=True)
    return limpio


def normalizar_genero(serie: pd.Series) -> pd.Series:
    """Lleva todas las variantes a F, M, OTRO o DESCONOCIDO."""
    limpio = serie.str.strip().str.upper()
    return limpio.map(MAPEO_GENERO).fillna("DESCONOCIDO")


def a_tipos(df: pd.DataFrame, esquema: dict) -> pd.DataFrame:
    """Deja las columnas en el orden y con los tipos del esquema."""
    df = df[list(esquema)].copy()
    for columna, tipo in esquema.items():
        df[columna] = df[columna].astype(tipo)
    return df


def validar_esquema(df: pd.DataFrame, esquema: dict, nombre: str) -> None:
    """Falla si las columnas o los tipos no coinciden con el esquema canónico."""
    if list(df.columns) != list(esquema):
        raise ValueError(f"{nombre}: columnas {list(df.columns)} != {list(esquema)}")
    for columna, esperado in esquema.items():
        tipo = df[columna].dtype
        if esperado == "string":
            coincide = isinstance(tipo, pd.StringDtype)
        else:
            coincide = str(tipo) == esperado
        if not coincide:
            raise ValueError(f"{nombre}: la columna {columna} es {tipo}, se esperaba {esperado}")


def leer_bronze_por_trozos(tipo: str, anio: int, columnas: list):
    """Entrega bronze de a trozos, leyendo solo las columnas que se necesitan."""
    ruta = BRONZE / tipo / f"anio={anio}" / "data.parquet"
    for lote in pq.ParquetFile(ruta).iter_batches(batch_size=TAMANO_TROZO, columns=columnas):
        yield lote.to_pandas()


def liberar_memoria() -> None:
    """Devuelve al sistema la memoria que ya no se usa (importante con millones de filas)."""
    gc.collect()
    pa.default_memory_pool().release_unused()


def filas_en_bronze(tipo: str, anio: int) -> int:
    ruta = BRONZE / tipo / f"anio={anio}" / "data.parquet"
    return pq.ParquetFile(ruta).metadata.num_rows


# ---------------------------------------------------------------------------
# Viajes
# ---------------------------------------------------------------------------
def transformar_viajes(df: pd.DataFrame, anio: int, filas_previas: int) -> pd.DataFrame:
    """Lleva un trozo de bronze al esquema canónico de viajes."""
    df = renombrar(df, anio, MAPEO_VIAJES)

    formato = FORMATO_FECHA_VIAJES[anio]
    df["fecha_hora_inicio"] = a_fecha(df["fecha_hora_inicio"], formato)
    df["fecha_hora_fin"] = a_fecha(df["fecha_hora_fin"], formato)

    if "id_viaje" in df.columns:
        df["id_viaje"] = limpiar_id(df["id_viaje"])
    else:
        # 2016 no trae id: se arma con el año y el número de fila del archivo
        # (ej. "2016-00000001"). Siempre sale igual, así que es repetible.
        numeros = pd.Series(range(filas_previas + 1, filas_previas + len(df) + 1), index=df.index)
        df["id_viaje"] = f"{anio}-" + numeros.astype(str).str.zfill(8)

    if "id_usuario" in df.columns:
        df["id_usuario"] = limpiar_id(df["id_usuario"])
    else:
        df["id_usuario"] = pd.NA  # 2016 no trae usuario

    for columna in ("id_estacion_origen", "id_estacion_destino"):
        df[columna] = a_entero(limpiar_id(df[columna]))
    for columna in ("nombre_estacion_origen", "nombre_estacion_destino"):
        df[columna] = normalizar_nombre(df[columna])

    # La duración se calcula siempre desde las fechas, igual para los tres años.
    df["duracion_seg"] = (df["fecha_hora_fin"] - df["fecha_hora_inicio"]).dt.total_seconds().round()
    df["anio_fuente"] = anio
    return a_tipos(df, ESQUEMA_VIAJES)


def aplicar_calidad(df: pd.DataFrame):
    """Devuelve (validos, cuarentena). Cada fila recibe como máximo un motivo:
    el de la primera regla que falla, en el orden de la lista."""
    motivo = pd.Series(pd.NA, index=df.index, dtype="string")

    reglas = [
        ("FECHA_INVALIDA",
         df["fecha_hora_inicio"].isna() | df["fecha_hora_fin"].isna()),
        ("ESTACION_NULA",
         df["id_estacion_origen"].isna() | df["id_estacion_destino"].isna()),
        ("FIN_ANTERIOR_A_INICIO",
         df["fecha_hora_fin"] < df["fecha_hora_inicio"]),
        ("DURACION_MAYOR_24H",
         (df["duracion_seg"] > DURACION_MAXIMA_SEG).fillna(False).astype(bool)),
        ("DUPLICADO",
         df["id_viaje"].duplicated()),
    ]
    for nombre, condicion in reglas:
        motivo = motivo.mask(motivo.isna() & condicion, nombre)

    validos = df[motivo.isna()]
    cuarentena = df[motivo.notna()].assign(motivo=motivo[motivo.notna()])
    return validos, cuarentena


def conciliar(tipo: str, anios: list, validos: pd.DataFrame, cuarentena: pd.DataFrame) -> None:
    """Filas en bronze = filas en silver + filas en cuarentena, año por año."""
    for anio in anios:
        en_bronze = filas_en_bronze(tipo, anio)
        en_silver = int((validos["anio_fuente"] == anio).sum())
        en_cuarentena = int((cuarentena["anio_fuente"] == anio).sum())
        if en_bronze != en_silver + en_cuarentena:
            raise ValueError(
                f"Conciliación {anio}: bronze={en_bronze} pero "
                f"silver + cuarentena={en_silver + en_cuarentena}"
            )


def construir_viajes() -> None:
    anios = list(MAPEO_VIAJES)
    partes = []
    for anio in anios:
        columnas = list(MAPEO_VIAJES[anio])
        filas_previas = 0
        for trozo in leer_bronze_por_trozos("recorridos", anio, columnas):
            partes.append(transformar_viajes(trozo, anio, filas_previas))
            filas_previas += len(trozo)
            del trozo
            liberar_memoria()
        print(f"[silver] recorridos {anio}: {filas_previas:,} filas leídas de bronze")

    todos = pd.concat(partes, ignore_index=True)
    del partes
    liberar_memoria()
    validos, cuarentena = aplicar_calidad(todos)
    del todos
    liberar_memoria()

    # Verificaciones antes de guardar
    conciliar("recorridos", anios, validos, cuarentena)
    if not validos["id_viaje"].is_unique:
        raise ValueError("id_viaje no es único en silver/viajes")
    validar_esquema(validos, ESQUEMA_VIAJES, "silver/viajes")
    validar_esquema(cuarentena, ESQUEMA_CUARENTENA, "silver/viajes_cuarentena")

    validos.to_parquet(SILVER / "viajes.parquet", index=False)
    cuarentena.to_parquet(SILVER / "viajes_cuarentena.parquet", index=False)

    for anio in anios:
        n_ok = int((validos["anio_fuente"] == anio).sum())
        n_mal = int((cuarentena["anio_fuente"] == anio).sum())
        print(f"[silver] viajes {anio}: {n_ok:,} válidos | {n_mal:,} en cuarentena")
    print("[silver] cuarentena por motivo:")
    print(cuarentena.groupby(["anio_fuente", "motivo"]).size().to_string())


# ---------------------------------------------------------------------------
# Usuarios
# ---------------------------------------------------------------------------
def transformar_usuarios(df: pd.DataFrame, anio: int) -> pd.DataFrame:
    """Lleva un archivo de usuarios de bronze al esquema canónico."""
    df = renombrar(df, anio, MAPEO_USUARIOS)

    fecha_y_hora = df["fecha_alta"].str.strip() + " " + df["hora_alta"].str.strip()
    df["fecha_alta"] = a_fecha(fecha_y_hora, FORMATO_FECHA_ALTA[anio])
    df["id_usuario"] = limpiar_id(df["id_usuario"])
    df["genero"] = normalizar_genero(df["genero"])

    # Edades fuera de rango: no se rechaza el usuario, se reemplaza la edad por nulo.
    edad = a_entero(df["edad"])
    df["edad"] = edad.where(((edad >= EDAD_MINIMA) & (edad <= EDAD_MAXIMA)).fillna(False).astype(bool))
    df["anio_fuente"] = anio
    return a_tipos(df, ESQUEMA_USUARIOS)


def construir_usuarios() -> None:
    partes = []
    for anio in MAPEO_USUARIOS:
        columnas = list(MAPEO_USUARIOS[anio])
        bronze = pd.concat(leer_bronze_por_trozos("usuarios", anio, columnas), ignore_index=True)
        partes.append(transformar_usuarios(bronze, anio))
        print(f"[silver] usuarios {anio}: {len(bronze):,} filas leídas de bronze")
    todos = pd.concat(partes, ignore_index=True)

    # Regla 1: id_usuario no nulo.
    con_id = todos[todos["id_usuario"].notna()]
    sin_id = len(todos) - len(con_id)

    # Regla 2: sin duplicados. Si un usuario aparece más de una vez, se queda
    # el de fecha_alta más reciente (orden estable, para que siempre dé igual).
    ordenado = con_id.sort_values("fecha_alta", kind="stable", na_position="first")
    usuarios = ordenado.drop_duplicates("id_usuario", keep="last").reset_index(drop=True)
    duplicados = len(con_id) - len(usuarios)

    validar_esquema(usuarios, ESQUEMA_USUARIOS, "silver/usuarios")
    usuarios.to_parquet(SILVER / "usuarios.parquet", index=False)

    print(f"[silver] usuarios: {len(usuarios):,} guardados | "
          f"{sin_id:,} sin id | {duplicados:,} duplicados descartados")
    print(f"[silver] usuarios con edad nula (incluye fuera de rango): "
          f"{int(usuarios['edad'].isna().sum()):,}")


# ---------------------------------------------------------------------------
def ejecutar_silver() -> None:
    SILVER.mkdir(parents=True, exist_ok=True)
    construir_usuarios()  # primero los usuarios: es lo más liviano y rápido
    construir_viajes()


if __name__ == "__main__":
    ejecutar_silver()