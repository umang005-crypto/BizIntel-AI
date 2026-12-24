from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from agent1.approval_store import (
    create_approval,
    approve_query,
    reject_query,
    claim_approved_query,
    finish_execution,
    get_connection,
)

username = f"test_{uuid4().hex[:8]}"

proposal = {
    "status": "pending_approval",
    "question": "Show total number of orders",
    "sql": "SELECT COUNT(*) AS total_orders FROM orders;",
    "rag_used": True,
    "rag_sources": ["schema_context.md"],
}


def expect_blocked(action, message):
    try:
        action()
    except (ValueError, LookupError):
        print(f"PASS: {message}")
    else:
        raise AssertionError(message)


# Test 1: Block unapproved SQL
approval = create_approval(username, proposal)
approval_id = approval["approval_id"]

expect_blocked(
    lambda: claim_approved_query(
        approval_id, username, 1
    ),
    "Unapproved execution blocked",
)


# Test 2: Approve SQL
approve_query(approval_id, username, 1)

print("PASS: Query approved")


# Test 3: Block unauthorized execution
expect_blocked(
    lambda: claim_approved_query(
        approval_id, "another_analyst", 1
    ),
    "Unauthorized execution blocked",
)


# Test 4: Block incorrect revision
expect_blocked(
    lambda: claim_approved_query(
        approval_id, username, 2
    ),
    "Incorrect revision blocked",
)


# Test 5: Claim approved SQL
claimed = claim_approved_query(
    approval_id, username, 1
)

assert claimed["status"] == "executing"
assert claimed["approved_sql"] == proposal["sql"]

print("PASS: Exact approved SQL claimed")


# Test 6: Block duplicate execution
expect_blocked(
    lambda: claim_approved_query(
        approval_id, username, 1
    ),
    "Duplicate execution blocked",
)


# Test 7: Simulate successful completion
completed = finish_execution(
    approval_id, username, 1, success=True
)

assert completed["status"] == "executed"
assert completed["executed_at"] is not None

print("PASS: Successful completion recorded")


# Test 8: Block execution replay
expect_blocked(
    lambda: claim_approved_query(
        approval_id, username, 1
    ),
    "Execution replay blocked",
)


# Test 9: Block rejected SQL
rejected = create_approval(username, proposal)
rejected_id = rejected["approval_id"]

reject_query(rejected_id, username, 1)

expect_blocked(
    lambda: claim_approved_query(
        rejected_id, username, 1
    ),
    "Rejected SQL execution blocked",
)


# Test 10: Record simulated execution failure
failed = create_approval(username, proposal)
failed_id = failed["approval_id"]

approve_query(failed_id, username, 1)
claim_approved_query(failed_id, username, 1)

result = finish_execution(
    failed_id,
    username,
    1,
    success=False,
    error="Simulated database error",
)

assert result["status"] == "failed"
assert result["execution_error"] == "Simulated database error"

print("PASS: Execution failure recorded")


# Test 11: Block expired approvals
expired = create_approval(username, proposal)
expired_id = expired["approval_id"]

approve_query(expired_id, username, 1)

connection = get_connection()

try:
    with connection.cursor() as cursor:
        cursor.execute(
            """
            UPDATE sql_approvals
            SET expires_at = DATE_SUB(
                CURRENT_TIMESTAMP, INTERVAL 1 MINUTE
            )
            WHERE approval_id = %s
              AND username = %s
            """,
            (expired_id, username),
        )

    connection.commit()
finally:
    connection.close()

expect_blocked(
    lambda: claim_approved_query(
        expired_id, username, 1
    ),
    "Expired approval blocked",
)


# Test 12: Concurrent execution requests
concurrent = create_approval(username, proposal)
concurrent_id = concurrent["approval_id"]

approve_query(concurrent_id, username, 1)

barrier = Barrier(2)


def attempt_claim():
    barrier.wait(timeout=10)

    try:
        claim_approved_query(
            concurrent_id, username, 1
        )
        return True
    except ValueError:
        return False


with ThreadPoolExecutor(max_workers=2) as executor:
    futures = [
        executor.submit(attempt_claim)
        for _ in range(2)
    ]

    outcomes = [future.result() for future in futures]

assert outcomes.count(True) == 1
assert outcomes.count(False) == 1

finish_execution(
    concurrent_id, username, 1, success=True
)

print("PASS: Concurrent duplicate execution blocked")

print("\nAll 12 execution gate tests passed.")