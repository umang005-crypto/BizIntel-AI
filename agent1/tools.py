
"""
Secure MySQL execution engine for BizIntel AI.
"""

import logging
import pymysql

from practice.config import (
    DB_READ_CONFIG,
    DB_PROVIDER,
    DB_STATEMENT_TIMEOUT_MS,
    DEFAULT_ROW_LIMIT,
)

from practice.sql_validator import validate_sql

logger = logging.getLogger(__name__)


def execute_sql(sql, allowed_tables=None):

    valid, message = validate_sql(
        sql,
        allowed_tables=allowed_tables
    )

    if not valid:
        raise ValueError(message)

    row_limit = max(1, min(
        int(DEFAULT_ROW_LIMIT), 5000
    ))

    timeout = max(1, min(
        int(DB_STATEMENT_TIMEOUT_MS), 15000
    ))

    connection = pymysql.connect(
        **DB_READ_CONFIG,
        cursorclass=pymysql.cursors.SSCursor
    )

    try:
        with connection.cursor() as cursor:

            # Server-side execution timeout.
            cursor.execute(
                "SET SESSION MAX_EXECUTION_TIME = %s",
                (timeout,)
            )

            # Additional database-level protection.
            if DB_PROVIDER == "mysql":
                cursor.execute(
                    "START TRANSACTION READ ONLY"
                )
            else:
                # TiDB relies on restricted SELECT grants.
                cursor.execute("START TRANSACTION")

            logger.info("Executing read-only SQL")

            cursor.execute(sql)

            columns = [
                desc[0]
                for desc in cursor.description
            ]

            rows = cursor.fetchmany(row_limit + 1)

            if len(rows) > row_limit:
                raise ValueError(
                    "Result exceeds row limit. "
                    "Use aggregation or a smaller LIMIT."
                )

            logger.info(
                "SQL returned %s rows", len(rows)
            )

            return columns, rows

    finally:
        connection.close()


if __name__ == "__main__":

    columns, rows = execute_sql(
        "SELECT COUNT(*) AS total_orders FROM orders;"
    )

    print("Columns:", columns)
    print("Rows:", rows)
