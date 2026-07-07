"""
Healthcare Analytics Dashboard
==============================
A Streamlit dashboard for exploring patient health data:
- Patient data upload (CSV)
- KPI summary cards
- Age distribution
- Disease distribution
- BMI analysis
- Blood pressure analysis
- Gender analysis

Theme: Blue & Black
Run locally:  streamlit run app.py
"""

import io
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ----------------------------------------------------------------------------
# PAGE CONFIG
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Healthcare Analytics Dashboard",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------------------------------------------------
# COLOR THEME (Blue & Black)
# ----------------------------------------------------------------------------
COLOR_BG = "#0E1117"
COLOR_PANEL = "#161B22"
COLOR_PANEL_LIGHT = "#1C2330"
COLOR_PRIMARY = "#2196F3"     # bright blue
COLOR_PRIMARY_DARK = "#0D47A1"
COLOR_ACCENT = "#64B5F6"      # light blue
COLOR_TEXT = "#E6EDF3"
COLOR_MUTED = "#8B96A5"
COLOR_GRID = "#252C39"

BLUE_SEQUENTIAL = ["#0D47A1", "#1565C0", "#1976D2", "#1E88E5",
                   "#2196F3", "#42A5F5", "#64B5F6", "#90CAF9"]
BLUE_DISCRETE = ["#2196F3", "#64B5F6", "#0D47A1", "#42A5F5",
                 "#1976D2", "#90CAF9", "#0B3D91", "#5C9CE6"]

PLOTLY_TEMPLATE = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor=COLOR_PANEL,
        plot_bgcolor=COLOR_PANEL,
        font=dict(color=COLOR_TEXT, family="Segoe UI, Arial, sans-serif"),
        title=dict(font=dict(color=COLOR_TEXT, size=18)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=COLOR_TEXT)),
        xaxis=dict(gridcolor=COLOR_GRID, zerolinecolor=COLOR_GRID, color=COLOR_TEXT),
        yaxis=dict(gridcolor=COLOR_GRID, zerolinecolor=COLOR_GRID, color=COLOR_TEXT),
        colorway=BLUE_DISCRETE,
    )
)

