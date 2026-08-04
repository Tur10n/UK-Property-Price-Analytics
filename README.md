# UK Property Price Analytics Dashboard

## Project Overview
An end-to-end Business Intelligence solution analysing over **28 million** UK property transactions from 1995 to 2023. This project demonstrates a complete data pipeline: from raw CSV extraction and Python-based ETL, through advanced SQL Server performance optimisation, to an interactive, enterprise-grade Power BI dashboard. 

Designed to answer critical real estate questions regarding market share, property type premiums, and regional price volatility.

** Dataset Source:** [UK Property Price Data 1995-2023 (Kaggle)](https://www.kaggle.com/datasets/willianoliveiragibin/uk-property-price-data-1995-2023-04)

---

## Tech Stack
* **Data Engineering:** Python, Pandas, SQLAlchemy (`fast_executemany` for bulk inserts)
* **Database:** Microsoft SQL Server (T-SQL, Computed Columns, Clustered & Columnstore Indexes)
* **Visualisation & Analytics:** Microsoft Power BI, Advanced DAX, Power Query (M)

---

## Senior-Level Optimisations & Architecture
Handling 28+ million rows requires more than just dragging and dropping. This project implements enterprise-grade performance tuning:

1. **Python ETL Pipeline:** Utilised `low_memory=False` and manual chunking (`chunksize=20000`) with `fast_executemany=True` to prevent memory overflow and transaction log bottlenecks during the initial load.
2. **SQL Schema Optimisation:** 
   * Added **Persisted Computed Columns** for `Year` and `Month` to eliminate runtime calculation overhead.
   * Implemented a **Clustered Index** on `[Date]` to physically organise the data for time-series queries.
   * Deployed a **Columnstore Index** for analytical aggregations, reducing query times from ~6 minutes (full table scan) to **under 1 second**.
3. **Pre-Aggregated SQL View:** Created `vw_Property_Performance` to aggregate the 28M rows into monthly summaries by location and property type *before* reaching Power BI, ensuring lightning-fast report rendering.
4. **Enterprise Power BI Features:** 
   * Implemented a static **"Last Data Refresh"** timestamp via Power Query (avoiding volatile DAX `NOW()` functions).
   * Utilised `USERPRINCIPALNAME()` to demonstrate readiness for Row-Level Security (RLS).

---

## Key Business Insights
* **The Leasehold Reality:** Visualisation reveals that **98.18% of Flats** are sold as Leasehold, compared to just ~4% of Detached homes, highlighting a critical structural divide in the UK housing market.
* **The Detached Premium:** Detached properties consistently command a significant price premium over the national average, with regional variations clearly mapped by county.
* **Market Share Dynamics:** The dashboard isolates regions that may have lower transaction volumes but disproportionately high total revenue (e.g., London and the South East), providing a true picture of financial dominance.

---

## Dashboard Features

### Page 1: Executive Overview
* High-level KPIs: Total Transactions, Total Revenue, Weighted Average Price.
* Chronological price trend analysis (Year-over-Year).
* Market composition breakdowns (Property Type, New vs. Established, Freehold vs. Leasehold).

### Page 2: Deep-Dive Analytics
* **Comparative Premiums:** DAX-driven measures calculating the exact percentage premium of Detached and New Build properties against the national baseline.
* **Supply vs. Demand:** Combo chart correlating transaction volume with average price trends over time.
* **Geographic Drill-Down:** Interactive matrix allowing users to drill from County → District → Town to analyse local market share and price spread (Max - Min).

*(Note: All average price calculations use a **Weighted Average** DAX measure `DIVIDE(Total Revenue, Total Transactions)` to prevent the mathematical error of "averaging an average".)*

---

## Dashboard Screenshots

### Page 1: Executive Overview
![Page 1 Executive Overview](./screenshots/page1_executive.png) 
*(Replace with your actual screenshot file name)*

### Page 2: Deep-Dive Analytics
![Page 2 Deep-Dive Analytics](./screenshots/page2_deepdive.png) 
*(Replace with your actual screenshot file name)*

---

## How to Recreate This Project
1. **Database Setup:** Create a blank database in SQL Server named `UK_Property_Prices`.
2. **Python ETL:** Run the provided `etl_pipeline.py` script. Ensure you have `pandas`, `sqlalchemy`, and `pyodbc` installed. The script will auto-detect your ODBC driver, clean the data, and bulk-insert it.
3. **SQL Optimisation:** Execute the `optimisation_script.sql` file to apply persisted computed columns, clustered/columnstore indexes, and create the `vw_Property_Performance` view.
4. **Power BI:** Open `UK_Property_Analytics.pbix`, update the SQL Server data source credentials if necessary, and click **Refresh**.

---

## Note
*The Power BI file (115MB) exceeds GitHub's file size limits. Please contact me via email an i wil share the OneDrive link with you. Thanks*

## Author
**Ion Turea**  
Technical Application Support Specialist | Data Analyst  
📧 [ionturea83@gmail.com](mailto:ionturea83@gmail.com)  
🔗 [LinkedIn](https://www.linkedin.com/in/ion-turea-110301155)  
💼 [GitHub](https://github.com/Tur10n)