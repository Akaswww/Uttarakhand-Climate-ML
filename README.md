
# 🏔️ Himalayan Climate Intelligence

### An Explainable AI and CMIP6-Based Assessment of Snow Cover, Climate Change and Water Security (2001–2040)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-Machine%20Learning-orange)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![NASA](https://img.shields.io/badge/NASA-Climate%20Data-blue)
![Research](https://img.shields.io/badge/Research-Climate%20Intelligence-green)
![SDG](https://img.shields.io/badge/SDGs-6%20%7C%209%20%7C%2013%20%7C%2015-green)

## 🌐 Live Dashboard

**[Explore Himalayan Climate Intelligence](https://akaswww-spexnufkfn5xy99bbbguya.streamlit.app/)**

**[Read the Complete Research Report](docs/Himalayan_Climate_Intelligence_Report.pdf)**

---

## 📖 Overview

Himalayan Climate Intelligence is an independent research
project that integrates Artificial Intelligence, remote
sensing, geospatial analysis, climate science and
hydrological data to investigate changing snow-cover
conditions and their implications for Himalayan water
resources.

The project analyses 25 years of historical climate data
from 2001 to 2025 and develops conditional snow-cover
projections through 2040 using NASA CMIP6 climate scenarios.

The research idea was presented at the Asia Pacific
Conference 2026 and subsequently developed into an
end-to-end machine learning research platform.

The motivation behind this project comes from a personal
connection with the Himalayas and an interest in applying
Artificial Intelligence to real environmental challenges.

---

## 🎯 Research Objectives

- Analyse historical snow-cover variability across
  Himalayan river catchments.
- Investigate relationships between temperature,
  precipitation, snowfall and snow-cover conditions.
- Develop machine learning models for monthly
  snow-cover forecasting.
- Identify influential climate variables using
  Explainable AI.
- Develop future snow-cover projections under
  different climate scenarios.
- Investigate the availability and limitations of
  groundwater, river discharge and natural spring data.
- Develop an interactive platform for communicating
  scientific findings.

---

## 🌍 Study Area

The research considers six candidate Himalayan
river catchments:

| River Catchment | Candidate Upstream Area |
|---|---:|
| Bhagirathi | 7,646.5 km² |
| Alaknanda | 11,117.1 km² |
| Ganga | 21,893.2 km² |
| Yamuna | 7,609.9 km² |
| Ramganga | 2,701.7 km² |
| Kali/Sharda | 12,498.5 km² |

Catchment boundaries were constructed using HydroBASINS
and upstream hydrological connectivity.

The boundaries remain provisional pending independent
verification of river outlets. Some catchments are nested
and should not be treated as independent geographical units.

---

## 📊 Research at a Glance

| Parameter | Value |
|---|---:|
| Historical study period | 2001–2025 |
| Future projection period | 2026–2040 |
| River catchments | 6 |
| Historical basin-month records | 1,800 |
| Quality-screened snow observations | 625 |
| CMIP6 climate records | 14,256 |
| Global climate models | 3 |
| Future climate scenarios | 2 |
| Monthly future snow projections | 6,480 |
| Groundwater monitoring stations | 66 |
| Groundwater observations | 206,630 |
| River discharge observations | 364,868 |
| Optuna optimization trials | 100 |
| Research figures | 41 |

---

## 🛰️ Scientific Data Sources

| Dataset | Source | Purpose |
|---|---|---|
| MODIS Snow Cover | NASA | Satellite snow observations |
| ERA5-Land | ECMWF / Copernicus | Temperature and precipitation |
| ERA5-Land Hydrology | ECMWF | Snowfall, SWE, runoff and soil moisture |
| IMD Gridded Rainfall | IMD | Historical rainfall |
| HydroBASINS | HydroSHEDS | Watershed boundaries |
| NEX-GDDP-CMIP6 | NASA | Future climate scenarios |
| River Discharge | CWC | Supplementary river-flow analysis |
| Groundwater Telemetry | Government monitoring data | Groundwater observations |
| Spring and Urban Water Records | Mixed sources | Supplementary evidence screening |

### Official Data Portals

- [NASA Earthdata](https://earthdata.nasa.gov/)
- [Google Earth Engine](https://earthengine.google.com/)
- [Copernicus Climate Data Store](https://cds.climate.copernicus.eu/)
- [India Meteorological Department](https://www.imd.gov.in/)
- [HydroSHEDS](https://www.hydrosheds.org/)
- [National Water Data Portal](https://nwdp.nwic.gov.in/)
- [NASA NEX-GDDP-CMIP6](https://developers.google.com/earth-engine/datasets/catalog/NASA_GDDP-CMIP6)

---

## 🏗️ Research Architecture

```mermaid
flowchart TD
    A[Scientific Data Sources] --> B[Data Extraction]
    B --> C[Geospatial Watershed Processing]
    C --> D[Data Cleaning and Quality Control]
    D --> E[Historical Master Dataset]

    E --> F[Statistical Analysis]
    E --> G[Feature Engineering]

    G --> H[Machine Learning Training]
    H --> I[Chronological Model Evaluation]
    I --> J[Optuna Optimization]
    J --> K[TreeSHAP Explainability]

    E --> L[Climate Projection Model]
    M[CMIP6 Climate Data] --> N[Bias Correction]
    N --> L
    L --> O[Future Snow Cover Scenarios]

    F --> P[Research Dashboard]
    K --> P
    O --> P
    P --> Q[Research Report]
```

---

## ⚙️ Technical Methodology

### 1. Geospatial Processing

- HydroBASINS watershed subdivision extraction.
- Upstream river connectivity analysis.
- Catchment geometry construction.
- GeoJSON boundary processing.
- Area-weighted climate aggregation.
- Preliminary watershed validation.

### 2. Data Preprocessing

- NetCDF and CSV processing.
- Timestamp standardization.
- Missing-value detection.
- Duplicate observation screening.
- Invalid measurement detection.
- Monthly temporal aggregation.
- Satellite observation quality filtering.
- Integration using basin and monthly date identifiers.

Missing scientific observations were preserved rather
than replaced with fabricated measurements.

### 3. Statistical Analysis

The following statistical methods were implemented:

- Mann–Kendall trend test.
- Sen's slope estimation.
- Pearson correlation.
- Spearman correlation.
- Seasonal climate analysis.
- Deseasonalized climate correlations.

### 4. Feature Engineering

Historical climate and hydrological variables were
transformed into machine learning features:

- Monthly temperature and precipitation.
- Snowfall and snow-water equivalent.
- Snowmelt and runoff.
- Soil moisture.
- Historical lag features.
- Rolling averages.
- Cyclical month encoding.
- River catchment encoding.

The primary forecasting target is the quality-screened
snow fraction for the following month.

### 5. Chronological Data Splitting

| Dataset | Target Period |
|---|---|
| Initial training | 2001–2016 |
| Validation | 2017–2020 |
| Retrospective testing | 2021–2025 |

Chronological splitting was used instead of random
shuffling to reduce temporal data leakage.

---

## 🤖 Machine Learning Models

The following models were implemented and compared:

- Seasonal Climatology
- Ridge Regression
- Random Forest Regressor
- XGBoost Regressor
- Optuna-Optimized XGBoost

### Validation Results

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Seasonal Climatology | 3.3251 | 5.1167 | 0.7762 |
| Ridge Regression | 3.0655 | 4.3439 | 0.8387 |
| Random Forest | 2.9346 | 4.2960 | 0.8423 |
| XGBoost | 2.9063 | 4.2249 | 0.8474 |

### Retrospective Test Results

| Model | MAE | RMSE | R² |
|---|---:|---:|---:|
| Seasonal Climatology | 3.9688 | 5.9779 | 0.6738 |
| Original XGBoost | 2.9674 | 4.3391 | 0.8281 |
| Optimized XGBoost | 2.9800 | 4.3338 | 0.8285 |

The optimized XGBoost model achieved an R² of 0.8285
and an RMSE of 4.3338 percentage points.

The original XGBoost model reduced test RMSE by
approximately 27.4% compared with seasonal climatology.

R² represents explained variation relative to a
mean-based benchmark, not percentage prediction accuracy.

---

## 🔧 Hyperparameter Optimization

Optuna was used to perform 100 optimization trials
with expanding-window chronological cross-validation.

### Optimized XGBoost Parameters

| Parameter | Value |
|---|---:|
| n_estimators | 412 |
| max_depth | 5 |
| learning_rate | 0.015325 |
| subsample | 0.889723 |
| colsample_bytree | 0.989855 |
| min_child_weight | 12 |
| reg_alpha | 0.001073 |
| reg_lambda | 1.414879 |

**Best cross-validation RMSE: 3.5497**

The optimized model was refitted using historical
development data through 2020.

Optimization produced only a marginal improvement
in retrospective test RMSE.

---

## 🧠 Explainable Artificial Intelligence

TreeSHAP was implemented using XGBoost's native
feature contribution functionality.

### Most Influential Features

| Feature | Mean Absolute SHAP |
|---|---:|
| Three-month average snowfall | 3.2739 |
| Monthly snowfall | 2.0070 |
| Three-month average temperature | 1.7707 |
| Snow-water equivalent | 1.0932 |
| Snowfall lag 3 | 0.4018 |
| Snowfall lag 1 | 0.2929 |
| SWE lag 1 | 0.2923 |
| Twelve-month average temperature | 0.2902 |
| Current snow fraction | 0.2707 |

The results indicate that recent snowfall,
temperature and snow-water equivalent are important
predictors within the trained model.

SHAP explains model behaviour and does not establish
physical causation or climate-change attribution.

---

## 🔮 Future Climate Projections

NASA NEX-GDDP-CMIP6 was used to investigate future
climate conditions through 2040.

### Global Climate Models

- ACCESS-CM2
- MIROC6
- MPI-ESM1-2-HR

### Climate Scenarios

| Scenario | Description |
|---|---|
| SSP2-4.5 | Intermediate emissions pathway |
| SSP5-8.5 | Very high emissions pathway |

### Projection Pipeline

1. Extract historical and future CMIP6 climate data.
2. Calculate monthly temperature and precipitation.
3. Apply historical climate bias correction.
4. Construct compatible climate features.
5. Train a separate climate-conditioned XGBoost model.
6. Generate monthly snow-cover projections.
7. Calculate annual multi-model ensemble summaries.
8. Compare projections for 2030, 2035 and 2040.

### Climate Projection Model

| Metric | Result |
|---|---:|
| Historical evaluation R² | 0.8654 |
| Monthly future projections | 6,480 |
| Annual ensemble records | 180 |
| Projection horizon | 2040 |

These results represent conditional climate scenarios,
not guaranteed future forecasts.

The spread across three climate models represents
ensemble variability, not a statistical confidence interval.

---

## 💧 Water Resource Assessment

### Groundwater

- 206,630 original observations.
- 66 monitoring stations.
- 204,103 observations retained after initial screening.
- 2,527 observations excluded.
- 1,475 station-months passed monthly quality control.

### River Discharge

- 364,868 telemetry observations.
- Seven monitoring stations.
- Missing-value and measurement-quality assessment.
- Monthly observation completeness analysis.

### Natural Springs and Urban Water Security

Available spring-water and urban water-security
records were screened for authenticity.

Simulated records were excluded from scientific
machine learning training.

The available authentic historical evidence is
insufficient to support reliable long-term spring
discharge or urban water-supply forecasting.

---

## 🌱 Sustainable Development Goals

This research aligns with the United Nations
Sustainable Development Goals.

| SDG | Research Relevance |
|---|---|
| SDG 6 — Clean Water and Sanitation | Water-resource monitoring and water-security research |
| SDG 9 — Industry, Innovation and Infrastructure | AI-driven environmental research and digital tools |
| SDG 13 — Climate Action | Historical climate analysis and future scenario assessment |
| SDG 15 — Life on Land | Understanding Himalayan mountain ecosystem vulnerability |

The primary alignment is with SDG 6 and SDG 13.

The project contributes analytical tools and research
evidence relevant to these goals rather than claiming
direct achievement of SDG targets.

[United Nations Sustainable Development Goals](https://sdgs.un.org/goals)

---

## 🖥️ Interactive Dashboard

The Streamlit dashboard provides eight research modules:

1. Research Overview
2. Historical Climate Analysis
3. Hydrological Analysis
4. Statistical Analysis
5. Machine Learning Performance
6. Explainable AI
7. Future Climate Projections
8. Water Resources

The dashboard uses locally processed research datasets
and saved model results without requiring repeated
model training or climate-data extraction.

**[Launch Dashboard](https://akaswww-spexnufkfn5xy99bbbguya.streamlit.app/)**

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Processing | Pandas, NumPy |
| Climate Data | Xarray, NetCDF4, Google Earth Engine |
| Geospatial Analysis | GeoPandas, Shapely |
| Statistical Analysis | SciPy, PyMannKendall |
| Machine Learning | Scikit-learn, XGBoost |
| Optimization | Optuna |
| Explainable AI | TreeSHAP |
| Model Persistence | Joblib |
| Visualization | Matplotlib, Seaborn, Plotly |
| Dashboard | Streamlit |
| Version Control | Git, GitHub |

---

## 📁 Project Structure

```text
uttarakhand-climate-ml/
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── reports/
│   └── ml_ready/
│
├── models/
│   ├── ridge.joblib
│   ├── random_forest.joblib
│   ├── xgboost.joblib
│   ├── xgboost_optimized.joblib
│   └── climate_projection_model.joblib
│
├── outputs/
│   ├── statistics/
│   ├── evaluation/
│   ├── diagnostics/
│   ├── optimization/
│   ├── explainability/
│   ├── future/
│   └── final_figures/
│
├── docs/
│   └── Himalayan_Climate_Intelligence_Report.pdf
│
├── build_final_dataset.py
├── statistical_analysis.py
├── feature_engineering.py
├── train_models.py
├── model_diagnostics.py
├── optimize_xgboost.py
├── explain_model.py
├── extract_cmip6.py
├── project_future_snow.py
├── generate_visualizations.py
├── dashboard.py
├── requirements.txt
└── README.md
```

Large datasets and model binaries may be maintained
locally rather than included in the public repository.

---

## 🚀 Installation and Usage

### Clone the Repository

```bash
git clone https://github.com/Akaswww/uttarakhand-climate-ml.git
cd uttarakhand-climate-ml
```

### Create a Virtual Environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install Dashboard Dependencies

```bash
pip install -r requirements.txt
```

### Run the Dashboard

```bash
streamlit run dashboard.py
```

Open:

```text
http://localhost:8501
```

The dashboard requires the processed research CSV files.

### Install Full Research Dependencies

```bash
pip install pandas numpy scipy pymannkendall \
xarray netCDF4 geopandas shapely earthengine-api \
scikit-learn xgboost optuna joblib \
matplotlib seaborn plotly streamlit
```

### Reproduce the Research Pipeline

After obtaining and preprocessing the required
scientific datasets:

```bash
python build_final_dataset.py
python statistical_analysis.py
python feature_engineering.py
python train_models.py
python model_diagnostics.py
python optimize_xgboost.py
python explain_model.py
python project_future_snow.py
python generate_visualizations.py
```

CMIP6 extraction requires an authenticated Google
Earth Engine account and a configured project ID.

---

## ⚠️ Research Limitations

- Watershed identities and river outlets require
  independent geographical verification.
- Satellite cloud coverage limits the number of
  usable snow-cover observations.
- Available snow-cover trend tests do not establish
  statistically significant historical trends.
- Pooled model performance can conceal differences
  between individual catchments.
- Ramganga exhibits limited snow variability and
  poor basin-specific R².
- IMD quality screening requires a floating-point
  tolerance correction for Yamuna.
- Future climate conditions may extend beyond the
  historical model training ranges.
- Groundwater and river discharge records have
  limited historical coverage.
- Authentic spring-discharge and urban water-supply
  records are insufficient for long-term forecasting.
- Climate projections are scenario-dependent and
  should not be interpreted as guaranteed outcomes.

The project is exploratory research and is not
intended to replace operational hydrological or
water-resource planning systems.

---

## 🔬 Future Research

- Independent watershed outlet validation.
- Improved cloud-aware snow-cover reconstruction.
- Expanded climate-model ensembles.
- Physics-informed machine learning.
- Elevation-dependent snow modelling.
- Prediction uncertainty estimation.
- Long-term groundwater and spring monitoring.
- Improved hydrological and water-security modelling.

---

## 📄 Research Report

The complete research report includes:

- Scientific background and literature review.
- Geospatial study-area analysis.
- Detailed research methodology.
- Data preprocessing and coding challenges.
- Mathematical formulations.
- Machine learning architecture.
- Statistical analysis.
- Model evaluation and optimization.
- Explainable AI.
- CMIP6 future climate projections.
- Water-resource assessment.
- Sustainable Development Goals.
- Research limitations and recommendations.

**[Download the Complete Research Report](docs/Himalayan_Climate_Intelligence_Report.pdf)**

---

## 📚 Citation

If this project is useful in your research,
please cite it as:

```bibtex
@misc{chauhan2026himalayan,
  author = {Chauhan, Akash},
  title = {Himalayan Climate Intelligence:
           An Explainable AI and CMIP6-Based
           Assessment of Snow Cover, Climate
           Change and Water Security},
  year = {2026},
  note = {Independent research project}
}
```

This repository documents a research project
and does not represent a peer-reviewed publication.

---

## 👨‍💻 Author

**Akash Chauhan**

Artificial Intelligence | Machine Learning |
Climate Research | Geospatial Intelligence

- Email: akashchauhan8164@gmail.com
- GitHub: [Akaswww](https://github.com/Akaswww)
- Dashboard: [Himalayan Climate Intelligence](https://akaswww-spexnufkfn5xy99bbbguya.streamlit.app/)

---

## Data Usage

Scientific datasets remain subject to their respective
providers' licenses, attribution requirements and
redistribution policies.

---

*Exploring the intersection of Artificial Intelligence,
the Himalayas and sustainable development.*
