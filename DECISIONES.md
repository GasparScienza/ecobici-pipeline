# DECISIONES

## 1. Tarea 1: diferencias entre años

### Recorridos

| Aspecto a revisar                            | 2016                                                                                                                                                                                                                                                                                                                                  | 2019                                                                                                                                                                                                                                                                                                                                                                                                                     | 2024                                                                                                                                                                                                                                                                                                                                                             |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Nombre del archivo dentro del ZIP            | `recorridos-realizados-2016.csv`                                                                                                                                                                                                                                                                                                      | `trips_2019.csv`                                                                                                                                                                                                                                                                                                                                                                                                         | `badata_ecobici_recorridos_realizados_2024.csv`                                                                                                                                                                                                                                                                                                                  |
| Separador de columnas (`,` o `;`)            | `,`                                                                                                                                                                                                                                                                                                                                   | `,`                                                                                                                                                                                                                                                                                                                                                                                                                      | `,`                                                                                                                                                                                                                                                                                                                                                              |
| Nombres de las columnas                      | periodo, genero_usuario, fecha_origen_recorrido, id_estacion_origen, nombre_estacion_origen, long_estacion_origen, lat_estacion_origen, domicilio_estacion_origen, duracion_recorrido, fecha_destino_recorrido, id_estacion_destino, nombre_estacion_destino, long_estacion_destino, lat_estacion_destino, domicilio_estacion_destino | (columna sin título, que pandas lee como `Unnamed: 0`), Id_recorrido, duracion_recorrido, fecha_origen_recorrido, id_estacion_origen, nombre_estacion_origen, direccion_estacion_origen, long_estacion_origen, lat_estacion_origen, fecha_destino_recorrido, id_estacion_destino, nombre_estacion_destino, direccion_estacion_destino, long_estacion_destino, lat_estacion_destino, id_usuario, modelo_bicicleta, género | id_recorrido, duracion_recorrido, fecha_origen_recorrido, id_estacion_origen, nombre_estacion_origen, direccion_estacion_origen, long_estacion_origen, lat_estacion_origen, fecha_destino_recorrido, id_estacion_destino, nombre_estacion_destino, direccion_estacion_destino, long_estacion_destino, lat_estacion_destino, id_usuario, modelo_bicicleta, genero |
| Formato de fecha y hora                      | `AAAA-MM-DD HH:MM:SS` (ej. `2016-01-01 02:21:41`)                                                                                                                                                                                                                                                                                     | `AAAA-MM-DD HH:MM:SS` (ej. `2019-02-27 19:44:42`)                                                                                                                                                                                                                                                                                                                                                                        | `AAAA-MM-DD HH:MM:SS` (ej. `2024-01-23 18:36:00`)                                                                                                                                                                                                                                                                                                                |
| ¿Trae la duración del viaje? ¿En qué unidad? | Sí, pero como texto de intervalo (`0 days 00:16:29.000000000`), no en segundos                                                                                                                                                                                                                                                        | Sí, en segundos, con coma de miles (`2,814`)                                                                                                                                                                                                                                                                                                                                                                             | Sí, en segundos (`568`)                                                                                                                                                                                                                                                                                                                                          |
| ¿Trae id de usuario?                         | No (solo `genero_usuario`)                                                                                                                                                                                                                                                                                                            | Sí (`id_usuario`)                                                                                                                                                                                                                                                                                                                                                                                                        | Sí (`id_usuario`)                                                                                                                                                                                                                                                                                                                                                |
| Cantidad total de filas                      | 596.807                                                                                                                                                                                                                                                                                                                               | 6.217.004                                                                                                                                                                                                                                                                                                                                                                                                                | 3.559.284                                                                                                                                                                                                                                                                                                                                                        |

### Usuarios

