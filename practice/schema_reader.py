
"""
    MySQL schema reader for BizIntel AI.
"""

import sys
from pathlib import Path

import pymysql

if __package__ in (None, ""):
    sys.path.insert(
        0, str(Path(__file__).resolve().parent.parent)
    )

from practice.config import DB_READ_CONFIG, DB_NAME


ALLOWED_TABLES = (
    "customers",
    "products",
    "orders",
    "order_items",
)


BUSINESS_RULES = """
IMPORTANT NOTES for writing queries:
- Revenue = quantity * price.
- Use order_items to calculate revenue.
- The price column represents price per unit.
- The customers table has no name column.
- Join order_items with products using product_id.
- Join orders with order_items using order_id.
- Join customers with orders using customer_id.
- Generate queries using MySQL syntax.
"""


def get_schema(use_live_db: bool = True) -> str:
    # Retain the parameter for compatibility with
    # existing callers, but always use the live schema.
    return _get_live_schema()


def _get_live_schema() -> str:

    connection = pymysql.connect(**DB_READ_CONFIG)
    schema = []

    try:
        with connection.cursor() as cursor:

            for table in ALLOWED_TABLES:

                # Retrieve column names and data types
                cursor.execute("""
                    SELECT COLUMN_NAME,
                           COLUMN_TYPE,
                           COLUMN_KEY
                    FROM information_schema.COLUMNS
                    WHERE TABLE_SCHEMA = %s
                      AND TABLE_NAME = %s
                    ORDER BY ORDINAL_POSITION
                """, (DB_NAME, table))

                columns = cursor.fetchall()

                if not columns:
                    raise RuntimeError(
                        f"Required table missing: {table}"
                    )

                # Retrieve foreign key relationships
                cursor.execute("""
                    SELECT COLUMN_NAME,
                           REFERENCED_TABLE_NAME,
                           REFERENCED_COLUMN_NAME
                    FROM information_schema.KEY_COLUMN_USAGE
                    WHERE TABLE_SCHEMA = %s
                      AND TABLE_NAME = %s
                      AND REFERENCED_TABLE_NAME IS NOT NULL
                """, (DB_NAME, table))

                foreign_keys = {
                    column: f"{ref_table}.{ref_column}"
                    for column, ref_table, ref_column
                    in cursor.fetchall()
                }

                schema.append(f"\nTable: {table}")

                for column, dtype, key in columns:

                    line = f"  - {column} {dtype.upper()}"

                    if key == "PRI":
                        line += " PRIMARY KEY"

                    if column in foreign_keys:
                        line += (
                            f" FK -> {foreign_keys[column]}"
                        )

                    schema.append(line)

        schema.append(BUSINESS_RULES)

        return "\n".join(schema).strip()

    finally:
        connection.close()


if __name__ == "__main__":
    print(get_schema())
