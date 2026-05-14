# Customer Shopping Behavior Analytics

## Overview
An end-to-end customer shopping analytics project built using SQL, Python, and Power BI to track 8+ KPIs including total sales, customer count, average order value, product category performance, and monthly revenue trends.

## Tools & Technologies
- Python (Pandas, NumPy, Matplotlib, Seaborn)
- SQL (SQLite)
- Power BI
- Excel

## Key Features
- Customer segmentation using RFM analysis
- Monthly sales trend analysis
- Product category performance tracking
- Average order value and repeat purchase rate monitoring
- Automated dashboards and visualizations

## KPIs Tracked
- Total Revenue
- Total Orders
- Unique Customers
- Average Order Value (AOV)
- Repeat Purchase Rate
- Churn Rate
- Revenue by Category
- Revenue by Customer Segment

## How to Run
1. Clone the repository
```
git clone https://github.com/KVS99/Customer-Shopping-Analytics.git
```
2. Install dependencies
```
pip install -r requirements.txt
```
3. Generate synthetic data
```
python python/generate_data.py
```
4. Run analysis
```
python python/analysis.py
```
5. Run RFM segmentation
```
python python/rfm_segmentation.py
```
6. Set up SQLite database
```
python sql/db_setup.py
```

## Project Structure
```
customer-shopping-analytics/
│
├── data/
│   ├── customers.csv
│   ├── orders.csv
│   ├── order_items.csv
│   └── products.csv
│
├── sql/
│   ├── analytics_queries.sql
│   └── db_setup.py
│
├── python/
│   ├── generate_data.py
│   ├── analysis.py
│   └── rfm_segmentation.py
│
├── dashboard/
│   └── index.html
│
├── outputs/
│   └── charts/
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Resume Bullet
Built a customer shopping analytics dashboard using SQL, Python, and Power BI to track 8+ KPIs including total sales, customer count, average order value, product category performance, and monthly revenue trends.
