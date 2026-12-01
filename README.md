# Pipeline de datos Ecobici (Bronze, Silver y Gold)

Trabajo práctico de Ciencia de Datos, Ingeniería en Sistemas de Información (UTN FRVM).

El proyecto toma los viajes y los usuarios del sistema de bicicletas públicas Ecobici (Ciudad de Buenos Aires) de los años 2016, 2019 y 2024, y los procesa en tres capas hasta obtener cinco reportes en CSV.

| Capa     | Qué hace                                                                                           | Carpeta               |
| -------- | -------------------------------------------------------------------------------------------------- | --------------------- |
| Bronze   | Copia fiel de los archivos originales en Parquet, todo como texto, más tres columnas de metadatos  | `data/bronze/`        |
| Silver   | Esquema único, tipos correctos, valores normalizados y cuarentena para los registros con problemas | `data/silver/`        |
| Gold     | Modelo estrella (`dim_fecha`, `dim_estacion`, `dim_usuario`, `fact_viajes`)                        | `data/gold/`          |
| Reportes | Cinco CSV de resultados                                                                            | `data/gold/reportes/` |

## Requisitos

- Python 3.11 o superior (probado con Python 3.15.2).
- Las librerías de `requirements.txt`: `pandas >= 2.2` y `pyarrow >= 15` (probado con pandas 3.1.0 y pyarrow 26.0.0).
- Memoria: el archivo de 2019 tiene más de 6 millones de filas. El pipeline lee por partes para ahorrar memoria y se probó con 16 GB de RAM.

## Instalación

Desde la carpeta del proyecto:

```
python3 -m venv .venv
source .venv/bin/activate        # en Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Datos de entrada

Descargar del portal de datos abiertos de la Ciudad de Buenos Aires (dataset _Bicicletas Públicas_: https://data.buenosaires.gob.ar/dataset/bicicletas-publicas) los archivos de recorridos (ZIP) y de usuarios (CSV) de 2016, 2019 y 2024.

Guardarlos **sin descomprimir ni modificar** en `data/raw/`, con estos nombres:

```
data/raw/
├── recorridos-realizados-2016.zip
├── recorridos-realizados-2019.zip
├── recorridos-realizados-2024.zip
├── usuarios-ecobici-2016.csv
├── usuarios_ecobici_2019.csv
└── usuarios_ecobici_2024.csv
```

Los nombres no siguen un patrón (hay guiones y guiones bajos), por eso están listados a mano en `src/bronze.py`. Si los archivos descargados se llaman distinto, hay que renombrarlos o ajustar esa lista.

## Ejecución

Con el entorno activado:

```
python main.py
```

Corre el pipeline completo, de bronze a reportes, sin pasos manuales, y tarda varios minutos. Es idempotente: cada capa reemplaza sus archivos, así que ejecutarlo dos veces da el mismo resultado.

Cada etapa también se puede correr por separado (`python src/bronze.py`, `python src/silver.py`, `python src/gold.py`, `python src/reportes.py`), siempre que las anteriores ya se hayan ejecutado.

## Resultados

Los cinco reportes quedan en `data/gold/reportes/`:

- `viajes_por_mes.csv`
- `top10_estaciones_por_anio.csv`
- `duracion_por_rango_y_genero.csv`
- `viajes_circulares.csv`
- `calidad_por_anio.csv`

## Hallazgos

- Cobertura de los archivos: 2016 va del 2016-01-01 al 2016-12-26, 2019 empieza el 2019-02-17 y 2024 cubre todo el año. Por eso `viajes_por_mes.csv` no tiene enero de 2019; no se rellenan con cero los meses sin datos.
- El top 10 de estaciones cambia de un año a otro. En 2019 y 2024 lidera `CONSTITUCIÓN`; en 2016 aparecen nombres anómalos del origen como `ERRONEA` y `KP1808000368`.
- En `duracion_por_rango_y_genero.csv`, los viajes sin usuario conocido o con edad/género desconocidos (todo 2016 y una parte de 2019/2024) se agrupan en `DESCONOCIDO` / `DESCONOCIDO` para que el total del reporte coincida con `fact_viajes`. Son 6.650.991 viajes (64,8% del total).

## Verificaciones

- Bronze: `python scripts/verificar_bronze.py` compara filas, nombres de columnas y tipos contra los archivos originales.
- Silver y gold verifican solos, antes de guardar: que las filas de bronze coincidan con silver más cuarentena, que `id_viaje` sea único, que el esquema sea el canónico y que todas las claves del modelo estrella existan. Si algo no cierra, el programa se detiene con un error.
- `scripts/diagnostico_fechas.py` es una herramienta de apoyo que se usó para revisar las fechas inválidas; no forma parte del pipeline.

## Scripts auxiliares

- `scripts/explorar.py`: exploración inicial de los archivos (Tarea 1); su salida quedó en `docs/evidencia_tarea1.txt`.
- `scripts/verificar_bronze.py`: chequeo de filas, columnas y tipos de bronze.
- `scripts/diagnostico_fechas.py`: diagnóstico de fechas inválidas y del viaje duplicado.

No forman parte del pipeline; se ejecutan aparte.

## Cómo preparar la entrega

El enunciado pide no incluir los datos pesados: `data/raw/`, `data/bronze/`, `data/silver/` ni los Parquet de `data/gold/`. Solo se entregan los cinco CSV de `data/gold/reportes/`.

Si se entrega como ZIP, desde la carpeta del proyecto:

```bash
zip -r ecobici-pipeline.zip . \
  -x "data/raw/*" "data/bronze/*" "data/silver/*" "data/gold/*.parquet" \
     ".venv/*" "__pycache__/*" "*/__pycache__/*" ".DS_Store" "*/.DS_Store"
```

Si se entrega como repositorio, `.gitignore` ya excluye esas carpetas y archivos.

## Decisiones

Las diferencias entre los archivos de cada año, el mapeo de columnas y todas las decisiones tomadas, con su justificación, están en `DECISIONES.md`.
