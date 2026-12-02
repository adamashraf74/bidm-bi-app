# Executive Sales BI Dashboard

An interactive Business Intelligence dashboard built with **Streamlit** and **Plotly** for the BIDM course (Assignment 3).

🔗 **Live app:** <[https://adam-sales-dashboard.streamlit.app/]>

![KPIs](screenshots/4 KPIs.png)
![Charts](screenshots/Charts.png)
![Insights](screenshots/Insights.png)

## Features

- **4 KPI cards** (Sales, Profit, Margin, Orders) with period-over-period deltas and a margin target
- **4 sidebar filters:** date range, region, category, segment, with an empty-state warning
- **3 interactive Plotly charts:**
  - Monthly Sales vs. Profit Margin % (dual-axis trend)
  - Sales by Category ranked and colored by margin (comparison)
  - Discount vs. Profit scatter with an OLS trendline (relationship)
- **Automated insights** that update with the filters
- **One-click CSV download** of the filtered data

## Dataset

Superstore Sales dataset from Kaggle (orders, regions, categories, segments, sales, discount, profit), cleaned with `clean_data.py`:
duplicates removed, dates parsed, invalid values filtered, and helper columns added (Year, YearMonth, Margin_Pct).

## Business Recommendations

1. **Cap discounts at 30%.** Rows with discounts above 30% make up about X% of the orders and lose about $X in profit overall.
2. **Fix or reprice loss-making sub-categories.** Tables, Supplies and Bookcases lose money. Review supplier costs and pricing, and limit discounting on them.
3. **Shift focus toward high-margin categories.** Technology earns the best margin (about X%) while Furniture earns the lowest (about X%). Increase marketing and stock for Technology and rework the Furniture mix.

## Run Locally

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Project Structure

```
app.py                 # Streamlit dashboard
clean_data.py          # Data cleaning script
requirements.txt       # Dependencies
.streamlit/config.toml # Theme
data/                  # Raw and cleaned datasets
screenshots/           # README images
```

## Tech Stack

Python, Pandas, NumPy, Plotly, Statsmodels, Streamlit, Git & GitHub