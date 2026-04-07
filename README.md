# Student Performance ML

Proyecto de Machine Learning para predecir el desempeño académico de estudiantes.

## Descripción
Este proyecto compara distintos modelos de regresión (Linear Regression y Random Forest) para predecir el rendimiento de los estudiantes usando datos académicos.

Se generan métricas como MAE, MSE, RMSE y R2, y se crea un reporte HTML comparativo de los modelos.

## Estructura del proyecto
- `modelo_academico.py`: script principal para entrenar modelos y generar métricas.
- `metricas_modelos.json`: archivo con las métricas calculadas.
- `reporte_comparativo.html`: reporte visual de los modelos.
- `data/`: carpeta donde se guarda el CSV con los datos de estudiantes.
- `requirements.txt`: librerías necesarias para ejecutar el proyecto.

## Requisitos
- Python 3.10+
- Pandas
- Scikit-learn
- Jinja2 (si usas para el HTML)
- [Otras librerías que uses]

## Cómo ejecutar
1. Clonar el repositorio:
```bash
git clone https://github.com/Xavierxr/student-performance-ml.git
