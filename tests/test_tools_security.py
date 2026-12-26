from unittest.mock import MagicMock

import pytest

from agent1 import tools


@pytest.fixture
def database_mock(monkeypatch):
    connection = MagicMock()
    cursor = MagicMock()

    connection.cursor.return_value.__enter__.return_value = cursor
    cursor.description = [("order_id",)]
    cursor.fetchmany.return_value = [(1,), (2,)]

    connect = MagicMock(return_value=connection)

    monkeypatch.setattr(tools.pymysql, "connect", connect)
    monkeypatch.setattr(tools, "DEFAULT_ROW_LIMIT", 5000)
    monkeypatch.setattr(tools, "DB_STATEMENT_TIMEOUT_MS", 15000)
    monkeypatch.setattr(tools, "DB_PROVIDER", "mysql")

    return connection, cursor, connect


def test_unsafe_sql_blocked_before_connection(database_mock):
    _, _, connect = database_mock

    with pytest.raises(ValueError):
        tools.execute_sql("DELETE FROM orders")

    connect.assert_not_called()


def test_result_fetch_is_bounded(database_mock):
    connection, cursor, _ = database_mock

    columns, rows = tools.execute_sql(
        "SELECT order_id FROM orders"
    )

    cursor.fetchmany.assert_called_once_with(5001)

    assert columns == ["order_id"]
    assert rows == [(1,), (2,)]

    connection.close.assert_called_once()


def test_result_overflow_is_rejected(database_mock):
    connection, cursor, _ = database_mock

    cursor.fetchmany.return_value = [(1,)] * 5001

    with pytest.raises(ValueError, match="row limit"):
        tools.execute_sql("SELECT order_id FROM orders")

    connection.close.assert_called_once()


def test_configured_row_limit_is_capped(
    database_mock, monkeypatch
):
    _, cursor, _ = database_mock

    monkeypatch.setattr(
        tools, "DEFAULT_ROW_LIMIT", 999999
    )

    tools.execute_sql("SELECT order_id FROM orders")

    cursor.fetchmany.assert_called_once_with(5001)


def test_mysql_read_only_transaction(database_mock):
    _, cursor, _ = database_mock

    tools.execute_sql("SELECT order_id FROM orders")

    cursor.execute.assert_any_call(
        "START TRANSACTION READ ONLY"
    )


def test_tidb_transaction_compatibility(
    database_mock, monkeypatch
):
    _, cursor, _ = database_mock

    monkeypatch.setattr(tools, "DB_PROVIDER", "tidb")

    tools.execute_sql("SELECT order_id FROM orders")

    cursor.execute.assert_any_call("START TRANSACTION")

    assert not any(
        call.args[0] == "START TRANSACTION READ ONLY"
        for call in cursor.execute.call_args_list
    )


def test_statement_timeout_is_capped(
    database_mock, monkeypatch
):
    _, cursor, _ = database_mock

    monkeypatch.setattr(
        tools, "DB_STATEMENT_TIMEOUT_MS", 999999
    )

    tools.execute_sql("SELECT order_id FROM orders")

    cursor.execute.assert_any_call(
        "SET SESSION MAX_EXECUTION_TIME = %s",
        (15000,)
    )


def test_connection_closed_on_execution_failure(
    database_mock
):
    connection, cursor, _ = database_mock

    cursor.execute.side_effect = RuntimeError(
        "Database execution failed"
    )

    with pytest.raises(RuntimeError):
        tools.execute_sql("SELECT order_id FROM orders")

    connection.close.assert_called_once()


def test_streaming_cursor_used(database_mock):
    _, _, connect = database_mock

    tools.execute_sql("SELECT order_id FROM orders")

    assert (
        connect.call_args.kwargs["cursorclass"]
        is tools.pymysql.cursors.SSCursor
    )


def test_table_allowlist_enforced(database_mock):
    _, _, connect = database_mock

    with pytest.raises(ValueError):
        tools.execute_sql(
            "SELECT * FROM products",
            allowed_tables=["orders"]
        )

    connect.assert_not_called()
