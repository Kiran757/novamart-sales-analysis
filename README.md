# NovaMart Sales Performance Analysis

**Tools:** Python (pandas, matplotlib, seaborn) · SQL (SQLite)  
**Dataset:** 1,800 synthetic sales orders · Jan 2023 – Dec 2024  
**Focus:** Diagnosing a 25% year-over-year revenue decline

---

## Business Context

NovaMart is a UK multi-channel retailer selling across Electronics, Clothing, Home & Garden, Sports, and Beauty. After strong 2023 performance, revenue fell significantly in 2024. As the analyst on this project, I was asked to investigate the root causes and identify where the business should focus its recovery efforts.

---

## Key Findings

| # | Finding | Impact |
|---|---------|--------|
| 1 | Revenue declined **25.2% YoY** (£214k → £160k) | High |
| 2 | **Q1 2024 was the worst quarter** — down ~40% vs Q1 2023 | High |
| 3 | **Electronics** drove the steepest category decline | High |
| 4 | **In-Store** orders fell sharply; **Mobile App** grew but with lower avg order value | Medium |
| 5 | Returning customer count dropped more than new customer acquisition | Medium |
| 6 | Share of **discounted orders increased** in 2024 — margin pressure confirmed | Medium |

---

## Recommendations

1. **Electronics pricing review** — compare against competitor pricing for Q1–Q2 2024 to understand whether a pricing change or competitor action triggered the drop
2. **VIP re-engagement campaign** — VIP customer count held steady but spend per customer fell; a targeted campaign could recover ~£15k in annual revenue
3. **Mobile App experience** — app channel is growing but average order value is £20 lower than other channels; improving basket size could offset in-store decline
4. **Discount strategy audit** — increased discounting in 2024 compressed revenue without clear volume benefit; set a discount cap and A/B test impact on conversion

---

## Files

```
novamart-sales-analysis/
├── orders.csv          # 1,800 order records (2023–2024)
├── products.csv        # 50-product catalogue with base prices
├── analysis.sql        # 8 SQL queries with findings commented
├── eda.py              # Python EDA script — run to reproduce charts
├── sales_analysis.png  # 6-panel dashboard output
└── README.md
```

---

## How to Run

```bash
# Clone or download the repo, then:
pip install pandas matplotlib seaborn

cd novamart-sales-analysis
python eda.py
# → Outputs: sales_analysis.png + printed summary to console
```

For SQL queries, load `orders.csv` into any SQL environment:

```python
# Quick SQLite setup in Python
import sqlite3, pandas as pd
conn = sqlite3.connect(':memory:')
pd.read_csv('orders.csv', parse_dates=['order_date']).to_sql('orders', conn, index=False)
# Then paste queries from analysis.sql
```

---

## Skills Demonstrated

- **SQL** — window functions, CASE WHEN aggregations, YoY comparisons using conditional SUM, CTE for ranked products
- **Python / pandas** — data loading, type conversion, feature engineering, grouped aggregations, pivot tables
- **Data visualisation** — 6-panel matplotlib/seaborn dashboard with dual-axis, stacked bar, filled line charts
- **Business thinking** — translating data patterns into prioritised recommendations with estimated impact
- **Data quality** — assert-based validation checks before any analysis begins

---

## Dataset Notes

The dataset is synthetic and generated for portfolio purposes. All company names, customer IDs, and figures are fictional. The revenue patterns (Q1 2024 slump, Q4 recovery, channel mix shift) were modelled to reflect realistic business scenarios a data analyst would encounter.
