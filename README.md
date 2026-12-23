
# Retail Sales Analytics

## 1. Project Overview

Retail Sales Analytics is an end-to-end data engineering and business intelligence project demonstrating data ingestion, incremental ETL processing, analytics engineering, workflow orchestration, data quality testing, and business intelligence reporting.

The project uses synthetic retail sales data to analyze revenue, discounts, costs, profitability, regional performance, and product performance.

The objective is to build a repeatable analytics pipeline that transforms raw retail data into business-ready insights.

## 2. Business Objectives

- Track sales revenue and profitability.
- Analyze monthly business performance.
- Evaluate regional and product-level performance.
- Understand the impact of discounts on profitability.
- Implement incremental data processing.
- Build a repeatable and monitored analytics pipeline.
- Provide business stakeholders with actionable insights through interactive dashboards.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data ingestion, ETL, validation, and incremental loading |
| Pandas | Data manipulation and transformation |
| PostgreSQL | Relational database and data storage |
| SQLAlchemy | Python database connectivity |
| dbt | SQL transformations, analytics modeling, and data testing |
| Prefect | Workflow orchestration, scheduling, retries, and monitoring |
| Power BI | Business intelligence and interactive visualization |
| VS Code | Development environment |

## 4. System Architecture

The project follows an end-to-end data processing workflow.

```mermaid
flowchart TD
    A["Retail Source Data<br/>CSV and PostgreSQL Tables"]

    B["Python ETL<br/>Extract, Transform, Validate, Load"]

    C[("PostgreSQL<br/>portfolio_analytics")]

    D["dbt Transformations<br/>Staging → Intermediate → Marts"]

    E["Power BI<br/>Executive Analytics Dashboard"]

    A --> B
    B --> C
    C --> D
    D --> E

    F["Prefect Orchestration"]

    F -. "Executes and monitors" .-> B
    F -. "Runs after ETL succeeds" .-> D
```

### Data Processing Layers

The project follows a layered data architecture inspired by the Medallion Architecture.

| Layer | Implementation | Purpose |
|---|---|---|
| Bronze | PostgreSQL raw schema | Store ingested source data |
| Silver | PostgreSQL staging and dbt staging models | Clean and standardize data |
| Intermediate | dbt intermediate models | Join and enrich data |
| Gold | dbt analytics marts | Provide business-ready analytical datasets |

## 5. Python ETL and Data Ingestion

Python is used to implement the data ingestion and incremental ETL pipeline.

### Key Features

- Extract data from PostgreSQL source tables.
- Transform and validate incoming records using Pandas.
- Load processed data into PostgreSQL.
- Implement incremental data extraction using pipeline watermarks.
- Use PostgreSQL UPSERT operations to handle new and existing records.
- Maintain pipeline execution logs.
- Use database transactions to coordinate data updates and watermark changes.

### Incremental Loading

The pipeline uses a watermark table to track the last processed order date.

This allows subsequent executions to identify records that need processing instead of reloading the entire dataset.

The current implementation uses `order_date` as its watermark. Late-arriving or backdated records may require an overlapping extraction window or a change-tracking strategy in a production environment.

## 6. PostgreSQL Database Design

PostgreSQL is used as the central relational database for storing source, staging, and analytical data.

### Database Schemas

| Schema | Purpose |
|---|---|
| raw | Stores ingested data and pipeline metadata |
| staging | Contains prepared and enriched data |
| analytics | Contains the original manually developed analytical models |
| dbt_analytics | Contains dbt-generated analytical models |

### Data Management

The project includes:

- Raw customer, product, order, and order-item data.
- Incrementally loaded Python order records.
- Pipeline watermark tracking.
- Relational joins and analytical views.
- Fact and dimension tables for reporting.

## 7. Analytics Engineering with dbt

dbt is used to transform raw relational data into structured analytical models.

### Transformation Layers

**Staging Models**

- `stg_orders`
- `stg_customers`
- `stg_products`
- `stg_order_items`

These models standardize and prepare source data for downstream transformations.

**Intermediate Model**

- `int_sales_enriched`

Combines orders, customers, products, and order items to calculate sales and profitability metrics.

**Gold Models**

| Model | Purpose |
|---|---|
| `fct_sales` | Completed sales transactions at the order-item grain |
| `dim_customers` | Customer information and regional attributes |
| `dim_products` | Product information and categories |
| `dim_date` | Calendar attributes for time-based analysis |
| `rpt_monthly_sales` | Monthly sales and profitability reporting |

### Business Calculations

The project calculates:

- Gross Sales = Quantity × Unit Price
- Discount Amount = Gross Sales × Discount Percentage
- Net Revenue = Gross Sales − Discount Amount
- Total Cost = Quantity × Unit Cost
- Gross Profit = Net Revenue − Total Cost
- Profit Margin = Gross Profit / Net Revenue

Cancelled transactions are excluded from the Gold sales fact table.

## 8. Dimensional Data Modeling

The project uses dimensional modeling to support analytical queries and business reporting.

