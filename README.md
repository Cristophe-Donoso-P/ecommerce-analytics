# 🛒 E-Commerce Sales Analytics Pipeline

![Python](https://img.shields.io/badge/Python-3.13-blue)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)
![PowerBI](https://img.shields.io/badge/Power%20BI-Dashboard-yellow)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

End-to-end data pipeline built on the **Olist Brazilian E-Commerce** dataset (~100k real orders).  
Covers the full data lifecycle: ingestion, cleaning, modeling, SQL analytics, and business dashboarding.

---

## 📊 Dashboard Preview

### Page 1 — Executive Summary
![Executive Summary](powerbi/pagina1_resumen_ejecutivo.png)

### Page 2 — Logistics & Sellers
![Logistics](powerbi/pagina2_logistica_vendedores.png)

> 📥 **Download the full interactive dashboard (.pbix):** [Google Drive Link](https://drive.google.com/file/d/1yn8cjy83HdRFFa9gXAwGHczq6ZQL8eCU/view?usp=drive_link)

---

## 🏗️ Architecture

```
Raw CSVs (Olist Dataset)
        ↓
  Python ETL (pandas)
        ↓
  MySQL Database
  (Star Schema — 8 tables)
        ↓
  SQL Analytics
  (Window Functions, CTEs)
        ↓
  Power BI Dashboard
  (2 pages, interactive)
```

---

## 📁 Project Structure

```
ecommerce-analytics/
├── python/
│   └── etl_pipeline_mysql.py    # ETL pipeline script
├── sql/
│   └── queries_mysql.sql        # 10+ analytical queries
├── powerbi/
│   ├── pagina1_resumen_ejecutivo.png
│   └── pagina2_logistica_vendedores.png
└── README.md
```

---

## 🗄️ Data Model (Star Schema)

| Table | Type | Description |
|---|---|---|
| `fact_orders` | Fact | Central table with order-level metrics |
| `dim_customers` | Dimension | Customer data |
| `dim_products` | Dimension | Products with English category names |
| `dim_sellers` | Dimension | Sellers and their location |
| `dim_geo` | Dimension | ZIP code geolocation |
| `stg_order_items` | Staging | Individual items per order |
| `stg_payments` | Staging | Aggregated payments per order |
| `stg_reviews` | Staging | Customer reviews |

---

## 🔧 Module 1 — Python ETL

**File:** `python/etl_pipeline_mysql.py`

**Key transformations:**
- Date parsing and derived time columns (year, month, day of week)
- Delivery performance calculation (actual vs estimated days)
- Revenue calculation (`price + freight_value`)
- Deduplication of reviews and geolocation data
- Payment aggregation by order
- Category translation (Portuguese → English)
- Automatic schema creation with correct VARCHAR types and indexes
- `customer_state` and `main_category` denormalized into `fact_orders`

**Libraries:** `pandas`, `sqlalchemy`, `mysql-connector-python`

---

## 🗃️ Module 2 — SQL Analytics

**File:** `sql/queries_mysql.sql`

| # | Query | SQL Concepts |
|---|---|---|
| 1 | Business KPIs | Aggregations, CASE WHEN |
| 2 | Monthly Revenue Trend | GROUP BY, ORDER BY |
| 3 | Month-over-Month Growth | CTE + LAG() |
| 4 | Top 10 Categories by Revenue | Multiple JOINs + SUM() OVER() |
| 5 | Seller Ranking | CTE + RANK() PARTITION BY |
| 6 | Payment Methods Analysis | Aggregations |
| 7 | Delivery Performance by State | JOIN + CASE WHEN |
| 8 | Cumulative Revenue | SUM() OVER() ROWS BETWEEN |
| 9 | Customer LTV Segmentation | CTE + NTILE() |
| 10 | Cohort Analysis | Double CTE + DATE_FORMAT() |

---

## 📊 Module 3 — Power BI Dashboard

**File:** [Download .pbix from Google Drive](https://drive.google.com/file/d/1yn8cjy83HdRFFa9gXAwGHczq6ZQL8eCU/view?usp=drive_link)

### Page 1 — Executive Summary
- 4 KPI cards: Total Orders, Total Revenue, Avg Order Value, Avg Review
- Monthly revenue trend line chart
- Top 10 categories by revenue (bar chart)
- Payment methods distribution (donut chart)
- Slicers: Year, Category

### Page 2 — Logistics & Sellers
- On-time delivery rate by state (choropleth map of Brazil)
- Average delivery days by state (bar chart)
- Top 10 sellers by revenue (table)
- Slicers: Year, State

---

## 💡 Key Business Insights

1. **Zero retention** — Cohort analysis revealed 0% returning customers, suggesting a one-time purchase behavior typical of marketplace e-commerce
2. **Black Friday spike** — November 2017 showed +53.6% MoM revenue growth
3. **SP logistics advantage** — São Paulo delivers in 8 days avg vs 26+ days in Amazonian states
4. **AL and MA underperform** — Only 77-81% on-time delivery rate vs 94-97% national average
5. **Credit card dominates** — 76.6% of orders paid by credit card with 3.5 avg installments
6. **Health & Beauty leads** — Top revenue category at $1.4M (9.28% of total)

---

## ⚙️ Setup

### Requirements
```bash
pip install pandas sqlalchemy mysql-connector-python
```

### Database
- MySQL 8.0+
- Create schema: `ecommerce_analytics` (auto-created by the ETL)

### Dataset
Download from Kaggle: [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)  
Place all 9 CSV files in your data folder.

### Run ETL
```bash
# Update DB_CONFIG and DATA_PATH in the script first
python python/etl_pipeline_mysql.py
```

---

## 🛠️ Tech Stack

| Technology | Usage |
|---|---|
| Python 3.13 + pandas | ETL, data cleaning, transformation |
| SQLAlchemy + mysql-connector | Database connection |
| MySQL 8.0 | Data storage, star schema |
| SQL (Window Functions, CTEs) | Business analytics |
| Power BI + DAX | Interactive dashboard |

---

## 📌 Dataset

**Olist Store** — Brazilian E-Commerce Public Dataset  
Available on Kaggle under CC BY-NC-SA 4.0 license  
~100k orders | 2016–2018 | 9 relational tables
