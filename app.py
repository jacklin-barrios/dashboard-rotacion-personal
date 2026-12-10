# =============================================================
# app.py - VERSIÓN 5: filtros + exploración + visualizaciones + validación estadística
# Dashboard: Rotación de personal (IBM HR Analytics - Dataset D)
# Autora: Jacklin Barrios Jiménez - UNAD - Curso 203008069
# =============================================================

# ---------- 1) LIBRERÍAS ----------
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt     # gráficos (igual que en la Tarea 3)
import seaborn as sns               # gráficos estadísticos (igual que en la Tarea 3)
from scipy import stats             # pruebas estadísticas (igual que en la Tarea 3)

# ---------- 2) CONFIGURACIÓN DE LA PÁGINA ----------
st.set_page_config(
    page_title="Dashboard Rotación de Personal",
    page_icon="👥",
    layout="wide",
)

# ---------- 3) CARGA Y PREPARACIÓN DE LOS DATOS ----------
# Se repite la misma limpieza de la Tarea 3 (Parte 0 y Parte 2)
# para que el dashboard muestre exactamente los mismos resultados.
@st.cache_data
def cargar_datos():
    df = pd.read_csv("WA_Fn-UseC_-HR-Employee-Attrition.csv")

    # a) Se eliminan las columnas constantes y el identificador (Tarea 3, Parte 0)
    df = df.drop(columns=["EmployeeCount", "StandardHours", "Over18", "EmployeeNumber"])

    # b) Grupos de edad con los mismos cortes de la Tarea 3 (Parte 2.1)
    df["GrupoEdad"] = pd.cut(
        df["Age"],
        bins=[17, 29, 39, 49, 60],
        labels=["18-29 Joven", "30-39 Adulto joven", "40-49 Adulto medio", "50-60 Adulto mayor"],
    )

    # c) Rotación codificada: 1 = se fue, 0 = permanece (Tarea 3, Parte 2.4)
    df["Attrition_cod"] = (df["Attrition"] == "Yes").astype(int)
    return df

df = cargar_datos()

# ---------- 3b) PRUEBAS ESTADÍSTICAS DE LA TAREA 3 (Parte 1.5) ----------
# Se calculan UNA vez sobre los 1470 empleados (dataset completo), exactamente
# como en la Tarea 3. Por eso NO cambian con los filtros.
@st.cache_data
def pruebas_estadisticas(df):
    # Prueba t de Welch: ingreso mensual de quienes se fueron vs. quienes se quedaron
    ingreso_si = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"]
    ingreso_no = df.loc[df["Attrition"] == "No", "MonthlyIncome"]
    t_stat, p_t = stats.ttest_ind(ingreso_si, ingreso_no, equal_var=False)

    # Chi-cuadrado: ¿horas extra y rotación están asociadas?
    tabla = pd.crosstab(df["OverTime"], df["Attrition"])
    chi2, p_chi, gl, _ = stats.chi2_contingency(tabla)
    tasa_ot = df.groupby("OverTime")["Attrition_cod"].mean() * 100

    return {
        "media_si": ingreso_si.mean(), "media_no": ingreso_no.mean(),
        "t": t_stat, "p_t": p_t,
        "chi2": chi2, "gl": gl, "p_chi": p_chi, "tabla": tabla,
        "tasa_ot_si": tasa_ot["Yes"], "tasa_ot_no": tasa_ot["No"],
    }

res = pruebas_estadisticas(df)

# Traducciones para mostrar al usuario (los datos originales NO se modifican)
NOMBRES_DEPTO = {
    "Sales": "Ventas",
    "Research & Development": "Investigación y Desarrollo",
    "Human Resources": "Recursos Humanos",
}
NOMBRES_SI_NO = {"Yes": "Sí", "No": "No"}

# Colores de la Tarea 3: azul = se queda, rojo = se va
COLORES_ROTACION = {"Se quedó": "#2980b9", "Se fue": "#c0392b"}
NOMBRES_ROTACION = {"No": "Se quedó", "Yes": "Se fue"}
sns.set_theme(style="whitegrid")