### Fact Table

**fct_sales**

- Stores completed sales transactions at the order-item level.
- Contains quantity, sales amount, discounts, revenue, cost, and gross profit.
- Excludes cancelled transactions.

### Dimension Tables

| Model | Description |
|---|---|
| dim_customers | Customer information and region |
| dim_products | Product information and categories |
| dim_date | Calendar attributes for time-based analysis |

### Reporting Model

**rpt_monthly_sales**

Aggregates business metrics by month, including:

- Units sold
- Gross sales
- Total discounts
- Net revenue
- Total cost
- Gross profit
- Profit margin

## 9. Data Quality and Testing

Data quality checks are implemented using dbt tests to validate transformed analytics models.

### Testing Includes

- **Unique tests:** Verify that identifiers contain no duplicates.
- **Not-null tests:** Ensure required columns contain values.
- **Relationships tests:** Validate relationships between related models.
- **Accepted-values tests:** Ensure fields contain expected values.

### Test Execution Results

The complete dbt build completed successfully.

| Metric | Result |
|---|---:|
| Models built | 10 |
| Data tests passed | 58 |
| Warnings | 0 |
| Errors | 0 |
| Skipped | 0 |

All 58 data quality tests passed successfully.

## 10. Workflow Orchestration with Prefect

Prefect is used to orchestrate and monitor the analytics pipeline.

### Workflow Execution

1. Execute the Python incremental ETL pipeline.
2. Load and validate data in PostgreSQL.
3. Run dbt Build after the ETL task completes successfully.
4. Apply automatic retries when configured tasks fail.
5. Monitor flow and task execution through the Prefect UI.
6. Support scheduled workflow execution.

The end-to-end Prefect flow was successfully executed.

### Orchestration Benefits

- Task dependency management.
- Automated workflow execution.
- Retry handling.
- Execution monitoring.
- Centralized task and flow logs.
- Scheduled pipeline runs.

## 11. Power BI Dashboard

The project includes an interactive Retail Sales and Profitability Dashboard developed using Power BI Desktop.

### Dashboard Components

- KPI cards for Net Revenue, Gross Profit, Total Discounts, and Profit Margin.
- Monthly Revenue and Gross Profit trends.
- Monthly Discount Analysis.
- Regional Sales and Profitability Performance.
- Product-level Revenue and Profitability Analysis.

### Dashboard Preview

![Retail Sales and Profitability Dashboard](images/Retail_Sales_Dashboard.png)

### Business Value

The dashboard helps business stakeholders:

- Monitor overall sales performance.
- Identify monthly revenue and profitability trends.
- Compare regional performance.
- Evaluate product-level contributions.
- Investigate the impact of discounting on profitability.

## 12. Key Business Insights

The analytical models and Power BI dashboard provide the following business insights.

### Overall Performance

| KPI | Result |
|---|---:|
| Total Net Revenue | 1,626,050 |
| Total Gross Profit | 142,850 |
| Total Discounts | 317,050 |
| Overall Profit Margin | 8.78% |

### Monthly Performance Observations

- February net revenue increased by 27.47% compared with January.
- March net revenue increased by 52.76% compared with February.
- April net revenue increased by 24.79% compared with March.
- April recorded a negative gross profit of 18,000.
- April's discount rate was 25%, making discounting an important area for further profitability analysis.

These findings demonstrate how analytics can help businesses monitor sales performance and investigate profitability trends.

## 13. Project Structure

```text
Retail Sales Analytics/
│
├── architecture/
│   └── Retail_Sales_Analytics_Architecture.md
│
├── images/
│   └── Retail_Sales_Dashboard.png
│
├── python/
│   ├── __init__.py
│   └── ETL__pipeline.py
│
├── orchestration/
│   └── retail_flow.py
│
├── 01_Python_Data_Ingestion.ipynb
│
├── Requirements.txt
│
├── retail_etl.log
│
├── sales_source.csv
│
├── Retail Sales & Profitability Dashboard.pbix
│
└── README.md
```

The dbt project is maintained separately in the `dbt_retail_analytics` project directory.

## 14. Project Status

### Completed Components

- Python ETL pipeline.
- Incremental data loading and watermark management.
- PostgreSQL data storage and database design.
- dbt staging, intermediate, and Gold models.
- Dimensional data modeling.
- dbt data quality testing.
- Prefect workflow orchestration.
- Power BI dashboard.
- Architecture documentation.
- End-to-end pipeline execution and validation.

## 15. Future Enhancements

Potential improvements include:

- Implementing CDC or updated-at-based incremental extraction.
- Adding an overlapping extraction window for late-arriving records.
- Improving continuous calendar coverage in the date dimension.
- Adding automated pipeline failure notifications.
- Introducing cloud-based data storage and orchestration.
- Adding more advanced forecasting and predictive analytics.

## 16. Data Disclaimer

This project uses synthetic retail sales data created for educational, demonstration, and portfolio purposes.

The project does not contain real customer or commercial transaction information.
