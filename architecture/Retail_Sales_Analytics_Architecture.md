
# Retail Sales Analytics — System Architecture

## Architecture Overview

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

    F -. "Runs and monitors" .-> B
    F -. "Runs after ETL" .-> D
```

## Technology Responsibilities

| Technology | Responsibility |
|---|---|
| Python | Data ingestion, transformation and incremental loading |
| PostgreSQL | Relational database and data storage |
| dbt | SQL transformations, data modeling and testing |
| Prefect | Workflow orchestration, scheduling and monitoring |
| Power BI | Business intelligence and visualization |

## Data Architecture

- Bronze: Raw data ingestion.
- Silver: Cleaned and standardized data.
- Intermediate: Joined and enriched data.
- Gold: Business-ready fact, dimension and reporting models.

## Project Characteristics

- Incremental data loading
- Data validation and quality testing
- Dimensional modeling
- Workflow orchestration
- Automated dbt builds
- Business intelligence reporting

**Note:** This project uses synthetic retail data for portfolio and learning purposes.
