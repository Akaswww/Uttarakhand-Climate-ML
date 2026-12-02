
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Himalayan Climate Intelligence",
    page_icon="🏔️",
    layout="wide"
)

# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_csv(path):
    if Path(path).exists():
        return pd.read_csv(path)
    return pd.DataFrame()

df = load_csv(
    "data/processed/final_master_2001_2025.csv"
)

if df.empty:
    st.error("Master dataset not found.")
    st.stop()

df["date"] = pd.to_datetime(df["date"])

df["snow_valid"] = df["snow_fraction_pct"].where(
    df["snow_qc_pass"]
)

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("🏔️ Himalayan Climate Intelligence")

st.sidebar.caption(
    "Uttarakhand Climate Change Research"
)

page = st.sidebar.radio(
    "Research modules",
    [
        "Overview",
        "Historical Climate",
        "Hydrological Analysis",
        "Statistical Analysis",
        "Machine Learning",
        "Explainable AI",
        "Future Projections",
        "Water Resources"
    ]
)

basins = sorted(df["basin_name"].unique())

selected = st.sidebar.multiselect(
    "Select river catchments",
    basins,
    default=basins
)

years = st.sidebar.slider(
    "Historical period",
    2001, 2025, (2001, 2025)
)

filtered = df[
    df["basin_name"].isin(selected)
    & df["year"].between(*years)
].copy()

st.sidebar.divider()

st.sidebar.caption(
    "Research data: NASA, ECMWF, IMD, CWC "
    "and HydroBASINS."
)

st.sidebar.warning(
    "Watershed identities remain provisional."
)

# ==========================================
# OVERVIEW
# ==========================================