| Aspecto a revisar                            | 2016                                                                                                                                        | 2019                                                            | 2024                                                            |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- | --------------------------------------------------------------- |
| Nombre del archivo dentro del ZIP            | No viene en ZIP: `usuarios-ecobici-2016.csv`                                                                                                | No viene en ZIP: `usuarios_ecobici_2019.csv`                    | No viene en ZIP: `usuarios_ecobici_2024.csv`                    |
| Separador de columnas (`,` o `;`)            | `,`                                                                                                                                         | `,`                                                             | `,`                                                             |
| Nombres de las columnas                      | id_usuario, genero_usuario, edad_usuario, fecha_alta, hora_alta                                                                             | ID_usuario, genero_usuario, edad_usuario, fecha_alta, hora_alta | id_usuario, genero_usuario, edad_usuario, fecha_alta, hora_alta |
| Formato de fecha y hora                      | `fecha_alta` en `DD-MM-AA` (ej. `01-01-16`, verificado: el primer número llega hasta 31); `hora_alta` en 12 hs con AM/PM (ej. `3:45:19 AM`) | `fecha_alta` en `AAAA-MM-DD`; `hora_alta` en 24 hs `HH:MM:SS`   | `fecha_alta` en `AAAA-MM-DD`; `hora_alta` en 24 hs `HH:MM:SS`   |
| ¿Trae la duración del viaje? ¿En qué unidad? | No aplica (es un archivo de usuarios)                                                                                                       | No aplica                                                       | No aplica                                                       |
| ¿Trae id de usuario?                         | Sí (`id_usuario`)                                                                                                                           | Sí (`ID_usuario`)                                               | Sí (`id_usuario`)                                               |
| Cantidad total de filas                      | 39.481                                                                                                                                      | 83.600                                                          | 197.077                                                         |

La salida completa de `scripts/explorar.py` quedó guardada en `docs/evidencia_tarea1.txt`.

---

## 2. Mapeo de columnas (original → canónica)

### Viajes

| Columna canónica          | 2016                           | 2019                      | 2024                      |
| ------------------------- | ------------------------------ | ------------------------- | ------------------------- |
| `id_viaje`                | Generado: `2016-` + nº de fila | `Id_recorrido`            | `id_recorrido`            |
| `fecha_hora_inicio`       | `fecha_origen_recorrido`       | `fecha_origen_recorrido`  | `fecha_origen_recorrido`  |
| `fecha_hora_fin`          | `fecha_destino_recorrido`      | `fecha_destino_recorrido` | `fecha_destino_recorrido` |
| `duracion_seg`            | Calculada (fin − inicio)       | Calculada (fin − inicio)  | Calculada (fin − inicio)  |
| `id_estacion_origen`      | `id_estacion_origen`           | `id_estacion_origen`      | `id_estacion_origen`      |
| `nombre_estacion_origen`  | `nombre_estacion_origen`       | `nombre_estacion_origen`  | `nombre_estacion_origen`  |
| `id_estacion_destino`     | `id_estacion_destino`          | `id_estacion_destino`     | `id_estacion_destino`     |
| `nombre_estacion_destino` | `nombre_estacion_destino`      | `nombre_estacion_destino` | `nombre_estacion_destino` |
| `id_usuario`              | (no trae) → nulo               | `id_usuario`              | `id_usuario`              |

### Usuarios

| Columna canónica | 2016                       | 2019                       | 2024                       |
| ---------------- | -------------------------- | -------------------------- | -------------------------- |
| `id_usuario`     | `id_usuario`               | `ID_usuario`               | `id_usuario`               |
| `genero`         | `genero_usuario`           | `genero_usuario`           | `genero_usuario`           |
| `edad`           | `edad_usuario`             | `edad_usuario`             | `edad_usuario`             |
| `fecha_alta`     | `fecha_alta` + `hora_alta` | `fecha_alta` + `hora_alta` | `fecha_alta` + `hora_alta` |

---

## 3. Mapeo de valores de género

| Valor original                                  | Valor en silver |
| ----------------------------------------------- | --------------- |
| `F`, `Female`, `FEMALE`, `Femenino`, `FEMENINO` | `F`             |
| `M`, `Male`, `MALE`, `Masculino`, `MASCULINO`   | `M`             |
| `OTHER`, `Otro`, `OTRO`, `X`                    | `OTRO`          |
| Nulo, vacío o cualquier otro valor              | `DESCONOCIDO`   |

---

## 4. Decisiones que no están en el enunciado

### Bronze

**Decisiones**

