# Washington State Electric Vehicle Population Dashboard

An interactive, production-quality Data Visualization Dashboard built with **Python**, **Pandas**, **NumPy**, **Matplotlib**, **Seaborn**, and **Streamlit** using the Washington State Department of Licensing Electric Vehicle Population dataset.

## Dataset Source & License
- **Dataset:** Electric Vehicle Population Data (Washington State Department of Licensing)
- **Catalog Source:** https://catalog.data.gov/dataset/electric-vehicle-population-data
- **Landing Page:** https://data.wa.gov/d/f6w7-q2d2
- **License:** Open Data Commons Open Database License (ODbL) 1.0 — http://opendatacommons.org/licenses/odbl/1.0/

## Project Structure
```text
dashboard_project/
├── data/
│   └── Electric_Vehicle_Population_Data.csv   # Place downloaded CSV here
├── notebooks/
│   └── analysis.ipynb                         # Full EDA, cleaning steps & insights
├── app.py                                     # Main Streamlit dashboard application
├── charts.py                                  # Modular Matplotlib & Seaborn charts (10 + bonus)
├── filters.py                                 # Data loading, dynamic schema detection & filtering
├── requirements.txt                           # Python dependencies
└── README.md                                  # Setup guide & documentation
```

## Setup & Run Instructions

1. **Navigate to the project folder:**
   ```bash
   cd dashboard_project
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Add the dataset:**
   Download `Electric_Vehicle_Population_Data.csv` from the source link above and place it in `dashboard_project/data/Electric_Vehicle_Population_Data.csv`.

4. **Run the Streamlit dashboard:**
   ```bash
   streamlit run app.py
   ```

5. **(Optional) Explore the EDA notebook:**
   ```bash
   jupyter notebook notebooks/analysis.ipynb
   ```

## Features
- **Dynamic Adaptation:** Auto-detects numerical, categorical, and time/year columns via Pandas.
- **Cached Cleaning Pipeline:** Uses `@st.cache_data` for fast performance on 100,000+ rows, removes duplicates, standardizes text casing, handles missing values, and flags zero-value anomalies in `Electric Range` and `Base MSRP`.
- **Interactive Sidebar Filters:** Year range slider, EV type selector, electric range slider, Make & County multi-selects, case-insensitive keyword search, and a one-click Reset button (`st.session_state`).
- **10 Mandatory Matplotlib/Seaborn Charts + Bonus Bubble Chart:** Pie/Donut, Histogram (with optional KDE), Line, Horizontal Bar, Scatter, Box Plot, Correlation Heatmap, Cumulative Area, Count Plot, Violin Plot, and Bonus Manufacturer Positioning Bubble Chart.
