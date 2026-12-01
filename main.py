"""Ejecuta el pipeline completo, de bronze a reportes."""
from src.bronze import ejecutar_bronze
from src.gold import ejecutar_gold
from src.reportes import ejecutar_reportes
from src.silver import ejecutar_silver


def main() -> None:
    ejecutar_bronze()
    ejecutar_silver()
    ejecutar_gold()
    ejecutar_reportes()


if __name__ == "__main__":
    main()