- **Lectura con `dtype=str`:** también para las columnas numéricas y de fecha. _Porque bronze no convierte tipos._
- **Columna sin título de 2019 (`Unnamed: 0`):** se deja con el nombre que le asigna pandas y no se elimina. _Porque bronze no borra ni limpia nada; si resulta inútil, se descarta en silver al no estar en el mapeo._
- **Lectura por trozos:** cada archivo se lee de a 500.000 filas y se escribe en un único Parquet con `ParquetWriter`. _Porque el archivo de 2019 tiene más de 6 millones de filas y cargarlo entero podía agotar la memoria._
- **ZIP leído directo con pandas, sin `zipfile`:** _porque en la Tarea 1 se comprobó que cada ZIP contiene un solo archivo._
- **Nombres de archivo en un diccionario:** _porque no siguen un patrón (`trips_2019`, guiones en el de usuarios de 2016 y guion bajo en los demás) y armarlos por fórmula fallaría._
- **`_fecha_ingesta`:** una sola marca por archivo, no una por fila. _Para que todas las filas de una misma carga tengan el mismo valor._
- **BOM de 2024:** pandas descarta el carácter invisible del inicio, por eso el primer nombre de columna queda limpio. _No es un dato del origen._
- **Valores nulos:** se usa la detección de nulos por defecto de pandas, así que los campos vacíos y textos como `NA` o `null` quedan como nulos en bronze. _Es el comportamiento del código sugerido en el enunciado; en silver se tratan como dato faltante._
- **Rutas calculadas desde la ubicación de los scripts:** _para que `python main.py` funcione sin importar desde qué carpeta se ejecute._
- **Verificación en un script aparte (`scripts/verificar_bronze.py`):** no se incluye en `main.py`. _Porque es un chequeo manual de la carga, no un paso del flujo de datos._

**Verificación**

| Archivo         | Filas en bronze | Filas esperadas (Tarea 1) | Columnas originales + 3 de metadatos | Todo texto |
| --------------- | --------------- | ------------------------- | ------------------------------------ | ---------- |
| recorridos 2016 | 596.807         | 596.807                   | Sí                                   | Sí         |
| recorridos 2019 | 6.217.004       | 6.217.004                 | Sí                                   | Sí         |
| recorridos 2024 | 3.559.284       | 3.559.284                 | Sí                                   | Sí         |
| usuarios 2016   | 39.481          | 39.481                    | Sí                                   | Sí         |
| usuarios 2019   | 83.600          | 83.600                    | Sí                                   | Sí         |
| usuarios 2024   | 197.077         | 197.077                   | Sí                                   | Sí         |

**Idempotencia:** se ejecutó `main.py` dos veces seguidas y la cantidad de filas de cada año no cambió.

### Silver

**Decisiones**

- **`id_viaje` de 2016:** se genera como `2016-` + número de fila de 8 dígitos (ej. `2016-00000001`), en el orden del archivo. _Porque el archivo no lo trae, silver exige un id único y la regla DUPLICADO lo necesita; usar el número de fila hace que siempre salga igual._
- **`duracion_seg`:** se calcula siempre como fin menos inicio, igual para los tres años. _Porque 2016 la trae como texto de intervalo y 2019 con coma de miles; un solo criterio evita diferencias entre años._
- **Nombres de estación:** además de espacios, mayúsculas y espacios múltiples, se quita el código inicial (`005 - Plaza Italia` pasa a `PLAZA ITALIA`). _Para que la misma estación se llame igual en todos los años (2016 no trae código); el código original sigue en bronze._
- **Viajes de 2016:** quedan con `id_usuario` nulo. _Porque el archivo no trae usuario; el efecto sobre los reportes se anota en gold._
- **Limpieza de ids:** el sufijo `BAEcobici` (2019) y el `.0` (2024) se quitan en silver, no en bronze. _Porque bronze conserva el dato tal cual vino, y estos formatos distintos romperían el cruce de viajes con usuarios._
- **Viajes sin fecha de devolución:** van a cuarentena como `FECHA_INVALIDA` y no se les inventa una fecha. _Un diagnóstico sobre bronze mostró que `fecha_destino_recorrido` viene vacía en el origen (93.555 casos en 2016 y 3.379 en 2024); no es un problema de formato._
- **Regla DUPLICADO:** se evalúa sobre los tres años juntos y sobre todas las filas, incluidas las ya rechazadas por otra regla; se conserva la primera aparición. _Es la lectura literal de "ya apareció en una fila anterior"._ Se comprobó que el único duplicado (id 22425357) está dentro de 2024: no hay ids repetidos entre años.
- **`fecha_alta` de usuarios:** se arma uniendo `fecha_alta` y `hora_alta`, con el formato propio de cada año (2016: día-mes-año y hora de 12 hs con AM/PM). _Porque silver pide una sola columna datetime._
- **Género nulo (857 casos en 2019):** va a `DESCONOCIDO`. _Porque así lo indica la tabla de mapeo del enunciado._
- **Edades menores a 16 o mayores a 90:** se reemplazan por nulo y no se rechaza al usuario. _Lo pide el enunciado._ En total quedaron 905 edades nulas (incluye fuera de rango, vacías y no numéricas).
- **Usuarios duplicados:** se descartan 5.231 y se queda el de `fecha_alta` más reciente; el orden es estable para que el resultado sea siempre igual. No se guardan en una tabla de cuarentena. _Porque el enunciado no la pide para usuarios; solo se informa la cantidad._
- **Lectura de bronze por trozos de 100.000 filas, solo con las columnas del mapeo:** _para no agotar la memoria con más de 10 millones de filas._

