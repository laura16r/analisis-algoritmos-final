import requests
import json
import csv
import os
import time

CARPETA_RAW = "data/raw"

ACTIVOS = [
    # Acciones colombianas (sufijo .CL para la BVC en Yahoo Finance)
    "EC",        
    "CIB",       
    "GGAL",      
    "GEB.CL",   
    "ISA.CL",   
    "CELSIA.CL", 
    "NUTRESA.CL",  
    "EXITO.CL",    
    "CEMARGOS.CL", 
    "CNEC.CL",     

    # ETFs y acciones globales relevantes
    "VOO",       
    "SPY",       
    "QQQ",       
    "IVV",       
    "VTI",       
    "EEM",       
    "GLD",       
    "AAPL",      
    "MSFT",      
    "AMZN",      
]

# Parámetros de descarga
INTERVALO = "1d"    
RANGO     = "5y"    

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"

    )
}

def construir_url(ticker, intervalo, rango):

    base = "https://query1.finance.yahoo.com/v8/finance/chart/"
    url  = f"{base}{ticker}?interval={intervalo}&range={rango}"
    return url

def descargar_json(url, ticker):

    try:
        respuesta = requests.get(url, headers=HEADERS, timeout=15)

        if respuesta.status_code != 200:
            print(f"  [ERROR] {ticker}: el servidor respondió con código {respuesta.status_code}")
            return None

        datos = json.loads(respuesta.text)
        return datos

    except requests.exceptions.ConnectionError:
        print(f"  [ERROR] {ticker}: no hay conexión a internet.")
        return None

    except requests.exceptions.Timeout:
        print(f"  [ERROR] {ticker}: la petición tardó demasiado (timeout).")
        return None

    except json.JSONDecodeError:
        print(f"  [ERROR] {ticker}: la respuesta no es un JSON válido.")
        return None


def parsear_respuesta(datos_json, ticker):
    
    try:
        resultado = datos_json["chart"]["result"]

        if resultado is None or len(resultado) == 0:
            print(f"  [AVISO] {ticker}: Yahoo no devolvió datos.")
            return []

        bloque    = resultado[0]
        timestamps = bloque["timestamp"]
        quote      = bloque["indicators"]["quote"][0]

        abre    = quote.get("open",   [])
        cierre  = quote.get("close",  [])
        maximo  = quote.get("high",   [])
        minimo  = quote.get("low",    [])
        volumen = quote.get("volume", [])

        filas = []

        for i in range(len(timestamps)):
            import datetime
            fecha = datetime.datetime.utcfromtimestamp(timestamps[i]).strftime("%Y-%m-%d")

            fila = {
                "ticker":  ticker,
                "fecha":   fecha,
                "open":    abre[i]    if i < len(abre)    and abre[i]    is not None else "",
                "close":   cierre[i]  if i < len(cierre)  and cierre[i]  is not None else "",
                "high":    maximo[i]  if i < len(maximo)  and maximo[i]  is not None else "",
                "low":     minimo[i]  if i < len(minimo)  and minimo[i]  is not None else "",
                "volume":  volumen[i] if i < len(volumen) and volumen[i] is not None else "",
            }
            filas.append(fila)

        return filas

    except (KeyError, IndexError, TypeError) as e:
        print(f"  [ERROR] {ticker}: estructura del JSON inesperada. Detalle: {e}")
        return []


def guardar_csv(filas, ticker, carpeta):
    if not filas:
        print(f"  [AVISO] {ticker}: no hay datos para guardar.")
        return

    # Crear la carpeta si no existe
    os.makedirs(carpeta, exist_ok=True)

    ruta_archivo = os.path.join(carpeta, f"{ticker.replace('.', '_')}.csv")

    columnas = ["ticker", "fecha", "open", "close", "high", "low", "volume"]

    with open(ruta_archivo, mode="w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()        
        escritor.writerows(filas)    

    print(f"  [OK] {ticker}: {len(filas)} registros guardados en {ruta_archivo}")


def main():
    print("=" * 55)
    print("  DESCARGA DE DATOS FINANCIEROS - Yahoo Finance")
    print("=" * 55)
    print(f"  Activos a descargar : {len(ACTIVOS)}")
    print(f"  Intervalo           : {INTERVALO}")
    print(f"  Rango histórico     : {RANGO}")
    print(f"  Carpeta destino     : {CARPETA_RAW}")
    print("=" * 55)

    exitosos  = 0
    fallidos  = []

    for ticker in ACTIVOS:
        print(f"\nDescargando: {ticker}")

        url = construir_url(ticker, INTERVALO, RANGO)

        datos_json = descargar_json(url, ticker)

        if datos_json is None:
            fallidos.append(ticker)
            continue

        filas = parsear_respuesta(datos_json, ticker)

        if not filas:
            fallidos.append(ticker)
            continue

        guardar_csv(filas, ticker, CARPETA_RAW)
        exitosos += 1

        time.sleep(1)

    print("\n" + "=" * 55)
    print(f"  Descarga completada.")
    print(f"  Exitosos : {exitosos} / {len(ACTIVOS)}")
    if fallidos:
        print(f"  Fallidos : {', '.join(fallidos)}")
    print("=" * 55)


if __name__ == "__main__":
    main()