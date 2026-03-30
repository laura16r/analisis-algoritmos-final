import csv
import os

CARPETA_RAW       = "data/raw"
CARPETA_PROCESSED = "data/processed"
ARCHIVO_SALIDA    = "data/processed/dataset_maestro.csv"

COLUMNAS = ["ticker", "fecha", "open", "close", "high", "low", "volume"]

def leer_csv(ruta_archivo):

    filas = []
    try:
        with open(ruta_archivo, mode="r", encoding="utf-8") as f:
            lector = csv.DictReader(f)
            for fila in lector:
                filas.append(dict(fila))
    except Exception as e:
        print(f"  [ERROR] No se pudo leer {ruta_archivo}: {e}")
    return filas


def convertir_tipos(fila):

    if not fila.get("fecha") or not fila.get("close"):
        return None

    try:
        fila["open"]   = float(fila["open"])   if fila["open"]   != "" else None
        fila["close"]  = float(fila["close"])  if fila["close"]  != "" else None
        fila["high"]   = float(fila["high"])   if fila["high"]   != "" else None
        fila["low"]    = float(fila["low"])    if fila["low"]    != "" else None
        fila["volume"] = int(float(fila["volume"])) if fila["volume"] != "" else None
    except (ValueError, TypeError):
        return None  

    return fila

def manejar_faltantes(filas):

    campos_precio  = ["open", "high", "low"]
    campo_volumen  = "volume"

    volumenes = [f[campo_volumen] for f in filas if f[campo_volumen] is not None]
    vol_promedio = int(sum(volumenes) / len(volumenes)) if volumenes else 0

    for campo in campos_precio:
        i = 0
        while i < len(filas):
            if filas[i][campo] is None:
                anterior_idx = i - 1
                while anterior_idx >= 0 and filas[anterior_idx][campo] is None:
                    anterior_idx -= 1

                siguiente_idx = i + 1
                while siguiente_idx < len(filas) and filas[siguiente_idx][campo] is None:
                    siguiente_idx += 1

                if anterior_idx >= 0 and siguiente_idx < len(filas):
                    val_ant = filas[anterior_idx][campo]
                    val_sig = filas[siguiente_idx][campo]
                    pasos   = siguiente_idx - anterior_idx
                    for j in range(anterior_idx + 1, siguiente_idx):
                        t = (j - anterior_idx) / pasos
                        filas[j][campo] = round(val_ant + t * (val_sig - val_ant), 4)

                elif anterior_idx >= 0:
                    for j in range(anterior_idx + 1, len(filas)):
                        if filas[j][campo] is None:
                            filas[j][campo] = filas[anterior_idx][campo]

                elif siguiente_idx < len(filas):
                    for j in range(0, siguiente_idx):
                        if filas[j][campo] is None:
                            filas[j][campo] = filas[siguiente_idx][campo]
            i += 1

    for fila in filas:
        if fila[campo_volumen] is None:
            fila[campo_volumen] = vol_promedio

    return filas

def detectar_anomalias(filas, ticker):

    filas_limpias = []
    anomalias     = 0

    for fila in filas:
        if fila["close"] is not None and fila["close"] <= 0:
            anomalias += 1
            continue  # Descartar esta fila
        filas_limpias.append(fila)

    if anomalias > 0:
        print(f"  [ANOMALIA] {ticker}: se eliminaron {anomalias} filas con precio <= 0")

    return filas_limpias


def guardar_dataset_maestro(todas_las_filas, ruta_salida):

    os.makedirs(os.path.dirname(ruta_salida), exist_ok=True)

    with open(ruta_salida, mode="w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS)
        escritor.writeheader()
        escritor.writerows(todas_las_filas)

    print(f"\n  [OK] Dataset maestro guardado en: {ruta_salida}")
    print(f"  [OK] Total de registros: {len(todas_las_filas)}")



def main():
    print("=" * 55)
    print("  LIMPIEZA Y UNIFICACIÓN DE DATOS")
    print("=" * 55)

    try:
        archivos = [f for f in os.listdir(CARPETA_RAW) if f.endswith(".csv")]
    except FileNotFoundError:
        print(f"[ERROR] No se encontró la carpeta {CARPETA_RAW}")
        print("  Asegúrate de haber corrido primero 01_descarga_datos.py")
        return

    if not archivos:
        print(f"[ERROR] No hay archivos CSV en {CARPETA_RAW}")
        return

    print(f"  Archivos encontrados: {len(archivos)}\n")

    todas_las_filas  = []
    resumen          = []

    for archivo in sorted(archivos):
        ticker    = archivo.replace(".csv", "").replace("_", ".")
        ruta      = os.path.join(CARPETA_RAW, archivo)

        print(f"Procesando: {ticker}")

        filas = leer_csv(ruta)
        total_original = len(filas)

        if not filas:
            print(f"  [AVISO] {ticker}: archivo vacío, se omite.")
            continue

        filas_validas = []
        descartadas   = 0
        for fila in filas:
            convertida = convertir_tipos(fila)
            if convertida is not None:
                filas_validas.append(convertida)
            else:
                descartadas += 1

        if descartadas > 0:
            print(f"  [INFO] {ticker}: {descartadas} filas descartadas por datos faltantes críticos")

        filas_validas = detectar_anomalias(filas_validas, ticker)

        filas_validas = manejar_faltantes(filas_validas)

        total_final = len(filas_validas)
        print(f"  [OK] {ticker}: {total_original} → {total_final} registros limpios")

        resumen.append({
            "ticker":   ticker,
            "original": total_original,
            "final":    total_final
        })

        todas_las_filas.extend(filas_validas)

    guardar_dataset_maestro(todas_las_filas, ARCHIVO_SALIDA)

    print("\n" + "=" * 55)
    print("  RESUMEN POR ACTIVO")
    print("=" * 55)
    print(f"  {'Ticker':<20} {'Original':>10} {'Final':>10}")
    print(f"  {'-'*40}")
    for r in resumen:
        print(f"  {r['ticker']:<20} {r['original']:>10} {r['final']:>10}")
    print("=" * 55)


if __name__ == "__main__":
    main()