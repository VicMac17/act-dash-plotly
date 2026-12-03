import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# =============================================================================
# 1. Carga y preparación de los datos
# =============================================================================
df = pd.read_csv("reservations.csv")

df["booking_date"] = pd.to_datetime(df["booking_date"])
df["checkin_date"] = pd.to_datetime(df["checkin_date"])
df["checkout_date"] = pd.to_datetime(df["checkout_date"])
df["cancellation_date"] = pd.to_datetime(df["cancellation_date"])

df["mes"] = df["checkin_date"].dt.to_period("M").astype(str)
estancias = df[df["booking_status"] == "Checked-Out"].copy()

# =============================================================================
# 2. Esquemas de color y plantilla global
# =============================================================================
monocromatico = ["#DBEAFE", "#93C5FD", "#60A5FA", "#2563EB", "#1E3A8A"]
complementario = ["#2864A0", "#D98C3F"]
triadico = ["#35699D", "#9D3569", "#699D35"]
categorico = ["#2864A0", "#D98C3F", "#699D35", "#9D3569"]

colores_estado = {
    "Checked-Out": "#699D35",
    "Cancelled": "#9D3569",
    "No-Show": "#35699D",
}

colores_segmento = {
    "Corporate Transient": categorico[0],
    "Group / Conference": categorico[1],
    "Leisure Transient": categorico[2],
    "Weekend Getaway": categorico[3],
}

px.defaults.template = "plotly_white"