# ---------- 4) BARRA LATERAL CON FILTROS ----------
with st.sidebar:
    st.header("🔎 Filtros")
    st.caption("Todos los números y gráficos del tablero se actualizan según lo que elija aquí.")

    # a) Filtro CATEGÓRICO 1: departamento (st.multiselect permite elegir varios)
    deptos_elegidos = st.multiselect(
        "Departamento",
        options=sorted(df["Department"].unique()),
        default=sorted(df["Department"].unique()),      # por defecto: todos
        format_func=lambda x: NOMBRES_DEPTO[x],         # muestra el nombre en español
    )

    # b) Filtro CATEGÓRICO 2: horas extra
    horas_extra_elegidas = st.multiselect(
        "¿Trabaja horas extra?",
        options=["Yes", "No"],
        default=["Yes", "No"],
        format_func=lambda x: NOMBRES_SI_NO[x],
    )

    # c) Filtro NUMÉRICO 1: rango de edad (st.slider con dos extremos)
    edad_min, edad_max = int(df["Age"].min()), int(df["Age"].max())
    rango_edad = st.slider(
        "Edad (años)",
        min_value=edad_min, max_value=edad_max,
        value=(edad_min, edad_max),                      # por defecto: todo el rango
    )

    # d) Filtro NUMÉRICO 2: rango de ingreso mensual
    # Se redondean los extremos a múltiplos de 500 (1009 -> 1000 y 19999 -> 20000)
    ing_min = int(df["MonthlyIncome"].min() // 500 * 500)
    ing_max = int(-(-df["MonthlyIncome"].max() // 500) * 500)
    rango_ingreso = st.slider(
        "Ingreso mensual (USD)",
        min_value=ing_min, max_value=ing_max,
        value=(ing_min, ing_max),
        step=500,
    )

# ---------- 5) APLICACIÓN DE LOS FILTROS ----------
# Se conservan solo las filas que cumplen TODAS las condiciones (&).
df_filtrado = df[
    df["Department"].isin(deptos_elegidos)
    & df["OverTime"].isin(horas_extra_elegidas)
    & df["Age"].between(rango_edad[0], rango_edad[1])
    & df["MonthlyIncome"].between(rango_ingreso[0], rango_ingreso[1])
]

# ---------- 6) ENCABEZADO ----------
st.title("👥 ¿Quiénes dejan la empresa y qué los caracteriza?")
st.markdown(
    "#### Dashboard de rotación de personal · *IBM HR Analytics Employee Attrition & Performance*"
)
st.caption(
    "Programación para el análisis de datos (203008069) · UNAD · "
    "Tarea 4 – Comunicación de resultados · Jacklin Barrios Jiménez"
)

# Datos clave calculados desde el dataset (no escritos a mano)
total = len(df)
se_fueron = int(df["Attrition_cod"].sum())
tasa = df["Attrition_cod"].mean() * 100

st.info(
    f"**En resumen:** de **{total}** empleados analizados, **{se_fueron}** dejaron la empresa. "
    f"Es decir, **{tasa:.1f} %**, aproximadamente **1 de cada 6**. "
    "Este tablero muestra quiénes son y en qué se diferencian de quienes se quedan."
)

# ---------- 7) DESCRIPCIÓN DEL DATASET ----------
with st.expander("📄 ¿Qué datos se analizaron? (clic para ver)", expanded=False):
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown(
            f"""
**Fuente:** IBM Data Scientists, publicado en Kaggle (Dataset D del curso).

**Qué contiene:** información de **{total} empleados** de una empresa
**ficticia**, creada por IBM con fines educativos. Cada fila es una persona.

**Qué se sabe de cada empleado:**
- Datos personales: edad, género, estado civil.
- Datos del trabajo: departamento, cargo, nivel, horas extra, viajes.
- Salario: ingreso mensual y aumentos.
- Satisfacción: con el trabajo, el ambiente y el balance vida-trabajo.
- **Si dejó la empresa o no** (la variable principal del análisis).
"""
        )

    with col_b:
        st.markdown(
            """
**Variables principales de este tablero:**

| Variable | Qué mide |
|---|---|
| ¿Dejó la empresa? | Sí / No |
| Ingreso mensual | Salario en dólares (USD) |
| Edad | Años del empleado |
| Horas extra | Si trabaja horas extra (Sí / No) |
| Departamento | Ventas, Investigación y Desarrollo o Recursos Humanos |

**Limitaciones:** los datos son una "fotografía" de un solo momento
(no hay fechas), no incluyen ubicación geográfica y la empresa no es real.
"""
        )

# ---------- 8) CONTROL: ¿QUEDAN DATOS DESPUÉS DE FILTRAR? ----------
# Si el usuario deja un filtro vacío, no hay datos: se avisa y se detiene la app.
if df_filtrado.empty:
    st.warning("⚠️ No hay empleados que cumplan todos los filtros. Amplíe su selección en la barra lateral.")
    st.stop()

# ---------- 9) SECCIÓN: EXPLORACIÓN DE DATOS ----------
st.divider()
st.header("📊 Exploración de datos")
st.caption(
    f"Resultados para los **{len(df_filtrado)}** empleados que cumplen los filtros "
    f"(de {total} en total)."
)

# a) Cálculo de las métricas SOBRE LOS DATOS FILTRADOS
n_filtrado = len(df_filtrado)
n_se_fueron = int(df_filtrado["Attrition_cod"].sum())
tasa_filtrada = df_filtrado["Attrition_cod"].mean() * 100
ingreso_media = df_filtrado["MonthlyIncome"].mean()
ingreso_desv = df_filtrado["MonthlyIncome"].std()    # desviación estándar (igual que .describe() en la Tarea 3)
edad_media = df_filtrado["Age"].mean()
edad_desv = df_filtrado["Age"].std()

# Con un solo empleado no se puede calcular la desviación estándar (resultado NaN)
def mostrar(valor, formato):
    return "—" if pd.isna(valor) else formato.format(valor)

# b) Fila 1 de métricas: conteos y tasa de rotación
c1, c2, c3 = st.columns(3)
c1.metric("👥 Empleados seleccionados", n_filtrado)
c2.metric("🚪 Dejaron la empresa", n_se_fueron)
# La diferencia con toda la empresa solo se muestra si hay alguna diferencia
diferencia = tasa_filtrada - tasa
c3.metric(
    "📉 Tasa de rotación",
    f"{tasa_filtrada:.1f} %",
    delta=f"{diferencia:+.1f} puntos vs. toda la empresa" if abs(diferencia) >= 0.05 else None,
    delta_color="inverse",        # rojo si SUBE (malo), verde si BAJA (bueno)
    help=f"Porcentaje de empleados del grupo seleccionado que se fueron. En toda la empresa es {tasa:.1f} %.",
)

# c) Fila 2 de métricas: media y desviación estándar de las dos variables numéricas
c4, c5, c6, c7 = st.columns(4)
c4.metric("💵 Ingreso mensual promedio", mostrar(ingreso_media, "{:,.0f} USD"))
c5.metric(
    "↔️ Desv. estándar ingreso",
    mostrar(ingreso_desv, "{:,.0f} USD"),
    help="Indica qué tan distintos son los salarios entre sí: cuanto más alto, más desiguales.",
)
c6.metric("🎂 Edad promedio", mostrar(edad_media, "{:.1f} años"))
c7.metric(
    "↔️ Desv. estándar edad",
    mostrar(edad_desv, "{:.1f} años"),
    help="Indica qué tan distintas son las edades entre sí: cuanto más alto, más variado el grupo.",
)

# d) Tabla filtrable con nombres de columnas en español
st.subheader("Detalle de empleados")
tabla = pd.DataFrame({
    "Edad": df_filtrado["Age"],
    "Grupo de edad": df_filtrado["GrupoEdad"],
    "Departamento": df_filtrado["Department"].map(NOMBRES_DEPTO),
    "Cargo": df_filtrado["JobRole"],
    "Horas extra": df_filtrado["OverTime"].map(NOMBRES_SI_NO),
    "Ingreso mensual (USD)": df_filtrado["MonthlyIncome"],
    "Años en la empresa": df_filtrado["YearsAtCompany"],
    "¿Dejó la empresa?": df_filtrado["Attrition"].map(NOMBRES_SI_NO),
})
st.dataframe(tabla, hide_index=True, width="stretch", height=300)
st.caption("Puede ordenar la tabla haciendo clic en el nombre de una columna.")

# ---------- 10) SECCIÓN: VISUALIZACIONES ----------
# Son los gráficos 2, 7 y 8 de la Tarea 3 (Parte 3), ahora con los datos FILTRADOS
# y con títulos y etiquetas en lenguaje no técnico.
st.divider()
st.header("📈 Visualizaciones")
st.caption("Los tres gráficos usan solo los empleados que cumplen los filtros de la barra lateral.")

# Columna con la rotación en palabras, para leyendas y ejes comprensibles
df_graf = df_filtrado.copy()
df_graf["Rotación"] = df_graf["Attrition"].map(NOMBRES_ROTACION)
orden_rotacion = [r for r in ["Se quedó", "Se fue"] if r in df_graf["Rotación"].unique()]

col_g1, col_g2 = st.columns(2)

# ----- Gráfico 1 (Tarea 3, Gráfico 2): boxplot del ingreso según rotación -----
with col_g1:
    st.subheader("💵 ¿Ganan menos quienes se van?")
    fig1, ax1 = plt.subplots(figsize=(7, 5))
    sns.boxplot(
        data=df_graf, x="Rotación", y="MonthlyIncome", hue="Rotación",
        order=orden_rotacion, palette=COLORES_ROTACION, legend=False,
        showmeans=True,
        meanprops={"marker": "D", "markerfacecolor": "white", "markeredgecolor": "black"},
        ax=ax1,
    )
    ax1.set_title("Ingreso mensual de quienes se quedaron y quienes se fueron")
    ax1.set_xlabel("")
    ax1.set_ylabel("Ingreso mensual (USD)")
    st.pyplot(fig1)
    plt.close(fig1)          # libera memoria
    st.caption(
        "Cada caja muestra dónde está la mitad central de los salarios; la línea del medio es el salario "
        "típico (mediana) y el rombo ◆ es el promedio. Los puntos sueltos son salarios muy altos (directivos)."
    )

# ----- Gráfico 2 (Tarea 3, Gráfico 7): tasa de rotación por departamento y horas extra -----
with col_g2:
    st.subheader("⏰ ¿Influyen las horas extra?")
    tasa_dep_ot = (
        df_graf.groupby(["Department", "OverTime"])["Attrition_cod"].mean() * 100
    ).reset_index(name="TasaRotacion")
    tasa_dep_ot["Departamento"] = tasa_dep_ot["Department"].map(NOMBRES_DEPTO)
    tasa_dep_ot["Horas extra"] = tasa_dep_ot["OverTime"].map(NOMBRES_SI_NO)

    fig2, ax2 = plt.subplots(figsize=(7, 5))
    sns.barplot(
        data=tasa_dep_ot, x="Departamento", y="TasaRotacion", hue="Horas extra",
        hue_order=[h for h in ["No", "Sí"] if h in tasa_dep_ot["Horas extra"].unique()],
        palette={"No": "#95a5a6", "Sí": "#e67e22"}, ax=ax2,
    )
    for barras in ax2.containers:                       # porcentaje encima de cada barra
        ax2.bar_label(barras, fmt="%.1f%%", padding=3, fontsize=9)
    ax2.axhline(tasa, ls="--", c="red", lw=1, label=f"Toda la empresa ({tasa:.1f} %)")
    ax2.set_title("Porcentaje de empleados que se fueron, por departamento")
    ax2.set_xlabel("")
    ax2.set_ylabel("Se fueron (%)")
    ax2.set_ylim(0, max(tasa_dep_ot["TasaRotacion"].max(), tasa) * 1.2 + 1)
    ax2.legend(title="¿Hace horas extra?")
    st.pyplot(fig2)
    plt.close(fig2)
    st.caption(
        "Barras naranjas: empleados que hacen horas extra. Barras grises: los que no. "
        "La línea roja punteada es el porcentaje de toda la empresa."
    )

# ----- Gráfico 3 (Tarea 3, Gráfico 8): edad vs. ingreso, color = rotación -----
st.subheader("🎯 ¿Quiénes se van? Edad, salario y antigüedad")
fig3, ax3 = plt.subplots(figsize=(12, 5.5))
sns.scatterplot(
    data=df_graf, x="Age", y="MonthlyIncome", hue="Rotación", hue_order=orden_rotacion,
    size="YearsAtCompany", sizes=(10, 250), alpha=0.55, palette=COLORES_ROTACION, ax=ax3,
)
ax3.set_title("Cada punto es un empleado: color = si se fue o se quedó; tamaño = años en la empresa")
ax3.set_xlabel("Edad (años)")
ax3.set_ylabel("Ingreso mensual (USD)")
# Leyenda en español fuera del gráfico
handles, labels = ax3.get_legend_handles_labels()
labels = ["Rotación" if l == "Rotación" else "Años en la empresa" if l == "YearsAtCompany" else l for l in labels]
ax3.legend(handles, labels, bbox_to_anchor=(1.02, 1), loc="upper left")
st.pyplot(fig3)
plt.close(fig3)
st.caption(
    "Con todos los empleados, los puntos rojos (se fueron) se concentran abajo a la izquierda: "
    "personas jóvenes, con salarios bajos y pocos años en la empresa (puntos pequeños)."
)

# ---------- 11) SECCIÓN: VALIDACIÓN ESTADÍSTICA ----------
st.divider()
st.header("🧪 Validación estadística: ¿las diferencias son reales o pura casualidad?")
st.markdown(
    "Las diferencias que muestran los gráficos podrían deberse al azar. Para descartarlo, en la "
    "Tarea 3 se aplicaron dos pruebas estadísticas sobre **todos los empleados**. "
    "*Estos resultados no cambian con los filtros.*"
)

diferencia_usd = res["media_no"] - res["media_si"]
diferencia_pct = diferencia_usd / res["media_no"] * 100
veces = res["tasa_ot_si"] / res["tasa_ot_no"]

col_p1, col_p2 = st.columns(2)

# ----- Prueba 1: t de Student (Welch) -----
with col_p1:
    st.subheader("1️⃣ Salario y rotación")
    m1, m2 = st.columns(2)
    m1.metric("Ingreso promedio · se quedaron", f"{res['media_no']:,.0f} USD")
    m2.metric(
        "Ingreso promedio · se fueron", f"{res['media_si']:,.0f} USD",
        delta=f"-{diferencia_usd:,.0f} USD ({diferencia_pct:.0f} % menos)", delta_color="off",
    )
    if res["p_t"] < 0.05:
        st.success("✅ **Conclusión:** la diferencia de salario es real; no es producto de la casualidad.")
    st.markdown(
        f"**En palabras sencillas:** quienes dejaron la empresa ganaban, en promedio, "
        f"**{diferencia_usd:,.0f} USD menos al mes** que quienes se quedaron. "
        "Si en realidad no hubiera ninguna diferencia, sería prácticamente imposible "
        "(menos de 1 posibilidad entre mil millones) encontrar una brecha tan grande solo por azar."
    )

# ----- Prueba 2: chi-cuadrado -----
with col_p2:
    st.subheader("2️⃣ Horas extra y rotación")
    m3, m4 = st.columns(2)
    m3.metric("Se fueron · sin horas extra", f"{res['tasa_ot_no']:.1f} %")
    m4.metric(
        "Se fueron · con horas extra", f"{res['tasa_ot_si']:.1f} %",
        delta=f"casi {veces:.0f} veces más", delta_color="off",
    )
    if res["p_chi"] < 0.05:
        st.success("✅ **Conclusión:** hacer horas extra está relacionado con dejar la empresa.")
    st.markdown(
        f"**En palabras sencillas:** de cada 100 empleados que hacen horas extra, unos "
        f"**{res['tasa_ot_si']:.0f} se fueron**; entre los que no las hacen, solo unos "
        f"**{res['tasa_ot_no']:.0f}**. Esta relación es demasiado fuerte para explicarse por casualidad."
    )

# ----- Advertencia: relación no es lo mismo que causa -----
st.warning(
    "⚠️ **Importante: relación no significa causa.** Estas pruebas confirman que los grupos son "
    "distintos, pero **no demuestran** que el salario bajo o las horas extra *provoquen* la renuncia. "
    "Por ejemplo, quienes ganan menos también suelen ser más jóvenes y tener cargos de menor nivel, "
    "y cualquiera de esos factores podría influir. Para saber qué funciona, la empresa tendría que "
    "probar medidas y medir sus resultados."
)

# ----- Detalle técnico para quien lo necesite -----
with st.expander("🔬 Detalle técnico (para analistas)"):
    decision_t = "Se rechaza H₀" if res["p_t"] < 0.05 else "No se rechaza H₀"
    decision_chi = "Se rechaza H₀" if res["p_chi"] < 0.05 else "No se rechaza H₀"
    st.markdown(
        f"""
| Prueba | Variables | Estadístico | Valor p | Decisión (α = 0.05) |
|---|---|---|---|---|
| t de Student (Welch, `equal_var=False`) | `MonthlyIncome` según `Attrition` | t = {res['t']:.3f} | {res['p_t']:.3e} | {decision_t} |
| Chi-cuadrado de independencia | `OverTime` × `Attrition` | χ² = {res['chi2']:.2f} (gl = {res['gl']}) | {res['p_chi']:.3e} | {decision_chi} |

- **H₀ (prueba t):** el ingreso medio es igual en quienes rotan y quienes permanecen.
- **H₀ (chi-cuadrado):** hacer horas extra y la rotación son independientes.
- La significancia indica que la diferencia no es casual, pero **no mide su tamaño ni demuestra causalidad**.
"""
    )
    st.markdown("**Tabla de contingencia (número de empleados):**")
    st.dataframe(
        res["tabla"].rename(index=NOMBRES_SI_NO, columns=NOMBRES_ROTACION)
        .rename_axis(index="¿Horas extra?", columns="Rotación"),
    )

# ---------- 12) SECCIÓN: HALLAZGOS (narrativa para audiencia no técnica) ----------
# Responde, en orden: ¿Qué analicé? ¿Qué encontré? ¿Qué significa? ¿Qué recomendaría?
# Las cifras se calculan sobre TODOS los empleados (no cambian con los filtros).
st.divider()
st.header("💡 Hallazgos: ¿qué nos dicen los datos?")
st.caption("Resumen para la gerencia. Las cifras corresponden a todos los empleados y no cambian con los filtros.")

# Cifras de la narrativa calculadas desde los datos (Tarea 3, Partes 1.4 y 2.1)
tasa_edad = df.groupby("GrupoEdad", observed=True)["Attrition_cod"].mean() * 100
tasa_cargo = df.groupby("JobRole")["Attrition_cod"].mean() * 100
grupo_riesgo = df[(df["Department"] == "Sales") & (df["OverTime"] == "Yes") & (df["Age"].between(18, 29))]
n_riesgo, n_riesgo_fueron = len(grupo_riesgo), int(grupo_riesgo["Attrition_cod"].sum())

col_texto, col_graficos = st.columns([3, 2])

with col_texto:
    st.markdown(
        f"""
### ¿Qué analicé?
Revisé la información de **{total} empleados** de una empresa ficticia, creada por IBM con fines
educativos, para entender en qué se diferencian las personas que **dejaron la empresa** de las que
**se quedaron**. Comparé su salario, edad, horas extra, departamento y cargo.

### ¿Qué encontré?
- **{se_fueron} de los {total} empleados se fueron ({tasa:.1f} %)**, aproximadamente 1 de cada 6.
- **Salario:** quienes se fueron ganaban en promedio **{res['media_si']:,.0f} USD al mes**, frente a
  **{res['media_no']:,.0f} USD** de quienes se quedaron: unos **{diferencia_usd:,.0f} USD menos
  ({diferencia_pct:.0f} % menos)**. Esta diferencia es real y no producto de la casualidad. Sin embargo,
  el salario por sí solo no permite saber quién se irá: en todos los niveles de salario hay personas
  que se van y personas que se quedan.
- **Horas extra:** se fue el **{res['tasa_ot_si']:.1f} %** de quienes hacen horas extra, frente al
  **{res['tasa_ot_no']:.1f} %** de quienes no las hacen: casi **tres veces más**.
- **Edad:** entre los 18 y 29 años se fue el **{tasa_edad['18-29 Joven']:.1f} %**; entre los 40 y 49
  años, el **{tasa_edad['40-49 Adulto medio']:.1f} %**.
- **Ventas:** el cargo de *Sales Representative* tiene la rotación más alta
  (**{tasa_cargo['Sales Representative']:.1f} %**). Entre los empleados de 18 a 29 años del área de
  Ventas que hacen horas extra, se fueron **{n_riesgo_fueron} de {n_riesgo}
  ({n_riesgo_fueron / n_riesgo * 100:.1f} %)**. Es un grupo pequeño, así que este dato debe tomarse con cautela.

### ¿Qué significa?
La rotación no se reparte por igual: se concentra en personas jóvenes, con salarios más bajos, que
hacen horas extra, especialmente en Ventas. Las horas extra pueden ser una señal de sobrecarga de
trabajo, y los empleados jóvenes podrían estar buscando crecimiento en otro lugar. **Importante:**
estos datos muestran qué características acompañan a quienes se van, pero **no prueban que sean la
causa**. Por ejemplo, quienes ganan menos también suelen ser más jóvenes y tener cargos de menor nivel.

### ¿Qué recomendaría?
1. **Revisar las horas extra en Ventas:** redistribuir la carga en un grupo piloto y medir si su rotación baja.
2. **Crear un plan de carrera para menores de 30 años:** capacitación y rutas claras de ascenso.
3. **Comparar los salarios de los cargos de nivel inicial con el mercado** antes de decidir aumentos generales.
4. **Hacer seguimiento cada trimestre** con este tablero, para comprobar si las medidas funcionan.
"""
    )

# Dos visualizaciones que ilustran los hallazgos principales (títulos en lenguaje no técnico)
with col_graficos:
    # a) Rotación por grupo de edad (Tarea 3, Parte 2.1)
    fig4, ax4 = plt.subplots(figsize=(6, 3.6))
    etiquetas_edad = ["18-29 años", "30-39 años", "40-49 años", "50-60 años"]
    barras4 = ax4.barh(etiquetas_edad, tasa_edad.values,
                       color=["#c0392b", "#95a5a6", "#95a5a6", "#95a5a6"])
    ax4.bar_label(barras4, fmt="%.1f%%", padding=3)
    ax4.axvline(tasa, ls="--", c="red", lw=1)
    ax4.invert_yaxis()
    ax4.set_title("Los más jóvenes son quienes más se van")
    ax4.set_xlabel("Se fueron (%)")
    ax4.set_xlim(0, tasa_edad.max() * 1.3)
    st.pyplot(fig4)
    plt.close(fig4)

    # b) Rotación con y sin horas extra (Tarea 3, Parte 1.5 - chi-cuadrado)
    fig5, ax5 = plt.subplots(figsize=(6, 2.6))
    barras5 = ax5.barh(["Sin horas extra", "Con horas extra"],
                       [res["tasa_ot_no"], res["tasa_ot_si"]], color=["#95a5a6", "#e67e22"])
    ax5.bar_label(barras5, fmt="%.1f%%", padding=3)
    ax5.axvline(tasa, ls="--", c="red", lw=1)
    ax5.set_title("Con horas extra, casi 3 veces más salidas")
    ax5.set_xlabel("Se fueron (%)")
    ax5.set_xlim(0, res["tasa_ot_si"] * 1.3)
    st.pyplot(fig5)
    plt.close(fig5)
    st.caption(f"La línea roja punteada es el porcentaje de toda la empresa ({tasa:.1f} %).")

st.divider()
st.caption(
    "Fuente de datos: IBM Data Scientists (2017), *IBM HR Analytics Employee Attrition & Performance*, Kaggle. "
    "Análisis exploratorio realizado en la Tarea 3 del curso Programación para el análisis de datos (UNAD)."
)