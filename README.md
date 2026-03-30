# Análisis Algorítmico de Activos Financieros
**Universidad del Quindío — Análisis de Algoritmos 2026-1**

Sistema ETL + 12 algoritmos de ordenamiento sobre datos financieros históricos de 20 activos.

---

## Instalación

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install requests pandas matplotlib
```

---

## Ejecución

```bash
python main.py
```

O por separado:

```bash
python scripts/descarga_datos.py
python scripts/limpieza_datos.py
python scripts/algoritmos_ordenamiento.py
python scripts/analisis_resultados.py
```

> ⚠️ El paso 3 tarda ~4 minutos por los algoritmos O(n²). Es normal.

---

## Dataset maestro

7 campos por registro: `ticker, fecha, open, close, high, low, volume`

Ordenamiento: **fecha ascendente** → desempate por **close ascendente**.  
Filas con valores faltantes son eliminadas directamente.

---

## Algoritmos implementados

| # | Algoritmo | Complejidad | Tiempo |
|---|---|---|---|
| 1 | TimSort | O(n log n) | 0.108 s |
| 2 | Comb Sort | O(n²/2^p) | 0.340 s |
| 3 | Selection Sort | O(n²) | 84.37 s |
| 4 | Tree Sort | O(n log n) | 6.48 s |
| 5 | Pigeonhole Sort | O(n + rango) | 0.032 s |
| 6 | Bucket Sort | O(n + k) | 0.387 s |
| 7 | QuickSort | O(n log n) | 0.256 s |
| 8 | HeapSort | O(n log n) | 0.256 s |
| 9 | Bitonic Sort | O(n log² n) | 0.812 s |
| 10 | Gnome Sort | O(n²) | 114.63 s |
| 11 | Binary Insertion Sort | O(n log n) comp / O(n²) mov | 8.85 s |
| 12 | Radix Sort | O(n × d) | 0.179 s |

---

## Notas

- No se usa `yfinance` ni `pandas_datareader` — descarga manual via HTTP.
- Correr siempre desde la raíz del proyecto (`analisis_algoritmos/`).
- En el desarrollo de este proyecto se utilizó inteligencia artificial generativa (Claude de Anthropic) como herramienta de apoyo para la estructura del código, la explicación de conceptos y la generación de documentación. El diseño algorítmico, las decisiones técnicas y la verificación de resultados fueron realizados por el equipo de estudiantes.