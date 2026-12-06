import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import ttest_ind

# =====================================================
# 1. Configuracion de pagina
# =====================================================

st.set_page_config(
    page_title="Calidad del Aire en Colombia",
    page_icon="🌎",
    layout="wide"
)

# Estilo para los graficos
sns.set_style("whitegrid")

# =====================================================
# 2. Carga y reparacion del DataSet
# =====================================================

@st.cache_data
def cargar_datos():

    # Cargamos el dataset trabajado en la Tarea 3
    df = pd.read_csv("dataset.csv", encoding="utf-8-sig")

    # Limpiamos la coma en Ano y aseguramos formato numerico
    df["Año"] = pd.to_numeric(
        df["Año"].astype(str).str.replace(",", "", regex=False),
        errors="coerce"
    )

    df["Excedencias limite actual"] = pd.to_numeric(
        df["Excedencias limite actual"],
        errors="coerce"
    )

    df["Días de excedencias"] = pd.to_numeric(
        df["Días de excedencias"],
        errors="coerce"
    )

    return df


df = cargar_datos()

# =====================================================
# 3. Verificacion de columnas
# =====================================================

columnas_requeridas = [
    "Año",
    "Tipo de Estación",
    "Excedencias limite actual",
    "Días de excedencias"
]

faltantes = [
    col for col in columnas_requeridas
    if col not in df.columns
]

if faltantes:
    st.error(f"Faltan columnas requeridas en el dataset: {faltantes}")
    st.stop()

# =====================================================
# 4. Titulo principal y descripcion del dashboard
# =====================================================

st.title("Analisis de la Calidad del Aire en Colombia (2011 - 2025)")

st.write(
    "Dashboard basado en los datos oficiales del IDEAM "
    "para explorar los episodios en que se superan los limites de contaminacion."
)

# =====================================================
# 5. Filtros de consulta para el DataFrame
# =====================================================

st.sidebar.header("Filtros de consulta")

# Filtro categorico: Ano

lista_anios = sorted(
    df["Año"].dropna().astype(int).unique().tolist()
)

if lista_anios:
    rango_anios = st.sidebar.slider(
        "Rango de años",
        min_value=int(min(lista_anios)),
        max_value=int(max(lista_anios)),
        value=(int(min(lista_anios)), int(max(lista_anios))),
        step=1,
        key="filtro_rango_anios"
    )
else:
    rango_anios = (0, 0)

# Filtro numerico: Dias de excedencias

dias_min = int(df["Días de excedencias"].min())

dias_max = int(df["Días de excedencias"].max())

rango_dias = st.sidebar.slider(
    "Rango de días de excedencias",
    min_value=dias_min,
    max_value=dias_max,
    value=(dias_min, dias_max),
    step=1,
    key="filtro_rango_dias"
)

# Aplicamos los filtros seleccionados al DataFrame

df_filtrado = df[
    (df["Año"].between(rango_anios[0], rango_anios[1])) &
    (df["Días de excedencias"].between(
        rango_dias[0],
        rango_dias[1]
    ))
].copy()

registros_excluidos = len(df) - len(df_filtrado)

# =====================================================
# 6. Organizacion de pestanas para el dashboard
# =====================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "Exploracion de datos",
    "Visualizaciones",
    "Validacion estadistica",
    "Hallazgos y recomendaciones"
])

# -----------------------------------------------------
# Pestana 1: Exploracion
# -----------------------------------------------------

with tab1:

    st.header("Exploración de datos")
    st.caption(
        f"Registros excluidos por los filtros: {registros_excluidos:,} "
        f"de un total de {len(df):,}."
    )

    if not df_filtrado.empty:

        col1, col2, col3, col4 = st.columns(4)

        media_exc = df_filtrado["Excedencias limite actual"].mean()

        desv_exc = df_filtrado["Excedencias limite actual"].std()

        media_dias = df_filtrado["Días de excedencias"].mean()

        col1.metric(
            "Registros filtrados",
            f"{len(df_filtrado):,}"
        )

        col2.metric(
            "Promedio de excedencias",
            f"{media_exc:.2f}"
        )

        col3.metric(
            "Desviacion estandar",
            f"{desv_exc:.2f}" if pd.notna(desv_exc) else "0.00"
        )

        col4.metric(
            "Promedio dias de excedencia",
            f"{media_dias:.2f}"
        )

        st.subheader("Tabla de datos filtrados")

        st.dataframe(
            df_filtrado,
            width="stretch",
            height=400
        )

    else:

        st.warning(
            "No hay registros disponibles para los filtros seleccionados."
        )