# =============================================================================
# 3. Funciones generadoras de las 10 gráficas
# =============================================================================
def crear_fig1():
    canales = df["booking_channel"].value_counts().reset_index()
    canales.columns = ["Canal", "Reservaciones"]
    fig = px.bar(
        canales,
        x="Canal",
        y="Reservaciones",
        color="Reservaciones",
        color_continuous_scale=monocromatico,
        text="Reservaciones",
        title="Gráfica 1. Reservaciones por canal de venta",
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(coloraxis_showscale=False)
    return fig


def crear_fig2():
    estados = df["booking_status"].value_counts().reset_index()
    estados.columns = ["Estado", "Reservaciones"]
    fig = px.pie(
        estados,
        names="Estado",
        values="Reservaciones",
        color="Estado",
        color_discrete_map=colores_estado,
        hole=0.4,
        title="Gráfica 2. Distribución de estados de reservación",
    )
    fig.update_traces(textinfo="percent+label")
    return fig


def crear_fig3():
    mensual = df.groupby("mes").size().reset_index(name="Reservaciones")
    fig = px.line(
        mensual,
        x="mes",
        y="Reservaciones",
        markers=True,
        color_discrete_sequence=["#2563EB"],
        title="Gráfica 3. Cantidad de reservaciones por mes",
        labels={"mes": "Mes de llegada"},
    )
    fig.add_annotation(
        x="2026-07",
        y=316,
        text="Mayor demanda",
        showarrow=True,
        arrowhead=2,
        ay=-40,
    )
    return fig


def crear_fig4():
    mediana_lead = df["lead_time_days"].median()
    fig = px.histogram(
        df,
        x="lead_time_days",
        nbins=30,
        marginal="rug",
        color_discrete_sequence=["#2864A0"],
        title="Gráfica 4. Distribución de días de anticipación",
        labels={"lead_time_days": "Días de anticipación"},
    )
    fig.add_vline(
        x=mediana_lead,
        line_dash="dash",
        line_color="#D98C3F",
        annotation_text=f"Mediana: {mediana_lead:.0f} días",
    )
    fig.update_yaxes(title_text="Reservaciones", row=1, col=1)
    return fig


def crear_fig5():
    fig = px.box(
        estancias,
        x="room_type_id",
        y="adr_gbp",
        color_discrete_sequence=["#2563EB"],
        points="outliers",
        title="Gráfica 5. Tarifas por tipo de habitación",
        labels={
            "room_type_id": "Tipo de habitación",
            "adr_gbp": "Tarifa por noche (GBP)",
        },
    )
    return fig


def crear_fig6():
    fig = px.scatter(
        estancias,
        x="nights_stayed",
        y="net_room_revenue_gbp",
        color="adr_gbp",
        color_continuous_scale=monocromatico,
        opacity=0.6,
        hover_data=["property_id", "room_type_id"],
        title="Gráfica 6. Relación entre noches de estancia e ingresos",
        labels={
            "nights_stayed": "Noches de estancia",
            "net_room_revenue_gbp": "Ingreso neto (GBP)",
            "adr_gbp": "Tarifa (GBP)",
        },
    )
    return fig


def crear_fig7():
    tabla = pd.crosstab(df["booking_channel"], df["room_type_id"])
    fig = px.imshow(
        tabla,
        text_auto=True,
        aspect="auto",
        color_continuous_scale=monocromatico,
        title="Gráfica 7. Reservaciones por canal y tipo de habitación",
        labels={
            "x": "Tipo de habitación",
            "y": "Canal de venta",
            "color": "Reservaciones",
        },
    )
    return fig


def crear_fig8():
    ingresos_segmentos = (
        estancias.groupby(["market_segment", "booking_channel"])["net_room_revenue_gbp"]
        .sum()
        .reset_index()
    )
    fig = px.treemap(
        ingresos_segmentos,
        path=["market_segment", "booking_channel"],
        values="net_room_revenue_gbp",
        color="market_segment",
        color_discrete_map=colores_segmento,
        title="Gráfica 8. Ingresos por segmento y canal de venta",
        labels={"net_room_revenue_gbp": "Ingreso neto (GBP)"},
    )
    fig.update_traces(textinfo="label+value")
    return fig


def crear_fig9():
    comparacion = df[df["booking_status"].isin(["Checked-Out", "Cancelled"])]
    fig = px.violin(
        comparacion,
        x="booking_status",
        y="lead_time_days",
        color="booking_status",
        box=True,
        points=False,
        color_discrete_map={
            "Checked-Out": complementario[0],
            "Cancelled": complementario[1],
        },
        title="Gráfica 9. Anticipación de reservaciones completadas y canceladas",
        labels={
            "booking_status": "Estado de reservación",
            "lead_time_days": "Días de anticipación",
        },
    )
    fig.update_layout(showlegend=False)
    return fig


def crear_fig10():
    ingresos_mensuales = (
        estancias.groupby(["mes", "market_segment"])["net_room_revenue_gbp"]
        .sum()
        .reset_index()
    )
    fig = px.area(
        ingresos_mensuales,
        x="mes",
        y="net_room_revenue_gbp",
        color="market_segment",
        color_discrete_map=colores_segmento,
        title="Gráfica 10. Evolución mensual de ingresos por segmento",
        labels={
            "mes": "Mes de llegada",
            "net_room_revenue_gbp": "Ingresos netos (GBP)",
            "market_segment": "Segmento",
        },
    )
    return fig


# =============================================================================
# 4. Catálogo de gráficas y descripciones en Markdown
# =============================================================================
GRAFICAS = {
    "fig1": {
        "label": "1. Reservaciones por canal de venta (Barras)",
        "func": crear_fig1,
        "descripcion": """
### Descripción e interpretación
Gráfica de barras que permite identificar cuáles son los canales más utilizados por los clientes para realizar sus reservaciones.

* El canal más utilizado es **Corporate GDS**, con **1,281 reservaciones**, seguido por **Direct Website** con **1,234 reservaciones**.
* Por otro lado, el canal menos utilizado es **Phone / Walk-In**, con **323 reservaciones**.
* Esto permite identificar los canales que tienen mayor importancia para los hoteles en términos de volumen de reservaciones.
        """,
    },
    "fig2": {
        "label": "2. Distribución de estados de reservación (Dona)",
        "func": crear_fig2,
        "descripcion": """
### Descripción e interpretación
Gráfica de dona que muestra el porcentaje de reservaciones completadas, canceladas y aquellas en las que el cliente no se presentó.

* El **80.54%** de las reservaciones fueron completadas (`Checked-Out`), el **16.88%** fueron canceladas (`Cancelled`) y el **2.58%** corresponde a clientes que no se presentaron (`No-Show`).
* Aunque la mayoría completa su estancia, las cancelaciones representan un porcentaje considerable que los hoteles deben tomar en cuenta para planificar su disponibilidad.
        """,
    },
    "fig3": {
        "label": "3. Cantidad de reservaciones por mes (Líneas)",
        "func": crear_fig3,
        "descripcion": """
### Descripción e interpretación
Gráfica de líneas que permite observar cómo cambia la cantidad de reservaciones a lo largo del tiempo e identificar los meses de mayor demanda.

* **Julio de 2026** fue el mes con mayor cantidad de reservaciones (**316 registros**), seguido por **julio de 2025** (**308**).
* **Febrero de 2026** presentó la menor cantidad de reservaciones (**150 registros**).
* Durante los meses de verano existe una mayor demanda dentro del periodo analizado; la anotación resalta el punto máximo.
        """,
    },
    "fig4": {
        "label": "4. Distribución de días de anticipación (Histograma)",
        "func": crear_fig4,
        "descripcion": """
### Descripción e interpretación
Histograma con gráfico marginal (*rug*) y línea de mediana que muestra con cuántos días de anticipación realizan sus reservaciones los clientes.

* La mayoría de los clientes reserva con pocos días de anticipación: la **mediana es de 13 días** y aproximadamente el **75.7%** reserva con 30 días o menos.
* También existen reservaciones con hasta **180 días** de anticipación, aunque son poco frecuentes.
        """,
    },
    "fig5": {
        "label": "5. Tarifas por tipo de habitación (Caja y bigotes)",
        "func": crear_fig5,
        "descripcion": """
### Descripción e interpretación
Diagrama de caja que compara las tarifas por noche (`adr_gbp`) de los diferentes tipos de habitaciones en reservaciones completadas.

* Las habitaciones **RM-STE** presentan las tarifas más elevadas, con una mediana de **484.51 GBP** por noche.
* Las habitaciones **RM-STD** presentan una mediana de **176.59 GBP** por noche.
* La visualización evidencia la dispersión de precios por categoría y permite detectar valores atípicos.
        """,
    },
    "fig6": {
        "label": "6. Relación entre noches e ingresos (Dispersión)",
        "func": crear_fig6,
        "descripcion": """
### Descripción e interpretación
Gráfica de dispersión que analiza la relación entre la duración de las estancias y los ingresos netos generados, codificando la tarifa diaria con color.

* Se observa una **relación positiva** entre las noches de estancia y los ingresos netos.
* Sin embargo, la tarifa por noche también influye: dos clientes con la misma cantidad de noches pueden generar ingresos muy distintos según el tipo de habitación y la propiedad.
        """,
    },
    "fig7": {
        "label": "7. Reservaciones por canal y habitación (Mapa de calor)",
        "func": crear_fig7,
        "descripcion": """
### Descripción e interpretación
Mapa de calor que compara el volumen de reservaciones entre cada canal de venta y cada tipo de habitación.

* Los colores más oscuros representan una mayor cantidad de reservaciones.
* La combinación más frecuente corresponde a habitaciones **RM-STD** reservadas mediante **Direct Website**, con **384 reservaciones**.
* En general, las habitaciones **RM-STD** son las más solicitadas en todos los canales de venta.
        """,
    },
    "fig8": {
        "label": "8. Ingresos por segmento y canal de venta (Treemap)",
        "func": crear_fig8,
        "descripcion": """
### Descripción e interpretación
Treemap que muestra la distribución de los ingresos netos entre los segmentos de mercado y sus canales de reservación utilizando un esquema categórico.

* **Leisure Transient** es el segmento que genera mayores ingresos, con aproximadamente **1,188,969 GBP**.
* Dentro de este segmento, **Direct Website** es el canal con mayor aportación económica (**414,972 GBP** aprox.).
        """,
    },
    "fig9": {
        "label": "9. Anticipación de completadas vs. canceladas (Violín)",
        "func": crear_fig9,
        "descripcion": """
### Descripción e interpretación
Gráfica de violín con esquema complementario que compara la distribución de los días de anticipación entre reservaciones completadas y canceladas.

* Las reservaciones canceladas tienen una mediana de **14 días** de anticipación, frente a **12 días** en las completadas.
* Debido a que ambas distribuciones son muy similares, los días de anticipación por sí solos no explican completamente las cancelaciones.
        """,
    },
    "fig10": {
        "label": "10. Evolución mensual de ingresos por segmento (Áreas)",
        "func": crear_fig10,
        "descripcion": """
### Descripción e interpretación
Gráfica de áreas apiladas que muestra la evolución de los ingresos netos mensuales y el aporte de cada segmento de mercado.

* **Julio de 2026** concentra la mayor cantidad de ingresos (**~159,211 GBP**), mientras que **febrero de 2026** presenta el mínimo (**~51,060 GBP**).
* **Leisure Transient** mantiene una participación protagónica en los ingresos a lo largo del periodo.
        """,
    },
}

# =============================================================================
# 5. Inicialización y diseño (Layout) de la aplicación Dash
# =============================================================================
app = Dash(__name__)
app.title = "Dashboard de Reservaciones Hoteleras"

app.layout = html.Div(
    style={
        "fontFamily": "Arial, sans-serif",
        "backgroundColor": "#F8FAFC",
        "minHeight": "100vh",
        "padding": "32px 16px",
    },
    children=[
        html.Div(
            style={
                "maxWidth": "1000px",
                "margin": "0 auto",
                "backgroundColor": "#FFFFFF",
                "padding": "32px",
                "borderRadius": "12px",
                "boxShadow": "0 4px 14px rgba(0, 0, 0, 0.08)",
            },
            children=[
                # Título principal
                html.H1(
                    "Panel de Reservaciones e Ingresos Hoteleros",
                    style={"color": "#1E3A8A", "marginBottom": "8px"},
                ),
                # Identificación de integrantes en Markdown después del título
                dcc.Markdown(
                    """
**Actividad: DASHboards y Plotly**  
**Integrantes:** Santiago Castellanos Saavedra (A01705501) | Víctor Manuel Macias Nina (A01711663)  
**Dataset:** Hospitality & Hotel Revenue Management (`reservations.csv`)
                    """,
                    style={"color": "#475569", "marginBottom": "24px"},
                ),
                html.Hr(style={"borderColor": "#E2E8F0", "marginBottom": "24px"}),
                # Entrada (Input): Dropdown para seleccionar la gráfica
                html.Label(
                    "Selecciona una visualización:",
                    htmlFor="selector-grafica",
                    style={
                        "fontWeight": "bold",
                        "color": "#1E293B",
                        "display": "block",
                        "marginBottom": "8px",
                    },
                ),
                dcc.Dropdown(
                    id="selector-grafica",
                    options=[
                        {"label": info["label"], "value": clave}
                        for clave, info in GRAFICAS.items()
                    ],
                    value="fig1",
                    clearable=False,
                    style={"marginBottom": "24px"},
                ),
                # Salida (Output 1): Gráfica dinámica junto con su título
                dcc.Graph(
                    id="grafica-dinamica",
                    style={"height": "520px"},
                ),
                # Salida (Output 2): Markdown con la descripción debajo del gráfico
                html.Div(
                    style={
                        "backgroundColor": "#F1F5F9",
                        "padding": "20px 24px",
                        "borderRadius": "8px",
                        "marginTop": "20px",
                        "color": "#1E293B",
                        "lineHeight": "1.6",
                    },
                    children=[
                        dcc.Markdown(id="descripcion-grafica"),
                    ],
                ),
            ],
        )
    ],
)

# =============================================================================
# 6. Callback para actualizar gráfica (Output 1) y descripción (Output 2)
# =============================================================================
@app.callback(
    Output("grafica-dinamica", "figure"),
    Output("descripcion-grafica", "children"),
    Input("selector-grafica", "value"),
)
def actualizar_dashboard(clave_seleccionada):
    elemento = GRAFICAS[clave_seleccionada]
    figura = elemento["func"]()
    descripcion = elemento["descripcion"]
    return figura, descripcion


# =============================================================================
# 7. Ejecución del servidor local
# =============================================================================
if __name__ == "__main__":
    app.run(debug=True)