
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ==========================================
# CONFIGURACIÓN GENERAL
# ==========================================

st.set_page_config(
    page_title="Dashboard de Matrículas",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Paleta institucional
TURQUESA = "#08D9D6"
OSCURO = "#252A34"
ROSA = "#FF2E63"
GRIS = "#EAEAEA"

# ==========================================
# ESTILOS CSS
# ==========================================

st.markdown(f"""
<style>
    .stApp {{
        background-color: {OSCURO};
        color: {GRIS};
    }}

    [data-testid="stSidebar"] {{
        background-color: #1C2028;
        border-right: 1px solid {TURQUESA};
    }}

    h1, h2, h3 {{
        color: {TURQUESA} !important;
    }}

    p, label, span {{
        color: {GRIS};
    }}

    div[data-testid="stMetric"] {{
        background-color: #303642;
        padding: 18px;
        border-radius: 12px;
        border-left: 4px solid {TURQUESA};
    }}

    div[data-testid="stMetricValue"] {{
        color: {TURQUESA};
    }}

    .descripcion {{
        background-color: #303642;
        border-left: 4px solid {ROSA};
        padding: 15px;
        border-radius: 8px;
        margin-top: 15px;
        color: {GRIS};
        line-height: 1.6;
    }}

    .encabezado {{
        background-color: #303642;
        padding: 20px;
        border-radius: 12px;
        margin-bottom: 20px;
        border-bottom: 2px solid {TURQUESA};
    }}

    .stButton button {{
        background-color: {TURQUESA};
        color: {OSCURO};
        border-radius: 8px;
        border: none;
        font-weight: bold;
    }}
</style>
""", unsafe_allow_html=True)


# ==========================================
# CARGA DE DATOS
# ==========================================

@st.cache_data
def cargar_datos():

    archivo = "Valor_de_Matricula_-_Programas_Universidad_Colegio_Mayor_de_Cundinamarca_20261126.csv"

    df = pd.read_csv(archivo, sep=None, engine="python", encoding="utf-8-sig")

    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace("á", "a")
        .str.replace("é", "e")
        .str.replace("í", "i")
        .str.replace("ó", "o")
        .str.replace("ú", "u")
    )

    return df


try:
    df = cargar_datos()

except Exception as e:
    st.error(f"Error al cargar el archivo: {e}")
    st.stop()


# ==========================================
# IDENTIFICACIÓN DE COLUMNAS
# ==========================================

def buscar_columna(opciones):

    for opcion in opciones:
        if opcion in df.columns:
            return opcion

    for columna in df.columns:
        for opcion in opciones:
            if opcion in columna:
                return columna

    return None


columnas = {
    "programa": buscar_columna(["programa"]),
    "ingreso": buscar_columna(["nivel_de_ingresos", "nivel_ingresos", "ingreso"]),
    "ingreso_maximo": buscar_columna(["nivel_de_ingreso_maximo", "ingreso_maximo"]),
    "matricula": buscar_columna(["valor_matricula", "valor_de_matricula"]),
    "smlmv": buscar_columna(["valor_en_smlmv", "smlmv", "salarios_minimos"])
}

# ==========================================
# CONVERSIÓN DE VARIABLES NUMÉRICAS
# ==========================================

def convertir_numero(serie):

    if pd.api.types.is_numeric_dtype(serie):
        return serie

    valores = (
        serie.astype(str)
        .str.replace("$", "", regex=False)
        .str.replace(" ", "", regex=False)
        .str.replace(".", "", regex=False)
        .str.replace(",", ".", regex=False)
    )

    return pd.to_numeric(valores, errors="coerce")


for clave in ["ingreso", "ingreso_maximo", "matricula", "smlmv"]:

    columna = columnas[clave]

    if columna:
        df[columna] = convertir_numero(df[columna])


# ==========================================
# ENCABEZADO
# ==========================================