# -----------------------------------------------------
# Pestana 2: Visualizaciones
# -----------------------------------------------------

with tab2:

    st.header("Visualizaciones del comportamiento ambiental")

    if not df_filtrado.empty:

        col_g1, col_g2 = st.columns(2)

        # Grafico 1: Diagrama de barras por tipo de estacion

        with col_g1:

            st.subheader("1. Frecuencia por tipo de estacion")

            frecuencias = df_filtrado["Tipo de Estación"].value_counts()

            fig1, ax1 = plt.subplots(figsize=(7, 4.5))

            sns.barplot(
                x=frecuencias.index,
                y=frecuencias.values,
                palette="Blues_d",
                hue=frecuencias.index,
                legend=False,
                ax=ax1
            )

            ax1.set_title(
                "Cantidad de registros por tipo de estacion"
            )

            ax1.set_xlabel("Tipo de estacion")

            ax1.set_ylabel("Cantidad de registros")

            st.pyplot(fig1)

            plt.close(fig1)

        # Grafico 2: Dispersion entre dias y cantidad de excedencias

        with col_g2:

            st.subheader("2. Relacion entre dias y excedencias")

            fig2, ax2 = plt.subplots(figsize=(7, 4.5))

            sns.scatterplot(
                data=df_filtrado,
                x="Días de excedencias",
                y="Excedencias limite actual",
                alpha=0.4,
                color="steelblue",
                ax=ax2
            )

            ax2.set_title(
                "Dias de excedencia vs Cantidad de excedencias"
            )

            ax2.set_xlabel("Dias de excedencias")

            ax2.set_ylabel("Excedencias limite actual")

            st.pyplot(fig2)

            plt.close(fig2)

        # Grafico 3: Boxplot de distribucion y valores atipicos

        st.subheader(
            "3. Distribucion y valores atipicos de excedencias"
        )

        fig3, ax3 = plt.subplots(figsize=(10, 3.5))

        sns.boxplot(
            x=df_filtrado["Excedencias limite actual"],
            color="skyblue",
            ax=ax3
        )

        ax3.set_title(
            "Distribucion de excedencias del limite actual"
        )

        ax3.set_xlabel("Cantidad de excedencias")

        st.pyplot(fig3)

        plt.close(fig3)

    else:

        st.warning(
            "No hay datos para graficar con los filtros actuales."
        )

# -----------------------------------------------------
# Pestana 3: Validacion estadistica
# -----------------------------------------------------

with tab3:

    st.header("Validacion estadistica entre estaciones")

    st.write(
        "Se compararon los promedios de excedencias registrados "
        "en estaciones fijas e indicativas para identificar "
        "si existen diferencias entre ambos grupos."
    )

    datos_estacion = df_filtrado["Tipo de Estación"].astype(str).str.strip().str.lower()

    grupo_fijas = df_filtrado.loc[
        datos_estacion.str.contains("fij", na=False),
        "Excedencias limite actual"
    ].dropna()

    grupo_indicativas = df_filtrado.loc[
        datos_estacion.str.contains("indic", na=False),
        "Excedencias limite actual"
    ].dropna()

    m1, m2, m3, m4 = st.columns(4)

    m1.metric(
        "Media estaciones fijas",
        f"{grupo_fijas.mean():.2f}" if not grupo_fijas.empty else "N/D"
    )

    m2.metric(
        "Media estaciones indicativas",
        f"{grupo_indicativas.mean():.2f}" if not grupo_indicativas.empty else "N/D"
    )

    if len(grupo_fijas) >= 2 and len(grupo_indicativas) >= 2:

        estadistico_t, valor_p = ttest_ind(
            grupo_fijas,
            grupo_indicativas,
            equal_var=False,
            nan_policy="omit"
        )

        m3.metric(
            "Estadístico t (Welch)",
            f"{estadistico_t:.4f}"
        )

        m4.metric(
            "Valor p",
            f"{valor_p:.4g}"
        )

        if valor_p < 0.05:

            st.info(
                f"Con los filtros actuales, la diferencia entre los promedios "
                f"de estaciones fijas ({grupo_fijas.mean():.2f}) e indicativas "
                f"({grupo_indicativas.mean():.2f}) es estadísticamente significativa "
                f"(p = {valor_p:.4g}, menor que 0.05). Esto indica una diferencia "
                "entre los grupos analizados, pero no demuestra que el tipo de "
                "estación sea la causa."
            )

        else:

            st.info(
                f"Con los filtros actuales, no se encontró evidencia suficiente "
                f"de una diferencia estadísticamente significativa entre los "
                f"promedios de estaciones fijas ({grupo_fijas.mean():.2f}) e "
                f"indicativas ({grupo_indicativas.mean():.2f}) (p = {valor_p:.4g}). "
                "Este resultado no demuestra que los grupos sean iguales."
            )

    else:

        m3.metric("Estadístico t (Welch)", "N/D")

        m4.metric("Valor p", "N/D")

        st.warning(
            "La prueba estadística requiere al menos dos registros válidos "
            "en cada grupo (estaciones fijas e indicativas). Ajusta los filtros."
        )

