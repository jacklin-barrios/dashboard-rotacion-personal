# 👥 ¿Quiénes dejan la empresa y qué los caracteriza? — Dashboard de rotación de personal

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dashboard-rotacion-personal-ahd4sun8on5jn3g79j8khm.streamlit.app)

## 📄 Descripción

Este proyecto presenta un **dashboard interactivo** desarrollado en Python con **Streamlit** para comunicar los resultados del análisis exploratorio realizado en la Tarea 3 sobre el dataset **IBM HR Analytics Employee Attrition & Performance** (1 470 empleados, 35 variables). El objetivo es entender en qué se diferencian las personas que **dejaron la empresa** de las que **se quedaron**, considerando su salario, edad, horas extra, departamento y cargo.

El tablero está pensado para una **audiencia no técnica**, como la gerencia o el área de Recursos Humanos. Incluye filtros por departamento, horas extra, edad e ingreso mensual; métricas que se actualizan según la selección (cantidad de empleados, tasa de rotación, media y desviación estándar); una tabla interactiva; tres visualizaciones adaptadas de la Tarea 3 y una sección de validación estadística explicada en lenguaje sencillo.

Los datos corresponden a una empresa **ficticia** creada por IBM con fines educativos y a un solo momento en el tiempo. Los resultados muestran **relaciones** entre variables, **no causas**.

## 🔗 Dashboard en línea

👉 **https://dashboard-rotacion-personal-ahd4sun8on5jn3g79j8khm.streamlit.app**

## 🖼️ Vista del dashboard

![Captura del dashboard](captura_dashboard.png)

## 💡 Hallazgos principales

1. **237 de los 1 470 empleados se fueron (16.1 %)**, aproximadamente 1 de cada 6.
2. **Salario:** quienes se fueron ganaban en promedio **4,787 USD** al mes, frente a **6,833 USD** de quienes se quedaron (unos 2,046 USD menos). La prueba t de Welch confirma que la diferencia no se debe al azar (t = −7.483; p < 0.001).
3. **Horas extra:** se fue el **30.5 %** de quienes hacen horas extra, frente al **10.4 %** de quienes no las hacen. La prueba chi-cuadrado confirma la relación (χ² = 87.56; gl = 1; p < 0.001).
4. **Edad:** entre los 18 y 29 años se fue el **27.9 %**; entre los 40 y 49 años, el **9.7 %**.
5. **Ventas:** el cargo *Sales Representative* tiene la rotación más alta (**39.8 %**). Entre los empleados de 18 a 29 años de Ventas que hacen horas extra, se fueron **14 de 29 (48.3 %)**, un grupo pequeño que debe interpretarse con cautela.

> ⚠️ Estos resultados indican qué características **acompañan** a quienes se van, pero **no demuestran que sean la causa**.

## 🗂️ Estructura del repositorio

| Archivo | Descripción |
|---|---|
| `app.py` | Código de la aplicación Streamlit |
| `WA_Fn-UseC_-HR-Employee-Attrition.csv` | Dataset utilizado (IBM HR Analytics) |
| `requirements.txt` | Librerías necesarias y sus versiones |
| `captura_dashboard.png` | Captura del dashboard funcionando |
| `README.md` | Este documento |

## 💻 Cómo ejecutarlo en tu computador

1. Instala **Python 3.13** desde https://www.python.org
2. Descarga este repositorio: botón verde **Code → Download ZIP**, y descomprímelo.
3. Abre una terminal dentro de la carpeta del proyecto e instala las librerías:
   ```
   python -m pip install -r requirements.txt
   ```
4. Ejecuta la aplicación:
   ```
   python -m streamlit run app.py
   ```
5. Se abrirá el navegador en `http://localhost:8501`.

> En Windows con el instalador de Python (*Python Install Manager*), usa `py -3.13` en lugar de `python`.

## 🛠️ Tecnologías

Python 3.13 · Streamlit · pandas · Matplotlib · seaborn · SciPy

## 📚 Fuente de datos

IBM Data Scientists. (2017). *IBM HR Analytics Employee Attrition & Performance* [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/pavansubhasht/ibm-hr-analytics-attrition-dataset

## 👩‍🎓 Autora

- **Estudiante:** Jacklin Barrios Jiménez
- **Curso:** Programación para el análisis de datos (203008069) — Grupo 6
- **Actividad:** Tarea 4 – Comunicación de resultados mediante dashboard interactivo
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Fecha:** diciembre de 2026

> **Uso de inteligencia artificial:** en el desarrollo de este proyecto se utilizaron herramientas de IA como apoyo, conforme a la política de uso ético de la UNAD. Su uso está documentado en la Bitácora de IA del notebook de la Tarea 4.