**Verificación de silver**

| Año  | Filas en bronze | Viajes válidos | En cuarentena | Suma      |
| ---- | --------------- | -------------- | ------------- | --------- |
| 2016 | 596.807         | 503.252        | 93.555        | 596.807   |
| 2019 | 6.217.004       | 6.207.851      | 9.153         | 6.217.004 |
| 2024 | 3.559.284       | 3.555.217      | 4.067         | 3.559.284 |

Cuarentena por motivo: 2016, `FECHA_INVALIDA` 93.555. 2019, `DURACION_MAYOR_24H` 7.393 y `ESTACION_NULA` 1.760. 2024, `FECHA_INVALIDA` 3.379, `DURACION_MAYOR_24H` 687 y `DUPLICADO` 1.

Usuarios: 320.158 filas en bronze, 0 sin id, 5.231 duplicados descartados, 314.927 guardados.

El código comprueba la conciliación, la unicidad de `id_viaje` y que el esquema coincida con el canónico antes de guardar; si algo fallara, cortaría con un error.

### Gold

**Decisiones**

- **Claves naturales:** se usan `id_estacion` e `id_usuario` como claves, sin claves sustitutas. _Lo indica el enunciado._
- **`dim_fecha`:** calendario continuo desde el primer hasta el último día con viajes (2016-01-01 a 2024-12-31, 3.288 días), incluyendo los años sin datos del medio. _Porque el enunciado pide una fila por cada día del período cubierto._
- **Fecha del viaje:** `fecha_key` se arma con la fecha de inicio. Los reportes por año y mes usan `dim_fecha`, no el año del archivo. _Porque `fact_viajes` se relaciona con `dim_fecha` por la fecha de inicio._
- **`dim_estacion`:** se construye con origen y destino. El nombre es el del año más reciente y, si ese año hubo varios, el más usado. `primer_anio` y `ultimo_anio` se calculan con el año del archivo (`anio_fuente`). 36 de las 532 estaciones aparecen con más de un nombre. _Es la regla del enunciado, que ya anticipa nombres distintos entre años._
- **Día de la semana:** los nombres en español están definidos a mano en el código. _Para que el resultado no dependa del idioma de la computadora._
- **Rangos etarios:** 16-25, 26-35, 36-50 y 51+; sin edad queda `DESCONOCIDO`. _Los rangos los define el enunciado y silver ya dejó nula la edad fuera de 16 a 90._
- **`duracion_min`:** `duracion_seg` dividido 60, con un decimal. **`es_circular`:** origen igual a destino. _Según las definiciones de `fact_viajes`._
- **Viajes sin usuario conocido:** se conservan en `fact_viajes`, con `id_usuario` nulo (2016) o sin correspondencia en `dim_usuario`. _Porque el enunciado indica que no es un error y que esa clave puede ser nula._

**Verificación de gold**

