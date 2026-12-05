# Dashboard de Calidad del Aire en Colombia

## Descripción del proyecto

Mediante la realizacion del proyecto encontraremos un analisis exploratorio de datos sobre la calidad del aire en colombia mediante un dashboard interactivo desarrollado con Python y Streamlit, 
donde su objetivo es facilitar la exploracion de los registros de calidad del aire, poder identificar patrones y presentar los resultados de manera visual.

Para el desarrollo se utilizo un conjunto de datos que contiene informacion relacionada con las excendencias de los limites establecidos, los dias de excedencias los años de registros y los tipos de estaciones de monitoreo, estos
datos nos permitieron el analizar el comportamiento de las excedencias y consultar la información mediante filtros interactivos.

## Captura del dashboard

![Dashboard de Calidad del Aire en Colombia](Dashboard.png)

## Dashboard publicado

[Consultar Dashboard en Streamlit Community Cloud](https://dashboard-tarea4-calidad-aire-colombia.streamlit.app/)

## Hallazgos principales del EDA

* Encontramos estaciones fijas que presentan un promedio de 32.29 excedencias, mientras que las estaciones indicativas nos registran un promedio de 4.50.
* La prueba estadistica realizada evidencia una diferencia significativa entre los grupos de estaciones analizados.
* Obtuvimos una correlacion positiva de 0.85 entre los dias de excedencias y la cantidad de excedencias registradas.
* Además los filtros interactivos nos permiten explorar los registros por año y analizar los indicadores y las visualizaciones según los criterios seleccionados.

## Instalacion y ejecucion local

1. Descargar o clonar el repositorio de GitHub.
2. Instalar Python en el equipo.
3. Abril una terminal en la carpeta del proyecto.
4. Instalar las dependencias mediante el siguiente comando:
   pip install -r requirements.txt
5. Ejecuta la aplicacion con el comando:
   streamlit run app.py
6. Abrir en el navegador la dirección local proporcionada por Streamlit.

## Informacion Academica

* Estudiante: Nelson Fabian Garcia Gomez
* Curso: Programacion para el analisis de datos
* Universidad: Universidad Nacional Abierta y a Distancia
* Fecha: 05/12/2026
