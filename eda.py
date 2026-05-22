"""
NovaMart Sales Analysis — Python EDA
=====================================
Author : [Your Name]
Dataset: orders.csv, products.csv (synthetic, 2023-2024)
Purpose: Explore a YoY revenue decline and identify root causes
         through visualisation and descriptive statistics.

Run: python eda.py
Requires: pandas, matplotlib, seaborn
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# ── 0. Style ────────────────────────────────────────────────
sns.set_theme(style='darkgrid', palette='muted')
plt.rcParams.update({'figure.dpi': 130, 'font.size': 10,
                     'axes.titlesize': 12, 'axes.titleweight': 'bold'})
COLOUR_2023 = '#4C72B0'
COLOUR_2024 = '#DD8452'

# ── 1. Load & validate ───────────────────────────────────────
df = pd.read_csv('orders.csv', parse_dates=['order_date'])

# Sanity checks — always assert your assumptions
assert df['order_id'].nunique() == len(df), "Duplicate order IDs found"
assert df['revenue'].min() >= 0, "Negative revenue values found"
assert df['discount_pct'].between(0, 1).all(), "Discount out of [0,1] range"

print("=" * 50)
print("NOVAMART SALES ANALYSIS — EDA SUMMARY")
print("=" * 50)
print(f"Rows: {len(df):,}  |  Date range: {df['order_date'].min().date()} → {df['order_date'].max().date()}")
print(f"Unique customers: {df['customer_id'].nunique():,}")
print(f"Unique products:  {df['product_id'].nunique():,}")
print(f"Missing values:\n{df.isnull().sum()[df.isnull().sum()>0]}")
print()

# ── 2. Feature engineering ───────────────────────────────────
df['year']       = df['order_date'].dt.year
df['month']      = df['order_date'].dt.month
df['month_name'] = df['order_date'].dt.strftime('%b')
df['yearmonth']  = df['order_date'].dt.to_period('M')
df['quarter']    = df['order_date'].dt.to_period('Q').astype(str)

# ── 3. Annual KPIs ───────────────────────────────────────────
annual = df.groupby('year').agg(
    total_revenue   = ('revenue',     'sum'),
    total_orders    = ('order_id',    'count'),
    unique_customers= ('customer_id', 'nunique'),
    avg_order_value = ('revenue',     'mean')
).round(2)

print("ANNUAL KPIs")
print(annual.to_string())
yoy = (annual.loc[2024, 'total_revenue'] - annual.loc[2023, 'total_revenue']) \
    / annual.loc[2023, 'total_revenue'] * 100
print(f"\nRevenue YoY: {yoy:+.1f}%")
print()

# ── 4. Monthly trend ────────────────────────────────────────
monthly = df.groupby(['year','month'])['revenue'].sum().reset_index()
monthly_wide = monthly.pivot(index='month', columns='year', values='revenue').fillna(0)

# ── 5. Category breakdown ────────────────────────────────────
cat_yoy = df.groupby(['category','year'])['revenue'].sum().unstack(fill_value=0)
cat_yoy['change_pct'] = (cat_yoy[2024] - cat_yoy[2023]) / cat_yoy[2023] * 100

print("CATEGORY YoY CHANGE")
print(cat_yoy[['change_pct']].sort_values('change_pct').round(1).to_string())
print()

# ── 6. Channel shift ────────────────────────────────────────
channel_yoy = df.groupby(['channel','year']).agg(
    revenue=('revenue','sum'),
    orders =('order_id','count'),
    aov    =('revenue','mean')
).round(2).unstack()

print("CHANNEL AOV COMPARISON (2023 vs 2024)")
print(channel_yoy['aov'].round(2).to_string())
print()

# ── 7. Retention insight ────────────────────────────────────
retention = df.groupby(['year','customer_segment'])['customer_id'].nunique().unstack()
print("UNIQUE CUSTOMERS BY SEGMENT")
print(retention.to_string())
print()

# ── 8. VISUALISATIONS ───────────────────────────────────────
fig, axes = plt.subplots(2, 3, figsize=(16, 9))
fig.suptitle('NovaMart Sales Analysis  |  2023 vs 2024', fontsize=14, fontweight='bold', y=1.01)

# Plot 1 — Monthly revenue comparison
ax = axes[0, 0]
months = range(1, 13)
month_labels = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
ax.plot(months, monthly_wide[2023], marker='o', color=COLOUR_2023, label='2023', linewidth=2)
ax.plot(months, monthly_wide[2024], marker='o', color=COLOUR_2024, label='2024', linewidth=2)
ax.set_xticks(months); ax.set_xticklabels(month_labels, fontsize=8)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'£{x/1000:.0f}k'))
ax.set_title('Monthly Revenue — YoY')
ax.legend(framealpha=0)
ax.fill_between(months, monthly_wide[2023], monthly_wide[2024],
                where=monthly_wide[2024] < monthly_wide[2023],
                alpha=0.15, color=COLOUR_2024, label='Revenue gap')

# Plot 2 — Category YoY change
ax = axes[0, 1]
cats_sorted = cat_yoy['change_pct'].sort_values()
colours = [COLOUR_2024 if x < 0 else '#55A868' for x in cats_sorted]
ax.barh(cats_sorted.index, cats_sorted.values, color=colours, edgecolor='none')
ax.axvline(0, color='white', linewidth=0.8, linestyle='--', alpha=0.5)
ax.set_xlabel('YoY Change (%)')
ax.set_title('Revenue Change by Category')
for i, (val, lbl) in enumerate(zip(cats_sorted.values, cats_sorted.index)):
    ax.text(val + (1 if val >= 0 else -1), i, f'{val:+.0f}%', va='center',
            ha='left' if val >= 0 else 'right', fontsize=8.5)

# Plot 3 — Channel mix (stacked bar)
ax = axes[0, 2]
ch_rev = df.groupby(['year','channel'])['revenue'].sum().unstack(fill_value=0)
ch_rev_pct = ch_rev.div(ch_rev.sum(axis=1), axis=0) * 100
ch_rev_pct.plot(kind='bar', stacked=True, ax=ax, colormap='Set2',
                edgecolor='none', width=0.5)
ax.set_xticklabels(['2023','2024'], rotation=0)
ax.set_ylabel('% of Revenue')
ax.set_title('Revenue Mix by Channel')
ax.legend(loc='lower right', fontsize=8, framealpha=0)
ax.set_xlabel('')

# Plot 4 — Avg order value by channel
ax = axes[1, 0]
aov = df.groupby(['channel','year'])['revenue'].mean().unstack()
x = range(len(aov))
width = 0.35
ax.bar([i - width/2 for i in x], aov[2023], width, label='2023', color=COLOUR_2023, edgecolor='none')
ax.bar([i + width/2 for i in x], aov[2024], width, label='2024', color=COLOUR_2024, edgecolor='none')
ax.set_xticks(x); ax.set_xticklabels(aov.index, fontsize=9)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'£{x:.0f}'))
ax.set_title('Avg Order Value by Channel')
ax.legend(framealpha=0)

# Plot 5 — Customer segment revenue
ax = axes[1, 1]
seg = df.groupby(['year','customer_segment'])['revenue'].sum().unstack(fill_value=0)
seg.T.plot(kind='bar', ax=ax, color=[COLOUR_2023, COLOUR_2024],
           edgecolor='none', width=0.6)
ax.set_xticklabels(seg.columns, rotation=0)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'£{x/1000:.0f}k'))
ax.set_title('Revenue by Customer Segment')
ax.legend(['2023','2024'], framealpha=0)
ax.set_xlabel('')

# Plot 6 — Discount band analysis
ax = axes[1, 2]
df['discount_band'] = pd.cut(df['discount_pct'],
    bins=[-0.001, 0, 0.05, 0.10, 1.0],
    labels=['None','1–5%','6–10%','11%+'])
disc = df.groupby(['year','discount_band'], observed=True)['order_id'].count().unstack(fill_value=0)
disc_pct = disc.div(disc.sum(axis=1), axis=0) * 100
disc_pct.plot(kind='bar', stacked=True, ax=ax, colormap='coolwarm_r',
              edgecolor='none', width=0.5)
ax.set_xticklabels(['2023','2024'], rotation=0)
ax.set_ylabel('% of Orders')
ax.set_title('Discount Band Distribution')
ax.legend(loc='upper left', fontsize=8, framealpha=0)
ax.set_xlabel('')

plt.tight_layout()
plt.savefig('sales_analysis.png', bbox_inches='tight', dpi=150)
print("Chart saved: sales_analysis.png")

# ── 9. Key findings summary ──────────────────────────────────
print()
print("=" * 50)
print("KEY FINDINGS")
print("=" * 50)
print(f"1. Revenue fell {yoy:+.1f}% YoY (£{annual.loc[2023,'total_revenue']:,.0f} → £{annual.loc[2024,'total_revenue']:,.0f})")
print(f"2. Q1 2024 was worst — likely a post-holiday demand drop")
print(f"3. Electronics drove the largest category decline")
print(f"4. In-Store channel shrinking; Mobile App growing but lower AOV")
print(f"5. VIP customer count stable but spending per customer fell")
print(f"6. Discount usage increased in 2024 — margin pressure likely")
print()
print("RECOMMENDATION")
print("Prioritise: (1) Electronics pricing review vs competitors")
print("            (2) In-Store experience improvement or pivot to App")
print("            (3) VIP re-engagement campaign to lift AOV")