| Control                                                         | Resultado               |
| --------------------------------------------------------------- | ----------------------- |
| Filas de `fact_viajes` = filas de `silver/viajes`               | 10.266.320 = 10.266.320 |
| Claves únicas en las tres dimensiones                           | Sí                      |
| Todo `fecha_key` existe en `dim_fecha`                          | Sí                      |
| Todo id de estación (origen y destino) existe en `dim_estacion` | Sí                      |

Filas por tabla: `dim_fecha` 3.288, `dim_estacion` 532, `dim_usuario` 314.927, `fact_viajes` 10.266.320.

**Viajes con `id_usuario` que no aparece en `dim_usuario`**

| Año de archivo | Viajes         | Sin `id_usuario` | `id_usuario` no está en `dim_usuario` |
| -------------- | -------------- | ---------------- | ------------------------------------- |
| 2016           | 503.252        | 503.252          | 0                                     |
| 2019           | 6.207.851      | 0                | 4.410.500                             |
| 2024           | 3.555.217      | 0                | 1.710.135                             |
| **Total**      | **10.266.320** | **503.252**      | **6.120.635**                         |

Son el 59,6% de todos los viajes, o el 62,7% de los que traen `id_usuario`. No se considera un error. **Posible explicación:** los archivos de usuarios traen solo las altas de cada año (2016, 2019 y 2024), mientras que los viajes los hacen también usuarios dados de alta en otros años, de los que no hay archivo. Apoya esa idea que en las muestras de la Tarea 1 los ids crecen con la fecha de alta (aprox. 223.000 a inicios de 2016, 628.000 a fines de 2019 y 1.094.000 a inicios de 2024), y que en 2019 hay viajes con ids como 1994, 6243 u 11140, anteriores a las altas de enero de 2016. En 2016 el archivo de viajes directamente no trae usuario.

### Reportes

- **Reporte 1 (viajes por mes):** se agrupa por la fecha de inicio del viaje (a través de `dim_fecha`), no por `anio_fuente`, y se muestran solo los meses con viajes, sin rellenar con cero. _Porque el reporte pide año y mes del viaje; 2019 no tiene enero porque el archivo empieza el 2019-02-17._
- **Reporte 2 (top 10 estaciones):** el nombre sale de `dim_estacion` (el más reciente) y los empates se resuelven por `id_estacion` ascendente. _Para que el ranking sea estable y use el nombre normalizado del modelo estrella._
- **Reporte 3 (duración por rango y género):** los viajes sin usuario, o con un usuario cuya edad y género quedó desconocido, se agrupan en `DESCONOCIDO` / `DESCONOCIDO`; no se excluyen. _Porque el reporte debe cubrir todos los viajes de `fact_viajes` y así su total concilia con silver. Son 6.650.991 viajes (64,8% del total): 503.252 sin `id_usuario` (todo 2016), 6.120.635 con un id que no está en `dim_usuario` y 27.104 de usuarios con edad y género desconocidos._
- **Reporte 4 (circulares):** se calcula por año con la fecha de inicio y la columna `es_circular` de `fact_viajes`. _Según la definición de la Tarea 4._
- **Reporte 5 (calidad):** es la excepción del enunciado: usa los conteos de bronze, silver y cuarentena. _Porque mide la calidad de la ingesta y no se puede calcular solo con gold._

---

## 5. Observaciones de los datos

- **Cobertura:** 2016 va del 2016-01-01 al 2016-12-26; 2019 empieza el 2019-02-17 y termina el 2019-12-31; 2024 cubre todo el año. Por eso `viajes_por_mes.csv` tiene 35 filas (12 + 11 + 12) y no hay enero de 2019.
- **Top 10 de estaciones:** cambia entre años. En 2019 y 2024 lidera `CONSTITUCIÓN`; en 2016 aparecen `ERRONEA` y `KP1808000368`, nombres anómalos que vienen del origen y se conservan porque la limpieza de silver solo normaliza espacios, mayúsculas y el código inicial.
- **Viajes sin usuario:** 2016 no trae `id_usuario`; en 2019 y 2024 muchos ids de usuario de los viajes no aparecen en los archivos de usuarios (que solo traen las altas de cada año). Son 6.120.635 viajes con id de usuario no encontrado, además de los 503.252 de 2016. No se considera un error.
- **Género:** 2019 tiene 857 registros con género nulo; pasan a `DESCONOCIDO`. En 2016 y 2024 no hay nulos.