if page == "Overview":

    st.title("Himalayan Climate Intelligence")

    st.subheader(
        "Climate Change Impact on Snow Cover "
        "and Himalayan Water Resources"
    )

    st.caption(
        "Akash Chauhan | UPES, Dehradun"
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("River catchments", 6)
    c2.metric("Historical years", 25)
    c3.metric("Basin-month records", len(df))
    c4.metric("Projection horizon", "2040")

    st.markdown("### Research objectives")

    st.write(
        "Investigate historical climate variability, "
        "Himalayan snow-cover changes, hydrological "
        "conditions and future climate scenarios "
        "using remote sensing and machine learning."
    )

    fig = px.line(
        filtered,
        x="date",
        y="snow_valid",
        color="basin_name",
        title="Historical Snow-Cover Observations",
        labels={
            "snow_valid": "Observed snow fraction (%)",
            "date": "Year",
            "basin_name": "Catchment"
        }
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("### Scientific data sources")

    st.table(pd.DataFrame({
        "Source": [
            "NASA MODIS",
            "ERA5-Land",
            "IMD",
            "HydroBASINS",
            "NASA CMIP6",
            "CWC",
            "Groundwater telemetry"
        ],
        "Purpose": [
            "Snow-cover observations",
            "Climate and hydrology",
            "Rainfall observations",
            "Watershed boundaries",
            "Future climate scenarios",
            "River discharge",
            "Groundwater monitoring"
        ]
    }))

# ==========================================
# HISTORICAL CLIMATE
# ==========================================

elif page == "Historical Climate":

    st.title("Historical Climate Analysis")

    variables = {
        "Snow Cover (%)": "snow_valid",
        "Temperature (°C)": "mean_temperature_c",
        "Precipitation (mm)": "mean_precipitation_mm",
        "IMD Rainfall (mm)": "imd_rainfall_mm",
        "Snowfall (mm)": "snowfall_mm"
    }

    label = st.selectbox(
        "Select climate variable",
        list(variables)
    )

    variable = variables[label]

    plot_data = filtered.copy()

    if variable == "imd_rainfall_mm":
        plot_data[variable] = plot_data[variable].where(
            plot_data["imd_qc_pass"]
        )

    fig = px.line(
        plot_data,
        x="date",
        y=variable,
        color="basin_name",
        title=label,
        labels={variable: label}
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Monthly Heatmap")

    basin = st.selectbox("Catchment", basins)

    matrix = plot_data[
        plot_data["basin_name"] == basin
    ].pivot(
        index="year",
        columns="month",
        values=variable
    )

    if not matrix.empty:
        fig = px.imshow(
            matrix,
            aspect="auto",
            color_continuous_scale="Blues",
            labels={"color": label},
            title=f"{basin}: Monthly {label}"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Blank snow-cover cells represent observations "
        "excluded by preliminary quality screening."
    )

# ==========================================
# HYDROLOGICAL ANALYSIS
# ==========================================

elif page == "Hydrological Analysis":

    st.title("Himalayan Hydrological Analysis")

    variables = {
        "Snow-water equivalent (mm)": "swe_mm",
        "Snowmelt (mm)": "snowmelt_mm",
        "Surface runoff (mm)": "surface_runoff_mm",
        "Subsurface runoff (mm)": "subsurface_runoff_mm",
        "Soil moisture 0–7 cm": "soil_moisture_0_7cm",
        "Soil moisture 7–28 cm": "soil_moisture_7_28cm",
        "Soil moisture 28–100 cm": "soil_moisture_28_100cm",
        "Net evaporation (mm)": "net_evaporation_mm"
    }

    label = st.selectbox(
        "Hydrological variable",
        list(variables)
    )

    variable = variables[label]

    fig = px.line(
        filtered,
        x="date",
        y=variable,
        color="basin_name",
        labels={variable: label},
        title=label
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info(
        "ERA5-Land hydrological variables are "
        "reanalysis estimates, not direct measurements "
        "of river discharge or natural spring flow."
    )

# ==========================================
# STATISTICAL ANALYSIS
# ==========================================

elif page == "Statistical Analysis":

    st.title("Historical Statistical Analysis")

    trends = load_csv(
        "outputs/statistics/trend_analysis.csv"
    )

    correlations = load_csv(
        "outputs/statistics/climate_correlations.csv"
    )

    if not trends.empty:

        trends = trends[
            trends["basin_name"].isin(selected)
        ]

        st.subheader("Mann–Kendall and Sen's Slope")

        st.dataframe(
            trends,
            use_container_width=True
        )

        snow = trends[
            trends["variable"] == "snow_analysis_pct"
        ]

        if not snow.empty:

            fig = px.bar(
                snow,
                x="basin_name",
                y="slope_per_decade",
                color="period",
                barmode="group",
                title="Estimated Snow-Cover Trends",
                labels={
                    "slope_per_decade":
                    "Percentage points per decade"
                }
            )

            st.plotly_chart(fig, use_container_width=True)

    if not correlations.empty:

        st.subheader("Climate Correlations")

        matrix = correlations.pivot(
            index="basin_name",
            columns="variable",
            values="pearson_r"
        )

        fig = px.imshow(
            matrix,
            aspect="auto",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Deseasonalized Climate Correlations"
        )

        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Preliminary statistical tests require "
        "autocorrelation and multiple-testing assessment. "
        "Correlation does not establish causation."
    )

# ==========================================
# MACHINE LEARNING
# ==========================================

elif page == "Machine Learning":

    st.title("Machine Learning Performance")

    metrics = load_csv(
        "outputs/optimization/optimization_comparison.csv"
    )

    if not metrics.empty:

        best = metrics[
            metrics["model"] == "Optimized_XGBoost"
        ].iloc[0]

        c1, c2, c3 = st.columns(3)

        c1.metric("Test R²", f"{best['R2']:.4f}")
        c2.metric("MAE", f"{best['MAE']:.4f}")
        c3.metric("RMSE", f"{best['RMSE']:.4f}")

        st.dataframe(metrics, use_container_width=True)

    comparison = load_csv(
        "outputs/evaluation/model_comparison.csv"
    )

    if not comparison.empty:

        validation = comparison[
            comparison["split"] == "validation"
        ]

        fig = px.bar(
            validation,
            x="model",
            y="RMSE",
            color="model",
            title="Validation Model Comparison"
        )

        st.plotly_chart(fig, use_container_width=True)

    pred = load_csv(
        "outputs/optimization/optimized_predictions.csv"
    )

    if not pred.empty:

        pred = pred[
            pred["basin_name"].isin(selected)
        ]

        fig = px.scatter(
            pred,
            x="target_snow_pct",
            y="optimized_prediction",
            color="basin_name",
            title="Observed vs Predicted Snow Cover"
        )

        fig.add_trace(go.Scatter(
            x=[0, 100],
            y=[0, 100],
            mode="lines",
            name="Perfect prediction",
            line=dict(dash="dash")
        ))

        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "R² is not percentage accuracy. These results "
        "represent retrospective one-month-ahead "
        "forecast evaluation."
    )

# ==========================================
# EXPLAINABLE AI
# ==========================================

elif page == "Explainable AI":

    st.title("TreeSHAP Model Explainability")

    importance = load_csv(
        "outputs/explainability/feature_importance.csv"
    )

    if not importance.empty:

        count = st.slider(
            "Number of features",
            5, min(30, len(importance)), 15
        )

        fig = px.bar(
            importance.head(count).sort_values(
                "mean_absolute_shap"
            ),
            x="mean_absolute_shap",
            y="feature",
            orientation="h",
            color="mean_absolute_shap",
            color_continuous_scale="Blues",
            title="Most Influential Model Features"
        )

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            importance.head(count),
            use_container_width=True
        )

    st.info(
        "SHAP explains model predictions. "
        "It does not establish physical causation."
    )

# ==========================================
# FUTURE PROJECTIONS
# ==========================================

elif page == "Future Projections":

    st.title("Future Snow-Cover Projections")

    future = load_csv(
        "outputs/future/annual_snow_projections.csv"
    )

    if future.empty:
        st.warning(
            "Run project_future_snow.py first."
        )

    else:

        basin = st.selectbox("River catchment", basins)

        group = future[
            future["basin_name"] == basin
        ]

        fig = go.Figure()

        colors = {
            "ssp245": "#1976D2",
            "ssp585": "#D32F2F"
        }

        for scenario, part in group.groupby("scenario"):

            part = part.sort_values("year")

            fig.add_trace(go.Scatter(
                x=part["year"],
                y=part["projected_snow_max"],
                mode="lines",
                line=dict(width=0),
                showlegend=False
            ))

            fig.add_trace(go.Scatter(
                x=part["year"],
                y=part["projected_snow_min"],
                mode="lines",
                line=dict(width=0),
                fill="tonexty",
                fillcolor="rgba(120,150,180,0.15)",
                showlegend=False
            ))

            fig.add_trace(go.Scatter(
                x=part["year"],
                y=part["projected_snow_mean"],
                mode="lines+markers",
                name=scenario.upper(),
                line=dict(color=colors[scenario])
            ))

        fig.update_layout(
            title=f"{basin}: Snow-Cover Scenarios",
            xaxis_title="Year",
            yaxis_title="Projected snow fraction (%)"
        )

        st.plotly_chart(fig, use_container_width=True)

        year = st.selectbox(
            "Projection year",
            [2030, 2035, 2040]
        )

        st.dataframe(
            group[group["year"] == year],
            use_container_width=True
        )

        st.download_button(
            "Download future projections",
            future.to_csv(index=False),
            "future_snow_projections.csv",
            "text/csv"
        )

    st.warning(
        "Conditional climate projections, not guaranteed "
        "forecasts. Shaded regions represent the spread "
        "of three climate models, not confidence intervals."
    )

# ==========================================
# WATER RESOURCES
# ==========================================

elif page == "Water Resources":

    st.title("Himalayan Water Resources")

    groundwater = load_csv(
        "data/processed/groundwater/groundwater_monthly.csv"
    )

    discharge = load_csv(
        "data/processed/cwc/monthly_discharge_qc_2022_2025.csv"
    )

    springs = load_csv(
        "data/processed/springs/springs_reported_anchors.csv"
    )

    urban = load_csv(
        "data/processed/urban_water/delhi_reported_anchors.csv"
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "Groundwater",
        "River Discharge",
        "Natural Springs",
        "Delhi Water Security"
    ])

    with tab1:

        if not groundwater.empty:

            station = st.selectbox(
                "Groundwater station",
                sorted(groundwater["station"].unique())
            )

            g = groundwater[
                groundwater["station"] == station
            ]

            fig = px.line(
                g,
                x="date",
                y="groundwater_for_analysis_m",
                title="Groundwater Monitoring"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.caption(
                "Original measurement sign retained; "
                "reference datum requires verification."
            )

    with tab2:

        if not discharge.empty:

            fig = px.line(
                discharge,
                x="date",
                y="discharge_for_analysis_m3s",
                color="station",
                title="Quality-Screened River Discharge"
            )

            st.plotly_chart(fig, use_container_width=True)

    with tab3:

        st.dataframe(springs)

        st.warning(
            "Reported anchors remain unverified. "
            "Simulated spring records are excluded "
            "from scientific model training."
        )

    with tab4:

        st.dataframe(urban)

        st.warning(
            "Insufficient authentic historical data "
            "for Delhi water-supply forecasting."
        )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "Himalayan Climate Intelligence | "
    "Academic Research | 2001–2040 | "
    "Remote Sensing and Machine Learning"
)
