# SalesInsight — Proyecto final de Ciencia de Datos II

Aplicación web sencilla para analizar ventas y segmentar clientes con RFM + K-Means.

## Ejecutar
1. Instalar Python 3.10 o superior.
2. Abrir una terminal en la carpeta del proyecto.
3. Ejecutar: `pip install -r requirements.txt`
4. Ejecutar: `streamlit run app/app.py`

## Estructura
- `app/app.py`: aplicación web Streamlit.
- `data/ventas_raw.csv`: datos simulados con errores intencionales.
- `data/ventas.csv`: 500 registros depurados.
- `data/clientes.csv`: 100 clientes ficticios.
- `data/productos.csv`: catálogo simulado.
- `data/clientes_rfm_segmentados.csv`: variables RFM y grupo K-Means.
- `data/resumen_clusters.csv`: resumen de grupos.
- `docs/`: gráficas y documentación del informe.

## Método
Se calculan Recency, Frequency y Monetary por cliente; se estandarizan las variables y se aplica K-Means con K=3.
Coeficiente Silhouette calculado: 0.539.

## Resultados descriptivos simulados
- Ventas: 500
- Clientes: 100
- Productos: 20
- Ingresos simulados: L 1,718,780.00
- Ticket promedio: L 3,437.56

## Advertencia
Todos los datos son simulados para fines académicos. Los resultados no representan una empresa real.