# -----------------------------------------------------
# Pestana 4: Hallazgos y recomendaciones
# -----------------------------------------------------

with tab4:

    st.header("Hallazgos principales para la toma de decisiones")

    st.subheader("1. ¿Qué se analizó?")

    st.write(
        "Se revisaron 30,665 registros oficiales de monitoreo de calidad del aire en Colombia "
        "recopilados entre los años 2011 y 2025. El objetivo fue identificar cuantas veces y durante "
        "cuantos dias las estaciones ambientales detectaron niveles de contaminacion por encima "
        "de los limites permitidos para proteger la salud."
    )

    st.subheader("2. ¿Qué se encontró?")

    st.markdown(
        "**Relación entre las excedencias y los días afectados:** "
        "El análisis muestra una relación positiva fuerte (0.85) entre "
        "el número de veces que se supera el límite permitido y los días "
        "en que se presentan estas excedencias. Esto indica que ambas "
        "variables tienden a aumentar conjuntamente.\n\n"
        "Este resultado permite identificar estaciones con mayores "
        "registros de contaminación y orientar el seguimiento de los "
        "casos más frecuentes. Sin embargo, esta relación no demuestra "
        "que una variable sea la causa de la otra."
    )

    st.subheader("3. ¿Qué significa?")

    st.write(
        "El aumento de registros por encima del limite refleja una mayor presion ambiental en los "
        "centros urbanos e industriales del pais lo que incrementa la exposicion de las personas "
        "a aire contaminado, ademas confirma que las estaciones fijas estan ubicadas en zonas "
        "criticas donde la vigilancia continua es indispensable."
    )

    st.subheader("4. ¿Qué se recomienda?")

    st.markdown(
        "- **Priorizar controles en zonas con estaciones fijas criticas** enfocando medidas "
        "sobre el transporte de carga y fuentes industriales en meses de mayor alerta.\n"

        "- **Ampliar la red de monitoreo permanente** hacia municipios intermedios que hoy solo "
        "cuentan con mediciones indicativas temporales.\n"

        "- **Activar alertas tempranas preventivas** cuando una estacion acumule mas de 3 dias seguidos "
        "superando el limite permitido para proteger a la poblacion vulnerable."
    )

    # Dos visualizaciones de apoyo

    if not df_filtrado.empty:

        st.divider()

        c_ejec1, c_ejec2 = st.columns(2)

        # Grafico 4: Evolucion anual

        with c_ejec1:

            st.subheader("Evolucion anual de alertas registradas")

            tendencia = df_filtrado.groupby(
                "Año"
            )["Excedencias limite actual"].mean()

            fig_e1, ax_e1 = plt.subplots(figsize=(7, 4))

            tendencia.plot(
                kind="line",
                marker="o",
                color="darkorange",
                ax=ax_e1
            )

            ax_e1.set_title(
                "Promedio anual de veces que se supero el limite"
            )

            ax_e1.set_xlabel("Ano de medicion")

            ax_e1.set_ylabel("Promedio de alertas")

            st.pyplot(fig_e1)

            plt.close(fig_e1)

        # Grafico 5: Comparacion entre tipos de estaciones

        with c_ejec2:

            st.subheader("Comparacion entre tipos de estaciones")

            comp = df_filtrado.groupby(
                "Tipo de Estación"
            )["Excedencias limite actual"].mean()

            fig_e2, ax_e2 = plt.subplots(figsize=(7, 4))

            sns.barplot(
                x=comp.index,
                y=comp.values,
                palette="Set2",
                hue=comp.index,
                legend=False,
                ax=ax_e2
            )

            ax_e2.set_title(
                "Promedio de alertas segun tipo de estacion"
            )

            ax_e2.set_xlabel(
                "Tipo de estacion de monitoreo"
            )

            ax_e2.set_ylabel(
                "Promedio de alertas"
            )

            st.pyplot(fig_e2)

            plt.close(fig_e2)

# =====================================================
# 7. Informacion final
# =====================================================

st.divider()

st.caption(
    "Fuente de datos: IDEAM — Calidad del Aire en Colombia (Promedio Anual). "
    "Los resultados y visualizaciones responden a los filtros seleccionados."
)
