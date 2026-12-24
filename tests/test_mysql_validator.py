
import pytest

from practice.sql_validator import validate_sql


@pytest.mark.parametrize("sql", [
    "SELECT * FROM orders;",
    "SELECT COUNT(*) FROM customers;",
    "SELECT DATE_FORMAT(order_date, '%Y-%m') FROM orders;",
    "SELECT SUM(quantity * price) FROM order_items;",
    "SELECT YEAR(order_date) FROM orders;",
    "SELECT CURDATE();",
    "SELECT DATE_SUB(CURDATE(), INTERVAL 30 DAY);",
    "SELECT CAST(price AS DECIMAL(10,2)) FROM order_items;",
    "SELECT 'DELETE; -- text, not SQL' FROM orders;",
    """
    WITH revenue AS (
        SELECT product_id, SUM(quantity * price) AS total
        FROM order_items
        GROUP BY product_id
    )
    SELECT * FROM revenue;
    """,
])
def test_valid_mysql_queries(sql):
    valid, message = validate_sql(sql)
    assert valid, message


@pytest.mark.parametrize("sql", [
    "SELECT SLEEP(10);",
    "SELECT BENCHMARK(1000000, SHA2('test', 256));",
    "SELECT LOAD_FILE('/etc/passwd');",
    "SELECT GET_LOCK('test_lock', 10);",
    "SELECT RELEASE_LOCK('test_lock');",
    "SELECT RELEASE_ALL_LOCKS();",
    "SELECT * FROM mysql.user;",
    "SELECT * FROM performance_schema.threads;",
    "SELECT * FROM sys.session;",
    "SELECT * FROM information_schema.tables;",
    "SELECT * FROM orders INTO OUTFILE '/tmp/orders.csv';",
    "SELECT * FROM orders INTO DUMPFILE '/tmp/orders.txt';",
    "SELECT * FROM orders LOCK IN SHARE MODE;",
    "SELECT * FROM orders FOR UPDATE;",
    "SELECT * FROM orders FOR SHARE;",
    "SELECT @value := 100;",
    "SELECT @@version;",
    "SELECT 1 /*!50000 + 1 */;",
    "SELECT /*+ MAX_EXECUTION_TIME(0) */ * FROM orders;",
    "SELECT * FROM orders # comment",
    "SELECT * FROM orders; DELETE FROM orders;",
    "DELETE FROM orders;",
    "DROP TABLE customers;",
])
def test_unsafe_mysql_queries(sql):
    valid, message = validate_sql(sql)
    assert not valid, f"Unsafe query accepted: {sql}"
