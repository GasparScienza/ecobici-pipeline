import zipfile
from pathlib import Path
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
RAW = RAIZ / "data" / "raw"


def leer_primera_linea(ruta: Path) -> str:
    """Devuelve la primera línea cruda del archivo (ZIP o CSV)."""
    if ruta.suffix == ".zip":
        with zipfile.ZipFile(ruta) as z:
            print("  Archivos dentro del ZIP:", z.namelist())
            with z.open(z.namelist()[0]) as f:
                return f.readline().decode("utf-8", errors="replace")
    with open(ruta, "rb") as f:
        return f.readline().decode("utf-8", errors="replace")


def detectar_separador(linea: str) -> str:
    return ";" if linea.count(";") > linea.count(",") else ","


def explorar(ruta: Path) -> None:
    print("=" * 70)
    print("ARCHIVO:", ruta.name)

    linea = leer_primera_linea(ruta)
    print("  Primera línea cruda:", linea.strip()[:300])

    sep = detectar_separador(linea)
    print("  Separador detectado:", repr(sep))

    muestra = pd.read_csv(ruta, sep=sep, nrows=1000, dtype=str,
                          encoding_errors="replace")
    print("  Columnas:", list(muestra.columns))
    print(muestra.head(3).to_string())

    total = 0
    for trozo in pd.read_csv(ruta, sep=sep, dtype=str, chunksize=500_000,
                             encoding_errors="replace"):
        total += len(trozo)
    print("  Total de filas:", total)


if __name__ == "__main__":
    for archivo in sorted(RAW.iterdir()):
        if archivo.name.startswith("."):  # ignora archivos ocultos como .DS_Store
            continue
        explorar(archivo)