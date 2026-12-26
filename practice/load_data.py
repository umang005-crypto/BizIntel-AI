
import pandas as pd
import sys
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

if __package__ in (None, ""):
    sys.path.insert(
        0, str(Path(__file__).resolve().parent.parent)
    )

from practice.config import (
    DB_HOST,
    DB_NAME,
    DB_PASSWORD,
    DB_PORT,
    DB_USER,
    DB_TLS_CONFIG,
)

DATA_DIR = Path(__file__).resolve().parent

# MySQL database connection
engine = create_engine(
    URL.create(
        "mysql+pymysql",
        username=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=int(DB_PORT),
        database=DB_NAME,
    ),
    connect_args=DB_TLS_CONFIG,
)

# Read CSV datasets
customers = pd.read_csv(
    DATA_DIR / "customers.csv",
    parse_dates=["signup_date"]
)

products = pd.read_csv(
    DATA_DIR / "products.csv"
)

orders = pd.read_csv(
    DATA_DIR / "orders.csv",
    parse_dates=["order_date"]
)

order_items = pd.read_csv(
    DATA_DIR / "order_items.csv"
)

# Import datasets safely

datasets = {
    "customers": customers,
    "products": products,
    "orders": orders,
    "order_items": order_items,
}

try:
    with engine.begin() as connection:

        # Verify destination tables exist and are empty.
        for table_name in datasets:
            count = connection.execute(
                text(f"SELECT COUNT(*) FROM `{table_name}`")
            ).scalar_one()

            if count > 0:
                raise RuntimeError(
                    f"{table_name} already contains {count} records. "
                    "Import cancelled to prevent duplicate data."
                )

        # Insert in foreign-key dependency order.
        for table_name, dataframe in datasets.items():
            dataframe.to_sql(
                table_name,
                connection,
                if_exists="append",
                index=False,
                chunksize=500,
                method="multi",
            )

            print(
                f"{table_name}: "
                f"{len(dataframe)} records loaded"
            )

    print("All datasets loaded successfully!")

finally:
    engine.dispose()
