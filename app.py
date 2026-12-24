import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title = "Dashboard Hotel International Minitos", layout = "wide")
st.title("Dashboard Ejecutivo - Hotel International Minitos")
st.caption("Montos en dólares (USD)")


@st.cache_data
def leer(archivo):
    return pd.read_excel(archivo)


def kpi(titulo, valor):
    st.metric(titulo, valor)


# Carga de datos
df_checkin = leer("CheckInHotel.xlsx")
df_clientes = leer("Clientes.xlsx")
df_consumo = leer("ConsumoHotel.xlsx")

# Paleta oro
ORO = ["#D4AF37", "#B8860B", "#FFD700", "#8B6914", "#E6C65C", "#C5A028", "#6B4F0F"]
px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = ORO
px.defaults.width = None

# Preparación: fechas, noches y hora de llegada
df_checkin["FechaCheckIn"] = pd.to_datetime(df_checkin["FechaCheckIn"], errors = "coerce")
df_checkin["FechaCheckOut"] = pd.to_datetime(df_checkin["FechaCheckOut"], errors = "coerce")
df_checkin["noches"] = (df_checkin["FechaCheckOut"] - df_checkin["FechaCheckIn"]).dt.days

hora = pd.to_datetime(df_checkin["HoraLlegada"], format = "%H:%M", errors = "coerce")
df_checkin["hora"] = hora.dt.hour + hora.dt.minute / 60

# Un No Show no puede consumir: se descartan sus consumos (montos en USD)
reservas_llegaron = df_checkin.loc[df_checkin["Llego"] == "Si", "ReservaID"]
df_consumo = df_consumo[df_consumo["ReservaID"].isin(reservas_llegaron)]

llegadas = df_checkin[df_checkin["Llego"] == "Si"]

gasto = df_consumo.groupby("ReservaID")["Monto"].sum().reset_index(name = "gasto_total")
df_huesped = llegadas.merge(gasto, on = "ReservaID", how = "left").fillna({"gasto_total": 0})

tabs = st.tabs(['Llegadas y No Show', 'Consumo y Huésped'])

# ===== Llegadas y No Show =====
with tabs[0]:
    st.subheader("P1 y P2. ¿Qué porcentaje de reservas llegó y cuál es el porcentaje de No Show?")
    pct_llego = (df_checkin["Llego"] == "Si").mean() * 100
    kpi("% de reservas que llegó", f"{pct_llego:.1f}%")
    kpi("% No Show", f"{100 - pct_llego:.1f}%")

    llegada = pd.DataFrame({
        "estado": ["Llegó", "No Show"],
        "porcentaje": [pct_llego, 100 - pct_llego]
    })

    fig = px.bar(
        llegada,
        x = "estado",
        y = "porcentaje",
        color = "estado",
        color_discrete_sequence = ORO[:2],
        labels = {"estado": "Estado de la reserva", "porcentaje": "Porcentaje de reservas"},
        title = "Llegadas vs No Show"
    )
    fig.update_layout(showlegend = False)

    st.plotly_chart(fig, width = 'stretch')

    st.subheader("P5. ¿Cuál es la hora promedio de llegada de los huéspedes?")
    hora_prom = llegadas["hora"].mean()
    minutos = int(round(hora_prom * 60))
    kpi("Hora promedio de llegada", f"{minutos // 60:02d}:{minutos % 60:02d}")

    fig = px.histogram(
        llegadas.dropna(subset = ["hora"]),
        x = "hora",
        nbins = 12,
        labels = {"hora": "Hora de llegada"},
        title = "Distribución de la hora de llegada"
    )
    fig.add_vline(x = hora_prom, line_dash = "dash", line_color = ORO[3], annotation_text = "Promedio")
    fig.update_layout(yaxis_title = "Frecuencia")

    st.plotly_chart(fig, width = 'stretch')

    st.subheader("P6. ¿Qué porcentaje realiza Late Check-In?")
    late = llegadas["LateCheckIn"].value_counts(normalize = True).mul(100).reset_index()
    late.columns = ["late", "porcentaje"]
    late["late"] = late["late"].map({"Si": "Late Check-In", "No": "A tiempo"})
    kpi("% Late Check-In (sobre huéspedes que llegaron)", f"{llegadas['LateCheckIn'].eq('Si').mean() * 100:.1f}%")

    fig = px.bar(
        late,
        x = "late",
        y = "porcentaje",
        color = "late",
        color_discrete_sequence = ORO[:2],
        labels = {"late": "Tipo de llegada", "porcentaje": "Porcentaje de huéspedes"},
        title = "Late Check-In"
    )
    fig.update_layout(showlegend = False)

    st.plotly_chart(fig, width = 'stretch')


# ===== Consumo y Huésped =====
with tabs[1]:
    st.header("Consumo")
    st.subheader("P7. ¿Qué categoría genera mayores ingresos?")
    ingresos_categoria = df_consumo.groupby("Categoria")["Monto"].sum().reset_index()
    ingresos_categoria = ingresos_categoria.sort_values("Monto", ascending = False)

    fig = px.bar(
        ingresos_categoria,
        x = "Categoria",
        y = "Monto",
        labels = {"Categoria": "Categoría", "Monto": "Ingresos (USD)"},
        title = "Ingresos por categoría (USD)"
    )

    st.plotly_chart(fig, width = 'stretch')

    st.subheader("P8. ¿Qué categoría es la más utilizada por los turistas?")
    uso_categoria = df_consumo.groupby("Categoria").size().reset_index(name = "consumos")
    uso_categoria = uso_categoria.sort_values("consumos", ascending = False)

    fig = px.bar(
        uso_categoria,
        x = "Categoria",
        y = "consumos",
        labels = {"Categoria": "Categoría", "consumos": "Cantidad de consumos"},
        title = "Uso por categoría"
    )

    st.plotly_chart(fig, width = 'stretch')

    st.subheader("P10. ¿Qué método de pago es el más utilizado?")
    metodo_pago = df_consumo.groupby("MetodoPago").size().reset_index(name = "usos")
    metodo_pago = metodo_pago.sort_values("usos", ascending = False)

    fig = px.bar(
        metodo_pago,
        x = "MetodoPago",
        y = "usos",
        color_discrete_sequence = ORO,
        title = "Uso por método de pago"
    )

    st.plotly_chart(fig, width = 'stretch')

    st.subheader("P11. ¿Qué categoría presenta el ticket promedio más alto?")
    ticket = df_consumo.groupby("Categoria")["Monto"].mean().reset_index()
    ticket = ticket.sort_values("Monto", ascending = False)

    fig = px.bar(
        ticket,
        x = "Categoria",
        y = "Monto",
        labels = {"Categoria": "Categoría", "Monto": "Ticket promedio (USD)"},
        title = "Ticket promedio por categoría (USD)"
    )

    st.plotly_chart(fig, width = 'stretch')

    st.header("Huésped")
    st.subheader("P12. ¿Existe relación entre la cantidad de noches y el gasto total del huésped?")
    kpi("Correlación noches vs gasto total", f"{df_huesped['noches'].corr(df_huesped['gasto_total']):.2f}")

    fig = px.scatter(
        df_huesped,
        x = "noches",
        y = "gasto_total",
        color_discrete_sequence = ORO,
        labels = {"noches": "Noches", "gasto_total": "Gasto total (USD)"},
        title = "Noches de estadía vs gasto total (USD)"
    )

    st.plotly_chart(fig, width = 'stretch')