st.markdown("""
<div class="encabezado">
    <h1>🎓 Dashboard de Matrículas</h1>
    <p>Universidad Colegio Mayor de Cundinamarca</p>
    <p>Análisis interactivo de programas académicos y valores de matrícula.</p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# PANEL LATERAL - FILTROS ENCADENADOS
# ==========================================

st.sidebar.markdown("## 🎛️ Panel de filtros")
st.sidebar.markdown("---")

df_filtrado = df.copy()

# Filtro 1: Programa
if columnas["programa"]:

    programas = sorted(
        df_filtrado[columnas["programa"]]
        .dropna()
        .unique()
        .tolist()
    )

    programa = st.sidebar.multiselect(
        "Programa",
        programas,
        placeholder="Seleccionar programa"
    )

    if programa:
        df_filtrado = df_filtrado[
            df_filtrado[columnas["programa"]].isin(programa)
        ]


# Filtro 2: Nivel de ingresos
if columnas["ingreso"]:

    ingresos = sorted(
        df_filtrado[columnas["ingreso"]]
        .dropna()
        .unique()
        .tolist()
    )

    ingreso = st.sidebar.multiselect(
        "Nivel de ingresos",
        ingresos,
        placeholder="Seleccionar nivel"
    )

    if ingreso:
        df_filtrado = df_filtrado[
            df_filtrado[columnas["ingreso"]].isin(ingreso)
        ]


# Filtro 3: Nivel de ingreso máximo
if columnas["ingreso_maximo"]:

    ingresos_maximos = sorted(
        df_filtrado[columnas["ingreso_maximo"]]
        .dropna()
        .unique()
        .tolist()
    )

    ingreso_maximo = st.sidebar.multiselect(
        "Nivel de ingreso máximo",
        ingresos_maximos,
        placeholder="Seleccionar nivel"
    )

    if ingreso_maximo:
        df_filtrado = df_filtrado[
            df_filtrado[columnas["ingreso_maximo"]].isin(ingreso_maximo)
        ]


# Filtro 4: Valor matrícula
if columnas["matricula"]:

    valores = df_filtrado[columnas["matricula"]].dropna()

    if not valores.empty:

        minimo = float(valores.min())
        maximo = float(valores.max())

        if minimo < maximo:

            rango_matricula = st.sidebar.slider(
                "Valor matrícula",
                min_value=minimo,
                max_value=maximo,
                value=(minimo, maximo),
                format="$%0.0f"
            )

            df_filtrado = df_filtrado[
                df_filtrado[columnas["matricula"]].between(
                    rango_matricula[0],
                    rango_matricula[1]
                )
            ]


# Filtro 5: Valor en SMLMV
if columnas["smlmv"]:

    valores_smlmv = df_filtrado[columnas["smlmv"]].dropna()

    if not valores_smlmv.empty:

        minimo_smlmv = float(valores_smlmv.min())
        maximo_smlmv = float(valores_smlmv.max())

        if minimo_smlmv < maximo_smlmv:

            rango_smlmv = st.sidebar.slider(
                "Valor en SMLMV",
                min_value=minimo_smlmv,
                max_value=maximo_smlmv,
                value=(minimo_smlmv, maximo_smlmv)
            )

            df_filtrado = df_filtrado[
                df_filtrado[columnas["smlmv"]].between(
                    rango_smlmv[0],
                    rango_smlmv[1]
                )
            ]


st.sidebar.markdown("---")

if st.sidebar.button("🔄 Restablecer filtros", use_container_width=True):
    st.rerun()


# ==========================================
# INDICADORES GENERALES
# ==========================================

st.markdown("## 📊 Indicadores generales")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Registros encontrados",
        f"{len(df_filtrado):,}"
    )

with col2:
    if columnas["programa"]:
        cantidad = df_filtrado[columnas["programa"]].nunique()
    else:
        cantidad = 0

    st.metric("Programas académicos", cantidad)

with col3:
    if columnas["matricula"] and not df_filtrado.empty:
        promedio = df_filtrado[columnas["matricula"]].mean()
        st.metric("Matrícula promedio", f"${promedio:,.0f}")
    else:
        st.metric("Matrícula promedio", "N/D")


st.markdown("---")


# ==========================================
# CONFIGURACIÓN DE GRÁFICOS
# ==========================================

def configurar_grafico(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor=OSCURO,
        plot_bgcolor="#303642",
        font=dict(
            color=GRIS,
            family="Arial",
            size=12
        ),
        title_font=dict(
            color=TURQUESA,
            size=20
        ),
        margin=dict(l=30, r=30, t=60, b=40),
        legend_title_text=""
    )

    return fig


def mostrar_descripcion(texto):

    st.markdown(
        f'<div class="descripcion">{texto}</div>',
        unsafe_allow_html=True
    )


# ==========================================
# PESTAÑAS
# ==========================================

p1, p2, p3, p4, p5 = st.tabs([
    "🎓 Programa",
    "💰 Nivel de ingresos",
    "📈 Ingreso máximo",
    "💳 Valor matrícula",
    "📊 Valor SMLMV"
])


# ==========================================
# PESTAÑA 1 - PROGRAMA
# ==========================================

with p1:

    st.subheader("Distribución por programa académico")

    if columnas["programa"] and not df_filtrado.empty:

        datos = (
            df_filtrado[columnas["programa"]]
            .value_counts()
            .reset_index()
        )

        datos.columns = ["Programa", "Cantidad"]

        fig = px.bar(
            datos,
            x="Programa",
            y="Cantidad",
            color="Cantidad",
            color_continuous_scale=[TURQUESA, ROSA],
            text="Cantidad",
            title="Cantidad de registros por programa"
        )

        fig.update_traces(
            textposition="outside",
            marker_line_width=0
        )

        fig.update_layout(
            xaxis_tickangle=-35,
            coloraxis_showscale=False
        )

        st.plotly_chart(
            configurar_grafico(fig),
            use_container_width=True
        )

        mostrar_descripcion(
            "El programa académico permite identificar la distribución "
            "de los registros entre las diferentes ofertas académicas. "
            "Este análisis facilita reconocer los programas con mayor "
            "representación dentro de la información de matrículas."
        )

    else:
        st.warning("No hay información disponible para esta categoría.")


# ==========================================
# PESTAÑA 2 - NIVEL DE INGRESOS
# ==========================================

with p2:

    st.subheader("Análisis del nivel de ingresos")

    if columnas["ingreso"] and not df_filtrado.empty:

        datos = (
            df_filtrado[columnas["ingreso"]]
            .value_counts()
            .reset_index()
        )

        datos.columns = ["Nivel de ingresos", "Cantidad"]

        fig = px.pie(
            datos,
            names="Nivel de ingresos",
            values="Cantidad",
            hole=0.55,
            color_discrete_sequence=[
                TURQUESA,
                ROSA,
                GRIS,
                "#526078"
            ],
            title="Distribución de los niveles de ingresos"
        )

        fig.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )

        st.plotly_chart(
            configurar_grafico(fig),
            use_container_width=True
        )

        mostrar_descripcion(
            "Esta categoría permite examinar cómo se distribuyen los "
            "registros según los niveles de ingresos. Su visualización "
            "ayuda a identificar la participación de cada segmento "
            "en la información analizada."
        )

    else:
        st.warning("No hay información disponible para esta categoría.")


# ==========================================
# PESTAÑA 3 - INGRESO MÁXIMO
# ==========================================

with p3:

    st.subheader("Comportamiento del ingreso máximo")

    if columnas["ingreso_maximo"] and not df_filtrado.empty:

        datos = (
            df_filtrado[columnas["ingreso_maximo"]]
            .value_counts()
            .sort_index()
            .reset_index()
        )

        datos.columns = ["Ingreso máximo", "Cantidad"]

        fig = px.line(
            datos,
            x="Ingreso máximo",
            y="Cantidad",
            markers=True,
            title="Distribución del nivel de ingreso máximo"
        )

        fig.update_traces(
            line=dict(color=TURQUESA, width=3),
            marker=dict(color=ROSA, size=10)
        )

        st.plotly_chart(
            configurar_grafico(fig),
            use_container_width=True
        )

        mostrar_descripcion(
            "El nivel de ingreso máximo permite observar los valores "
            "superiores asociados a los registros académicos. Su "
            "comportamiento facilita comparar los diferentes niveles "
            "y comprender su distribución."
        )

    else:
        st.warning("No hay información disponible para esta categoría.")


# ==========================================
# PESTAÑA 4 - VALOR MATRÍCULA
# ==========================================

with p4:

    st.subheader("Análisis del valor de matrícula")

    if columnas["matricula"] and not df_filtrado.empty:

        datos = df_filtrado[columnas["matricula"]].dropna()

        if not datos.empty:

            fig = go.Figure()

            fig.add_trace(
                go.Histogram(
                    x=datos,
                    marker_color=TURQUESA,
                    opacity=0.85,
                    name="Valor matrícula"
                )
            )

            fig.update_layout(
                title="Distribución de los valores de matrícula",
                xaxis_title="Valor de matrícula ($)",
                yaxis_title="Frecuencia",
                bargap=0.12
            )

            st.plotly_chart(
                configurar_grafico(fig),
                use_container_width=True
            )

            mostrar_descripcion(
                "El valor de matrícula representa el componente económico "
                "de la oferta académica. Su distribución permite reconocer "
                "la concentración de valores y analizar las diferencias "
                "entre los registros disponibles."
            )

        else:
            st.warning("No hay valores de matrícula disponibles.")

    else:
        st.warning("No hay información disponible para esta categoría.")


# ==========================================
# PESTAÑA 5 - VALOR SMLMV
# ==========================================

with p5:

    st.subheader("Análisis del valor en SMLMV")

    if columnas["smlmv"] and not df_filtrado.empty:

        datos = df_filtrado[columnas["smlmv"]].dropna()

        if not datos.empty:

            fig = px.box(
                y=datos,
                points="all",
                title="Distribución de los valores expresados en SMLMV"
            )

            fig.update_traces(
                marker_color=ROSA,
                line_color=TURQUESA,
                fillcolor=TURQUESA
            )

            fig.update_layout(
                yaxis_title="Valor en SMLMV",
                xaxis_title=""
            )

            st.plotly_chart(
                configurar_grafico(fig),
                use_container_width=True
            )

            mostrar_descripcion(
                "El SMLMV permite expresar los valores de matrícula "
                "en relación con el salario mínimo legal mensual vigente. "
                "Esta perspectiva facilita interpretar la magnitud "
                "económica de los valores registrados."
            )

        else:
            st.warning("No hay valores SMLMV disponibles.")

    else:
        st.warning("No hay información disponible para esta categoría.")


# ==========================================
# TABLA ÚNICA - INICIALMENTE OCULTA
# ==========================================

st.markdown("---")

st.subheader("📋 Consulta de registros")

mostrar_tabla = st.checkbox(
    "Mostrar tabla de datos",
    value=False,
    key="mostrar_tabla"
)

if mostrar_tabla:

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True,
        height=450
    )

    st.caption(
        f"Visualizando {len(df_filtrado):,} registros "
        f"de {len(df):,} registros originales."
    )


# ==========================================
# PIE DE PÁGINA
# ==========================================

st.markdown("---")

st.markdown(
    f"""
    <div style="text-align:center; padding:15px;">
        <span style="color:{TURQUESA}; font-weight:bold;">
            DASHBOARD DE MATRÍCULAS
        </span>
        <br>
        <span style="color:{GRIS}; font-size:12px;">
            Universidad Colegio Mayor de Cundinamarca |
            Análisis de información académica
        </span>
    </div>
    """,
    unsafe_allow_html=True
)