# ----------------------------------------------------------------------------
# CUSTOM CSS
# ----------------------------------------------------------------------------
st.markdown(f"""
<style>
    .stApp {{
        background-color: {COLOR_BG};
        color: {COLOR_TEXT};
    }}
    section[data-testid="stSidebar"] {{
        background-color: {COLOR_PANEL};
        border-right: 1px solid {COLOR_GRID};
    }}
    h1, h2, h3, h4, h5, h6 {{
        color: {COLOR_TEXT} !important;
    }}
    .main-header {{
        background: linear-gradient(90deg, {COLOR_PRIMARY_DARK} 0%, {COLOR_PRIMARY} 100%);
        padding: 1.6rem 2rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 18px rgba(33, 150, 243, 0.25);
    }}
    .main-header h1 {{
        color: white !important;
        margin: 0;
        font-size: 2.1rem;
    }}
    .main-header p {{
        color: #D6E9FF;
        margin: 0.3rem 0 0 0;
        font-size: 1rem;
    }}
    .kpi-card {{
        background-color: {COLOR_PANEL};
        border: 1px solid {COLOR_GRID};
        border-left: 4px solid {COLOR_PRIMARY};
        border-radius: 10px;
        padding: 1.1rem 1.3rem;
        text-align: left;
    }}
    .kpi-label {{
        color: {COLOR_MUTED};
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.35rem;
    }}
    .kpi-value {{
        color: {COLOR_TEXT};
        font-size: 1.8rem;
        font-weight: 700;
    }}
    .kpi-sub {{
        color: {COLOR_ACCENT};
        font-size: 0.8rem;
        margin-top: 0.2rem;
    }}
    .section-title {{
        color: {COLOR_TEXT};
        border-bottom: 2px solid {COLOR_PRIMARY};
        padding-bottom: 0.4rem;
        margin-top: 1.6rem;
        margin-bottom: 1rem;
        font-size: 1.3rem;
        font-weight: 600;
    }}
    div[data-testid="stFileUploader"] {{
        background-color: {COLOR_PANEL};
        border: 1px dashed {COLOR_PRIMARY};
        border-radius: 10px;
        padding: 0.8rem;
    }}
    .stTabs [data-baseweb="tab-list"] {{
        gap: 6px;
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: {COLOR_PANEL};
        border-radius: 8px 8px 0 0;
        color: {COLOR_MUTED};
        padding: 0.5rem 1rem;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: {COLOR_PRIMARY};
        color: white !important;
    }}
    footer {{visibility: hidden;}}
    #MainMenu {{visibility: hidden;}}
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# HEADER
# ----------------------------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🩺 Healthcare Analytics Dashboard</h1>
    <p>Upload patient data to explore demographics, vitals, and disease patterns</p>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------------------
EXPECTED_COLS_HELP = """
The dashboard will auto-detect common column names. Recommended columns:

- **Age** (numeric)
- **Gender** (Male / Female / Other)
- **Disease** or **Diagnosis** / **Condition**
- **BMI** (numeric)  — or Height & Weight to auto-calculate
- **Systolic_BP** / **Diastolic_BP** (or a single **Blood_Pressure** column like `120/80`)

Any extra columns are kept and safely ignored by the charts that don't need them.
"""

def find_col(df, candidates):
    """Case-insensitive fuzzy column matcher."""
    cols_lower = {c.lower().strip(): c for c in df.columns}
    for cand in candidates:
        if cand.lower() in cols_lower:
            return cols_lower[cand.lower()]
    for cand in candidates:
        for lower, orig in cols_lower.items():
            if cand.lower() in lower:
                return orig
    return None


def standardize_columns(df):
    """Map a variety of possible column names to canonical names used in-app."""
    mapping = {}

    age_col = find_col(df, ["age"])
    if age_col:
        mapping[age_col] = "Age"

    gender_col = find_col(df, ["gender", "sex"])
    if gender_col:
        mapping[gender_col] = "Gender"

    disease_col = find_col(df, ["disease", "diagnosis", "condition", "illness"])
    if disease_col:
        mapping[disease_col] = "Disease"

    bmi_col = find_col(df, ["bmi", "body mass index"])
    if bmi_col:
        mapping[bmi_col] = "BMI"

    height_col = find_col(df, ["height"])
    weight_col = find_col(df, ["weight"])

    sys_col = find_col(df, ["systolic_bp", "systolic bp", "systolic"])
    if sys_col:
        mapping[sys_col] = "Systolic_BP"

    dia_col = find_col(df, ["diastolic_bp", "diastolic bp", "diastolic"])
    if dia_col:
        mapping[dia_col] = "Diastolic_BP"

    bp_combo_col = find_col(df, ["blood_pressure", "blood pressure", "bp"])

    df = df.rename(columns=mapping)

    # Derive BMI from height/weight if not present
    if "BMI" not in df.columns and height_col and weight_col:
        try:
            h = pd.to_numeric(df[height_col], errors="coerce")
            w = pd.to_numeric(df[weight_col], errors="coerce")
            # assume height in cm if values > 3
            h_m = np.where(h > 3, h / 100.0, h)
            df["BMI"] = (w / (h_m ** 2)).round(1)
        except Exception:
            pass

    # Split combined "120/80" BP column if separate ones aren't present
    if ("Systolic_BP" not in df.columns or "Diastolic_BP" not in df.columns) and bp_combo_col:
        try:
            split_vals = df[bp_combo_col].astype(str).str.split("/", expand=True)
            if split_vals.shape[1] == 2:
                df["Systolic_BP"] = pd.to_numeric(split_vals[0], errors="coerce")
                df["Diastolic_BP"] = pd.to_numeric(split_vals[1], errors="coerce")
        except Exception:
            pass

    return df


def bmi_category(bmi):
    if pd.isna(bmi):
        return "Unknown"
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def bp_category(systolic, diastolic):
    if pd.isna(systolic) or pd.isna(diastolic):
        return "Unknown"
    if systolic < 120 and diastolic < 80:
        return "Normal"
    elif systolic < 130 and diastolic < 80:
        return "Elevated"
    elif systolic < 140 or diastolic < 90:
        return "Hypertension Stage 1"
    elif systolic >= 140 or diastolic >= 90:
        return "Hypertension Stage 2"
    else:
        return "Unknown"


@st.cache_data(show_spinner=False)
def load_csv(file_bytes):
    return pd.read_csv(io.BytesIO(file_bytes))


# ----------------------------------------------------------------------------
# SIDEBAR — DATA UPLOAD
# ----------------------------------------------------------------------------
with st.sidebar:
    st.markdown("## 📁 Patient Data")
    uploaded_file = st.file_uploader(
        "Upload patient data (CSV)",
        type=["csv"],
        help="Upload a CSV file containing patient records.",
    )
    use_sample = st.checkbox("Use sample demo dataset", value=uploaded_file is None)

    with st.expander("ℹ️ Expected columns"):
        st.markdown(EXPECTED_COLS_HELP)

    st.markdown("---")
    st.markdown("## ⚙️ Filters")

# ----------------------------------------------------------------------------
# LOAD DATA
# ----------------------------------------------------------------------------
df = None
data_source = None

if uploaded_file is not None:
    try:
        df = load_csv(uploaded_file.getvalue())
        data_source = uploaded_file.name
    except Exception as e:
        st.error(f"Could not read the uploaded file: {e}")

if df is None and use_sample:
    try:
        df = pd.read_csv("sample_data/patients.csv")
        data_source = "sample_data/patients.csv (demo dataset)"
    except Exception:
        st.warning("Sample dataset not found. Please upload a CSV file.")

if df is None:
    st.info("👈 Upload a patient CSV file from the sidebar, or check **'Use sample demo dataset'** to explore the dashboard.")
    st.stop()

df = standardize_columns(df)

# Ensure required-ish columns exist with sensible fallbacks
if "Age" not in df.columns:
    st.error("No **Age** column could be detected in the uploaded file. Please include an Age column.")
    st.stop()

df["Age"] = pd.to_numeric(df["Age"], errors="coerce")

if "Gender" not in df.columns:
    df["Gender"] = "Unknown"
df["Gender"] = df["Gender"].astype(str).str.strip().str.title()
df["Gender"] = df["Gender"].replace({"M": "Male", "F": "Female"})

if "Disease" not in df.columns:
    df["Disease"] = "Not Specified"
df["Disease"] = df["Disease"].astype(str).str.strip()
df["Disease"] = df["Disease"].replace({"": "Not Specified", "nan": "Not Specified"})

if "BMI" in df.columns:
    df["BMI"] = pd.to_numeric(df["BMI"], errors="coerce")
    df["BMI_Category"] = df["BMI"].apply(bmi_category)

has_bp = "Systolic_BP" in df.columns and "Diastolic_BP" in df.columns
if has_bp:
    df["Systolic_BP"] = pd.to_numeric(df["Systolic_BP"], errors="coerce")
    df["Diastolic_BP"] = pd.to_numeric(df["Diastolic_BP"], errors="coerce")
    df["BP_Category"] = df.apply(lambda r: bp_category(r["Systolic_BP"], r["Diastolic_BP"]), axis=1)

st.sidebar.success(f"Loaded **{len(df):,}** patient records\nfrom `{data_source}`")

# ----------------------------------------------------------------------------
# SIDEBAR FILTERS
# ----------------------------------------------------------------------------
with st.sidebar:
    age_min, age_max = int(df["Age"].min(skipna=True) or 0), int(df["Age"].max(skipna=True) or 100)
    age_range = st.slider("Age range", age_min, age_max, (age_min, age_max))

    gender_options = sorted(df["Gender"].dropna().unique().tolist())
    selected_genders = st.multiselect("Gender", gender_options, default=gender_options)

    disease_options = sorted(df["Disease"].dropna().unique().tolist())
    selected_diseases = st.multiselect("Disease / Condition", disease_options, default=disease_options)

# Apply filters
mask = (
    df["Age"].between(age_range[0], age_range[1])
    & df["Gender"].isin(selected_genders)
    & df["Disease"].isin(selected_diseases)
)
fdf = df[mask].copy()

if fdf.empty:
    st.warning("No records match the selected filters. Adjust the filters in the sidebar.")
    st.stop()

# ----------------------------------------------------------------------------
# KPI CARDS
# ----------------------------------------------------------------------------
st.markdown('<div class="section-title">📊 Key Metrics</div>', unsafe_allow_html=True)

total_patients = len(fdf)
avg_age = fdf["Age"].mean()
pct_male = (fdf["Gender"] == "Male").mean() * 100 if total_patients else 0
pct_female = (fdf["Gender"] == "Female").mean() * 100 if total_patients else 0
avg_bmi = fdf["BMI"].mean() if "BMI" in fdf.columns else np.nan
most_common_disease = (
    fdf.loc[fdf["Disease"] != "Not Specified", "Disease"].mode()
    if (fdf["Disease"] != "Not Specified").any() else pd.Series(dtype=str)
)
most_common_disease = most_common_disease.iloc[0] if not most_common_disease.empty else "N/A"

if has_bp:
    avg_sys = fdf["Systolic_BP"].mean()
    avg_dia = fdf["Diastolic_BP"].mean()
    pct_hypertensive = fdf["BP_Category"].isin(["Hypertension Stage 1", "Hypertension Stage 2"]).mean() * 100
else:
    avg_sys = avg_dia = pct_hypertensive = np.nan

kpi_cols = st.columns(6)
kpis = [
    ("Total Patients", f"{total_patients:,}", ""),
    ("Average Age", f"{avg_age:.1f} yrs" if pd.notna(avg_age) else "N/A", ""),
    ("Male / Female", f"{pct_male:.0f}% / {pct_female:.0f}%", ""),
    ("Average BMI", f"{avg_bmi:.1f}" if pd.notna(avg_bmi) else "N/A",
     bmi_category(avg_bmi) if pd.notna(avg_bmi) else ""),
    ("Avg Blood Pressure", f"{avg_sys:.0f}/{avg_dia:.0f}" if pd.notna(avg_sys) else "N/A",
     "mmHg" if pd.notna(avg_sys) else ""),
    ("Most Common Condition", most_common_disease, ""),
]
for col, (label, value, sub) in zip(kpi_cols, kpis):
    with col:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-sub">{sub}</div>
        </div>
        """, unsafe_allow_html=True)

