import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "scripts"))

from scripts.descarga_datos         import main as main_descarga
from scripts.limpieza_datos         import main as main_limpieza
from scripts.algoritmos_ordenamiento import main as main_algoritmos
from scripts.analisis_resultados    import main as main_grafica


def separador(titulo):
    print("\n" + "█" * 60)
    print(f"  {titulo}")
    print("█" * 60 + "\n")


if __name__ == "__main__":

    separador("PASO 1/4 — DESCARGA DE DATOS FINANCIEROS")
    main_descarga()

    separador("PASO 2/4 — LIMPIEZA Y UNIFICACIÓN")
    main_limpieza()

    separador("PASO 3/4 — ALGORITMOS DE ORDENAMIENTO")
    main_algoritmos()

    separador("PASO 4/4 — GRÁFICA DE RESULTADOS")
    main_grafica()

    print("\n" + "=" * 60)
    print("  PROYECTO COMPLETADO.")
    print("  Revisa la carpeta results/ para ver los archivos generados.")
    print("=" * 60)