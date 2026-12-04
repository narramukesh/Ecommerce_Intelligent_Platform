# Ecommerce Intelligence Platform

An end-to-end **E-commerce Data Analytics and Machine Learning project** built using Python, SQL, Pandas, Plotly, Streamlit and Scikit-learn.

This project analyzes historical online retail transactions to uncover sales trends, customer purchasing behavior, product performance and return patterns. It also includes an interactive business intelligence dashboard and an experimental machine-learning model for daily revenue forecasting.

## Project Objectives

- Analyze historical e-commerce transaction data.
- Identify sales trends, top-performing products and countries.
- Understand customer purchasing and retention behavior.
- Segment customers using RFM analysis.
- Analyze returns and cancelled transactions.
- Build an interactive Streamlit dashboard.
- Develop and evaluate a daily revenue forecasting model.

## Technology Stack

| Category | Tools |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Database / SQL | DuckDB, PostgreSQL |
| Visualization | Plotly |
| Dashboard | Streamlit |
| Machine Learning | Scikit-learn |
| Model Persistence | Joblib |
| Data Formats | CSV, Parquet, Excel |
| Development | Jupyter Notebook, VS Code, Git |

## Dataset

**Dataset:** UCI Online Retail Dataset

The dataset contains transactions from a UK-based online retail business between December 2010 and December 2011.

The project uses three processed datasets:

| Dataset | Records | Purpose |
|---|---:|---|
| Cleaned Sales | 524,878 | Sales analysis |
| Customer Transactions | 392,692 | Customer analysis |
| Returns and Cancellations | 10,587 | Returns analysis |

The original dataset contains missing customer identifiers. Customer-level analysis therefore uses identified customers only.

## Project Structure

```text
Ecommerce_intelligent_platform/
│
├── dashboard/
│   ├── app.py
│   ├── data_loader.py
│   ├── charts.py
│   └── components.py
│
├── data/
│   ├── raw/
│   │   └── Online Retail.xlsx
│   └── processed/
│       ├── cleaned_sales.parquet
│       ├── cleaned_customer.parquet
│       ├── returns_cancellations.parquet
│       ├── rfm_segments.parquet
│       ├── daily_sales.parquet
│       ├── forecast_test_results.csv
│       └── future_sales_forecast.csv
│
├── models/
│   ├── sales_forecast_model.joblib
│   └── sales_forecast_model_final.joblib
│
├── notebook/
│   ├── data_understanding.ipynb
│   ├── Data_Cleaning_and_Preprocessing.ipynb
│   ├── Exploratory_Data_Analysis.ipynb
│   └── SQL_Business_Analysis.ipynb
│
├── src/
│   ├── prepare_daily_sales.py
│   ├── train_sales_forecast.py
│   └── generate_future_forecast.py
│
├── report/
├── load_retail_to_postgres.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Key Business Analysis

### Executive Sales Analysis

- Total cleaned sales revenue: **£10,642,110.80**
- Unique invoices: **19,960**
- Identified customers: **4,338**
- Average order value: **£533.17**
- United Kingdom contribution: approximately **84.6% of sales revenue**.

### Customer Analytics

- Repeat customers: 2,845 (65.58%).
- One-time customers: 1,493 (34.42%).
- Identified customers were analyzed based on their purchasing frequency and revenue contribution.

### RFM Customer Segmentation

Customers were classified into eight segments:

1. Champions
2. Loyal Customers
3. Potential Loyalists
4. New Customers
5. At Risk
6. Needs Attention
7. Hibernating
8. High-Value Lapsed

The segmentation is based on custom RFM scoring and business rules.

### Returns and Cancellations

- Cancellation records are identified using invoice numbers beginning with `C`.
- Other negative-quantity records are classified separately as returns.
- Return quantities, recorded line values and monthly trends are analyzed.

Recorded line values are estimates, not verified refund amounts.

## Interactive Streamlit Dashboard

The dashboard provides:

- Executive Overview with business KPIs.
- Monthly revenue trends.
- Country-wise revenue analysis.
- Top 10 products by revenue.
- Hourly sales performance.
- Repeat versus one-time customer analysis.
- Top customers by revenue.
- Interactive RFM customer segmentation.
- Date and country filters.
- Returns and cancellations analysis.
- Historical ML evaluation.
- Experimental 30-day revenue forecasting.

## Machine Learning: Daily Revenue Forecasting

A Random Forest Regression model was developed to predict daily revenue using historical sales patterns.

### Model Evaluation

The model was tested on the final 30 calendar days, from November 10 to December 9, 2011.

| Metric | Random Forest | Seasonal Naive |
|---|---:|---:|
| MAE | £14,429.06 | £15,372.04 |
| RMSE | £30,150.42 | £31,288.77 |
| WAPE | 25.63% | 27.30% |

Random Forest performed better than the seasonal-naive baseline on all three evaluation metrics.

The evaluation uses rolling one-day-ahead predictions with actual historical observations available for subsequent predictions.

### Historical 30-Day Forecast

The final model generated an experimental forecast for December 10, 2011 to January 8, 2012.

- Total predicted revenue: £1,814,823.02
- Average daily predicted revenue: £60,494.10
- Forecast horizon: 30 days

Saturday predictions were set to zero based on the observed historical transaction pattern.

These are historical projections from the original dataset, not current sales forecasts. The recursive 30-day forecast has not been independently validated over a future 30-day horizon.

## How to Run the Project

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd Ecommerce_intelligent_platform
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Prepare the data

Download the original Online Retail dataset and place it inside:

```text
data/raw/Online Retail.xlsx
```

Run the Jupyter notebooks in this order:

1. Data Understanding
2. Data Cleaning and Preprocessing
3. Exploratory Data Analysis
4. SQL Business Analysis

These notebooks generate the processed data used by the dashboard and forecasting scripts.

### 5. Prepare daily sales data

```bash
python src/prepare_daily_sales.py
```

### 6. Train the forecasting model

```bash
python src/train_sales_forecast.py
```

### 7. Generate future predictions

```bash
python src/generate_future_forecast.py
```

### 8. Run the Streamlit dashboard

```bash
streamlit run dashboard/app.py
```

Open the local URL displayed in your terminal.

## Limitations

- The dataset covers a historical period ending December 9, 2011.
- Customer-level analysis excludes transactions without customer identifiers.
- RFM segments use project-defined scoring rules.
- The forecasting model has limited historical training data.
- Forecast accuracy requires further validation on additional historical periods.
- Forecast values should be treated as experimental estimates, not guaranteed business outcomes.

## Future Improvements

- Compare additional forecasting algorithms.
- Improve time-series cross-validation.
- Add inventory and product demand analysis.
- Develop customer purchase prediction models.
- Improve dashboard interactivity and deployment.
- Add automated data pipelines.

## Author

**Narra Mukesh**

B.Tech – Artificial Intelligence and Machine Learning

Sreenidhi Institute of Science and Technology

Interested in Data Analytics, Machine Learning and Applied AI.

---

*This project was developed as a practical portfolio project to demonstrate data cleaning, exploratory analysis, SQL, business intelligence and machine-learning workflows.*