if has_bp and pd.notna(pct_hypertensive):
    st.markdown(f"""
    <div style="margin-top:0.8rem; color:{COLOR_MUTED}; font-size:0.85rem;">
        ⚠️ <b style="color:{COLOR_ACCENT};">{pct_hypertensive:.1f}%</b> of the filtered patients show signs of hypertension (Stage 1 or 2).
    </div>
    """, unsafe_allow_html=True)

# ----------------------------------------------------------------------------
# TABS FOR ANALYSIS SECTIONS
# ----------------------------------------------------------------------------
tab_age, tab_disease, tab_bmi, tab_bp, tab_gender, tab_data = st.tabs(
    ["👥 Age", "🦠 Disease", "⚖️ BMI", "❤️ Blood Pressure", "⚧ Gender", "📋 Raw Data"]
)

# --- AGE DISTRIBUTION -------------------------------------------------------
with tab_age:
    st.markdown('<div class="section-title">Age Distribution</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([2, 1])

    with c1:
        fig = px.histogram(
            fdf, x="Age", nbins=20,
            color_discrete_sequence=[COLOR_PRIMARY],
            template=PLOTLY_TEMPLATE,
        )
        fig.update_layout(title="Age Distribution of Patients", bargap=0.05,
                           xaxis_title="Age", yaxis_title="Number of Patients")
        fig.update_traces(marker_line_color=COLOR_PRIMARY_DARK, marker_line_width=1)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        bins = [0, 18, 35, 50, 65, 120]
        labels = ["0-17 (Child)", "18-34 (Young Adult)", "35-49 (Adult)",
                  "50-64 (Middle Age)", "65+ (Senior)"]
        age_groups = pd.cut(fdf["Age"], bins=bins, labels=labels, right=False)
        age_group_counts = age_groups.value_counts().reindex(labels).fillna(0)

        fig2 = px.pie(
            names=age_group_counts.index, values=age_group_counts.values,
            hole=0.5, color_discrete_sequence=BLUE_SEQUENTIAL, template=PLOTLY_TEMPLATE,
        )
        fig2.update_layout(title="Age Groups", legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("##### Age Statistics")
    stat_cols = st.columns(4)
    stat_cols[0].metric("Min Age", f"{fdf['Age'].min():.0f}")
    stat_cols[1].metric("Max Age", f"{fdf['Age'].max():.0f}")
    stat_cols[2].metric("Median Age", f"{fdf['Age'].median():.0f}")
    stat_cols[3].metric("Std. Deviation", f"{fdf['Age'].std():.1f}")

# --- DISEASE DISTRIBUTION ---------------------------------------------------
with tab_disease:
    st.markdown('<div class="section-title">Disease / Condition Distribution</div>', unsafe_allow_html=True)
    disease_counts = fdf["Disease"].value_counts().reset_index()
    disease_counts.columns = ["Disease", "Count"]

    c1, c2 = st.columns([2, 1])
    with c1:
        fig = px.bar(
            disease_counts.sort_values("Count"), x="Count", y="Disease", orientation="h",
            color="Count", color_continuous_scale=BLUE_SEQUENTIAL, template=PLOTLY_TEMPLATE,
        )
        fig.update_layout(title="Patients by Disease / Condition", coloraxis_showscale=False,
                           xaxis_title="Number of Patients", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        top_n = disease_counts.head(8)
        fig2 = px.pie(
            top_n, names="Disease", values="Count", hole=0.45,
            color_discrete_sequence=BLUE_SEQUENTIAL, template=PLOTLY_TEMPLATE,
        )
        fig2.update_layout(title="Top Conditions Share", legend=dict(orientation="h", y=-0.25))
        st.plotly_chart(fig2, use_container_width=True)

    if "Gender" in fdf.columns:
        st.markdown("##### Disease Breakdown by Gender")
        cross = fdf.groupby(["Disease", "Gender"]).size().reset_index(name="Count")
        fig3 = px.bar(
            cross, x="Disease", y="Count", color="Gender", barmode="group",
            color_discrete_sequence=BLUE_DISCRETE, template=PLOTLY_TEMPLATE,
        )
        fig3.update_layout(xaxis_tickangle=-35, xaxis_title="", yaxis_title="Number of Patients")
        st.plotly_chart(fig3, use_container_width=True)

# --- BMI ANALYSIS ------------------------------------------------------------
with tab_bmi:
    if "BMI" not in fdf.columns or fdf["BMI"].isna().all():
        st.info("No **BMI** data available. Include a `BMI` column, or `Height` and `Weight` columns, to enable this section.")
    else:
        st.markdown('<div class="section-title">BMI Analysis</div>', unsafe_allow_html=True)
        c1, c2 = st.columns([2, 1])

        with c1:
            fig = px.histogram(
                fdf, x="BMI", nbins=25, color_discrete_sequence=[COLOR_PRIMARY],
                template=PLOTLY_TEMPLATE,
            )
            fig.add_vline(x=18.5, line_dash="dash", line_color=COLOR_MUTED)
            fig.add_vline(x=25, line_dash="dash", line_color=COLOR_MUTED)
            fig.add_vline(x=30, line_dash="dash", line_color=COLOR_MUTED)
            fig.update_layout(title="BMI Distribution (dashed lines = category thresholds)",
                               xaxis_title="BMI", yaxis_title="Number of Patients")
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            bmi_cat_counts = fdf["BMI_Category"].value_counts().reindex(
                ["Underweight", "Normal", "Overweight", "Obese"]).fillna(0)
            fig2 = px.pie(
                names=bmi_cat_counts.index, values=bmi_cat_counts.values, hole=0.5,
                color_discrete_sequence=BLUE_SEQUENTIAL, template=PLOTLY_TEMPLATE,
            )
            fig2.update_layout(title="BMI Categories", legend=dict(orientation="h", y=-0.15))
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("##### BMI vs. Age")
        fig3 = px.scatter(
            fdf, x="Age", y="BMI", color="Gender" if "Gender" in fdf.columns else None,
            color_discrete_sequence=BLUE_DISCRETE, template=PLOTLY_TEMPLATE, opacity=0.75,
        )
        fig3.update_layout(title="BMI vs. Age", xaxis_title="Age", yaxis_title="BMI")
        st.plotly_chart(fig3, use_container_width=True)

# --- BLOOD PRESSURE ANALYSIS -------------------------------------------------
with tab_bp:
    if not has_bp or fdf["Systolic_BP"].isna().all():
        st.info("No blood pressure data available. Include `Systolic_BP` & `Diastolic_BP` columns "
                "(or a combined `Blood_Pressure` column like `120/80`) to enable this section.")
    else:
        st.markdown('<div class="section-title">Blood Pressure Analysis</div>', unsafe_allow_html=True)
        c1, c2 = st.columns([2, 1])

        with c1:
            fig = px.scatter(
                fdf, x="Systolic_BP", y="Diastolic_BP",
                color="BP_Category",
                color_discrete_map={
                    "Normal": "#42A5F5",
                    "Elevated": "#64B5F6",
                    "Hypertension Stage 1": "#1976D2",
                    "Hypertension Stage 2": "#0D47A1",
                    "Unknown": COLOR_MUTED,
                },
                template=PLOTLY_TEMPLATE, opacity=0.8,
            )
            fig.update_layout(title="Systolic vs. Diastolic Blood Pressure",
                               xaxis_title="Systolic (mmHg)", yaxis_title="Diastolic (mmHg)")
            st.plotly_chart(fig, use_container_width=True)

        with c2:
            bp_counts = fdf["BP_Category"].value_counts()
            fig2 = px.pie(
                names=bp_counts.index, values=bp_counts.values, hole=0.5,
                color_discrete_sequence=BLUE_SEQUENTIAL, template=PLOTLY_TEMPLATE,
            )
            fig2.update_layout(title="BP Categories", legend=dict(orientation="h", y=-0.15))
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("##### Blood Pressure by Age Group")
        bins = [0, 18, 35, 50, 65, 120]
        labels = ["0-17", "18-34", "35-49", "50-64", "65+"]
        fdf["_AgeGroup"] = pd.cut(fdf["Age"], bins=bins, labels=labels, right=False)
        bp_by_age = fdf.groupby("_AgeGroup", observed=True)[["Systolic_BP", "Diastolic_BP"]].mean().reset_index()
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(x=bp_by_age["_AgeGroup"], y=bp_by_age["Systolic_BP"],
                               name="Avg Systolic", marker_color=COLOR_PRIMARY))
        fig3.add_trace(go.Bar(x=bp_by_age["_AgeGroup"], y=bp_by_age["Diastolic_BP"],
                               name="Avg Diastolic", marker_color=COLOR_ACCENT))
        fig3.update_layout(barmode="group", title="Average Blood Pressure by Age Group",
                            template=PLOTLY_TEMPLATE, xaxis_title="Age Group", yaxis_title="mmHg")
        st.plotly_chart(fig3, use_container_width=True)

# --- GENDER ANALYSIS ----------------------------------------------------------
with tab_gender:
    st.markdown('<div class="section-title">Gender Analysis</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1, 2])

    with c1:
        gender_counts = fdf["Gender"].value_counts()
        fig = px.pie(
            names=gender_counts.index, values=gender_counts.values, hole=0.5,
            color_discrete_sequence=BLUE_SEQUENTIAL, template=PLOTLY_TEMPLATE,
        )
        fig.update_layout(title="Gender Split", legend=dict(orientation="h", y=-0.15))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        metrics = ["Age"]
        if "BMI" in fdf.columns:
            metrics.append("BMI")
        if has_bp:
            metrics += ["Systolic_BP", "Diastolic_BP"]

        gender_summary = fdf.groupby("Gender")[metrics].mean().round(1).reset_index()
        fig2 = go.Figure()
        for i, m in enumerate(metrics):
            fig2.add_trace(go.Bar(
                x=gender_summary["Gender"], y=gender_summary[m], name=m,
                marker_color=BLUE_DISCRETE[i % len(BLUE_DISCRETE)],
            ))
        fig2.update_layout(barmode="group", title="Average Health Metrics by Gender",
                            template=PLOTLY_TEMPLATE, xaxis_title="", yaxis_title="Value")
        st.plotly_chart(fig2, use_container_width=True)

    st.markdown("##### Gender Summary Table")
    st.dataframe(gender_summary, use_container_width=True, hide_index=True)

# --- RAW DATA -----------------------------------------------------------------
with tab_data:
    st.markdown('<div class="section-title">Filtered Patient Records</div>', unsafe_allow_html=True)
    st.write(f"Showing **{len(fdf):,}** of **{len(df):,}** total records.")
    st.dataframe(fdf, use_container_width=True, height=450)

    csv_bytes = fdf.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered data as CSV",
        data=csv_bytes,
        file_name="filtered_patient_data.csv",
        mime="text/csv",
    )

# ----------------------------------------------------------------------------
# FOOTER
# ----------------------------------------------------------------------------
st.markdown(f"""
<div style="margin-top:2.5rem; padding-top:1rem; border-top:1px solid {COLOR_GRID};
            color:{COLOR_MUTED}; font-size:0.8rem; text-align:center;">
    Healthcare Analytics Dashboard · Built with Streamlit · Data stays local to your session
</div>
""", unsafe_allow_html=True)
