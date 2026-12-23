import logging
import pandas as pd
import os

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# Logging configuration
logging.basicConfig(
    filename="retail_etl.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("RetailETL")

logger.info("Retail ETL module initialized.")

def create_database_engine():
    """
    Create and return a PostgreSQL database connection
    using environment variables.
    """

    username = os.getenv("PGUSER")
    password = os.getenv("PGPASSWORD")

    if not username or not password:
        raise ValueError(
            "PostgreSQL credentials are missing. "
            "Set PGUSER and PGPASSWORD before running the pipeline."
        )

    connection_url = URL.create(
        drivername="postgresql+psycopg2",
        username=username,
        password=password,
        host="localhost",
        port=5432,
        database="portfolio_analytics"
    )

    database_engine = create_engine(connection_url)

    logger.info("PostgreSQL database engine created.")

    return database_engine

from getpass import getpass

def extract_new_orders(database_engine):
    """
    Extract new orders based on the saved watermark.
    """

    query = """
        SELECT *
        FROM staging.orders
        WHERE order_date > (
            SELECT last_processed_date
            FROM raw.pipeline_watermarks
            WHERE pipeline_name = 'python_orders_pipeline'
        )
        ORDER BY order_date, order_id;
    """

    dataframe = pd.read_sql(query, database_engine)

    logger.info("Extraction completed. Records extracted: %s", len(dataframe))

    return dataframe
def transform_orders(dataframe):
    """
    Clean and validate extracted order records.
    """

    if dataframe.empty:
        logger.info("No records available for transformation.")
        return dataframe

    cleaned_df = dataframe.copy()

    # Remove duplicate orders
    cleaned_df = cleaned_df.drop_duplicates(
        subset=["order_id"]
    )

    # Remove records with missing mandatory values
    cleaned_df = cleaned_df.dropna(
        subset=[
            "order_id",
            "customer_id",
            "order_date",
            "order_status"
        ]
    )

    # Validate positive IDs
    cleaned_df = cleaned_df[
        (cleaned_df["order_id"] > 0) &
        (cleaned_df["customer_id"] > 0)
    ]

    # Standardize order status
    cleaned_df["order_status"] = (
        cleaned_df["order_status"]
        .str.strip()
        .str.title()
    )

    # Keep only supported order statuses
    valid_statuses = ["Completed", "Cancelled", "Returned"]

    cleaned_df = cleaned_df[
        cleaned_df["order_status"].isin(valid_statuses)
    ]

    # Convert order date into datetime format
    cleaned_df["order_date"] = pd.to_datetime(
        cleaned_df["order_date"],
        errors="coerce"
    )

    cleaned_df = cleaned_df.dropna(
        subset=["order_date"]
    )

    logger.info(
        "Transformation completed. Records after cleaning: %s",
        len(cleaned_df)
    )

    return cleaned_df
def upsert_orders(dataframe, connection):
    """
    Insert new orders or update existing orders.
    """

    if dataframe.empty:
        logger.info("No records available for upsert.")
        return

    upsert_query = text("""
        INSERT INTO raw.python_orders (
            order_id,
            customer_id,
            order_date,
            order_status
        )
        VALUES (
            :order_id,
            :customer_id,
            :order_date,
            :order_status
        )
        ON CONFLICT (order_id)
        DO UPDATE SET
            customer_id = EXCLUDED.customer_id,
            order_date = EXCLUDED.order_date,
            order_status = EXCLUDED.order_status;
    """)

    records = dataframe.to_dict(orient="records")

    connection.execute(upsert_query, records)

    logger.info(
        "UPSERT completed. Records processed: %s",
        len(records)
    )

def run_incremental_pipeline(database_engine):
    """
    Execute the incremental ETL pipeline using one database transaction.
    """

    logger.info("Starting incremental ETL pipeline.")

    try:
        # Step 1: Extract
        extracted_df = extract_new_orders(database_engine)

        if extracted_df.empty:
            logger.info("No new records found.")
            print("No new records found.")
            return

        # Step 2: Transform
        transformed_df = transform_orders(extracted_df)

        # Step 3: Validate
        if len(transformed_df) != len(extracted_df):
            raise ValueError(
                "Data validation failed. Pipeline stopped."
            )

        latest_date = transformed_df["order_date"].max()

        # Step 4: Load and update watermark atomically
        with database_engine.begin() as connection:

            upsert_orders(transformed_df, connection)

            connection.execute(
                text("""
                    UPDATE raw.pipeline_watermarks
                    SET last_processed_date = :latest_date
                    WHERE pipeline_name = 'python_orders_pipeline';
                """),
                {"latest_date": latest_date}
            )

        logger.info("Records loaded successfully: %s", len(transformed_df))
        logger.info("Watermark updated to: %s", latest_date)
        logger.info("Incremental ETL pipeline completed successfully.")

        print("ETL pipeline completed successfully!")

    except Exception:
        logger.exception(
            "ETL pipeline failed. Transaction rolled back if active."
        )
        raise
def main():
    """
    Main entry point for the Retail ETL pipeline.
    """

    database_engine = create_database_engine()

    try:
        with database_engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        logger.info("PostgreSQL connection established successfully.")

        run_incremental_pipeline(database_engine)

    except Exception:
        logger.exception("Retail ETL application failed.")
        raise

    finally:
        database_engine.dispose()
        logger.info("Database connection resources released.")


if __name__ == "__main__":
    main()
