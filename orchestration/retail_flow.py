
import sys
import subprocess
from pathlib import Path

from prefect import flow, task

# Main project directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# dbt project directory
DBT_PROJECT = Path(r"C:\Users\haris\dbt_retail_analytics")

# Add project root to Python import path
sys.path.insert(0, str(PROJECT_ROOT))

from python.ETL__pipeline import main


@task(
    name="Run Retail Incremental ETL",
    retries=2,
    retry_delay_seconds=5
)
def run_retail_etl():
    print("Starting the Retail ETL pipeline...")
    main()
    print("Retail ETL task completed successfully.")


@task(
    name="Run dbt Build",
    retries=2,
    retry_delay_seconds=5
)
def run_dbt_build():

    print("Starting dbt build...")

    result = subprocess.run(
        [
            r"C:\Users\haris\anaconda3\Scripts\dbt.exe",
            "build"
        ],
        cwd=DBT_PROJECT,
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError("dbt build failed.")

    print("dbt build completed successfully.")


@flow(name="Retail Sales Analytics Flow")
def retail_sales_flow():

    try:
        run_retail_etl()

        run_dbt_build()

        print("SUCCESS: Complete retail analytics pipeline finished.")

    except Exception as error:

        print("FAILURE: Retail analytics pipeline failed.")
        print(f"Error details: {error}")

        raise


if __name__ == "__main__":
    retail_sales_flow.serve(
        name="retail-daily-deployment",
        tags=["retail", "analytics", "production"],
        description="Runs the incremental retail ETL pipeline followed by dbt build."
    )