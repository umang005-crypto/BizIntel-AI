import requests
from uuid import uuid4

BASE_URL = "http://127.0.0.1:8000"
passed = 0


def call(method, path, token=None, expected=200, **kwargs):

    headers = {}

    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = requests.request(
        method,
        BASE_URL + path,
        headers=headers,
        timeout=120,
        **kwargs,
    )

    assert response.status_code == expected, (
        f"{method} {path}\n"
        f"Expected: {expected}\n"
        f"Received: {response.status_code}\n"
        f"Response: {response.text}"
    )

    return response.json()


def check(message):
    global passed
    passed += 1
    print(f"PASS {passed:02d}: {message}")


def create_test_user():

    email = f"feedback_{uuid4().hex[:10]}@example.com"
    password = "TestFeedback@2026"

    response = requests.post(
        BASE_URL + "/auth/register",
        json={
            "email": email,
            "full_name": "Feedback Test Analyst",
            "password": password,
        },
        timeout=30,
    )

    assert response.status_code in (200, 201), response.text

    login = call(
        "POST",
        "/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    return login["access_token"]


owner = create_test_user()
other = create_test_user()

question = "Show completed sales revenue by product category."

sql = """
SELECT p.category,
       SUM(oi.quantity * oi.price) AS revenue
FROM order_items oi
JOIN products p
    ON oi.product_id = p.product_id
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.status = 'Completed'
GROUP BY p.category
ORDER BY revenue DESC;
"""

verification = {
    "explanation": (
        "Completed revenue includes only completed orders. "
        "Revenue is calculated as quantity multiplied by price "
        "and grouped by product category."
    ),
    "business_correctness_confirmed": True,
}

consent = {
    "consent_to_external_processing": True
}

feedback_id = None

try:

    # 1. Authentication

    call("GET", "/feedback", expected=401)

    check("Unauthenticated access blocked")


    # 2. Generate proposal

    proposal = call(
        "POST",
        "/approvals/generate",
        owner,
        expected=201,
        json={"question": question},
    )

    approval_id = proposal["approval_id"]
    revision = proposal["revision"]

    assert proposal["status"] == "pending"

    check("SQL proposal generated")


    # 3. Block premature verification

    call(
        "POST",
        f"/approvals/{approval_id}/verify",
        owner,
        expected=404,
        json=verification,
    )

    check("Unexecuted analysis cannot be verified")


    # 4. Correct, approve and execute

    edited = call(
        "PATCH",
        f"/approvals/{approval_id}/edit",
        owner,
        json={
            "revision": revision,
            "sql": sql,
            "feedback": "Verified completed revenue logic.",
        },
    )

    revision = edited["revision"]

    call(
        "POST",
        f"/approvals/{approval_id}/decision",
        owner,
        json={
            "revision": revision,
            "decision": "approve",
        },
    )

    result = call(
        "POST",
        f"/approvals/{approval_id}/execute",
        owner,
        json={"revision": revision},
    )

    assert result["executed"] is True
    assert result["human_approved"] is True

    check("Human-approved analysis executed")


    # 5. Business verification confirmation

    call(
        "POST",
        f"/approvals/{approval_id}/verify",
        owner,
        expected=422,
        json={
            **verification,
            "business_correctness_confirmed": False,
        },
    )

    check("Business correctness confirmation required")


    # 6. Cross-user verification

    call(
        "POST",
        f"/approvals/{approval_id}/verify",
        other,
        expected=404,
        json=verification,
    )

    check("Cross-user verification blocked")


    # 7. Create feedback

    feedback = call(
        "POST",
        f"/approvals/{approval_id}/verify",
        owner,
        expected=201,
        json=verification,
    )

    feedback_id = feedback["feedback_id"]

    assert feedback["embedding_ready"] is False

    check("Verified feedback created")


    # 8. Duplicate verification

    call(
        "POST",
        f"/approvals/{approval_id}/verify",
        owner,
        expected=409,
        json=verification,
    )

    check("Duplicate verification blocked")


    # 9. Cross-user feedback access

    call(
        "GET",
        f"/feedback/{feedback_id}",
        other,
        expected=404,
    )

    check("Cross-user feedback access blocked")


    # 10. Consent enforcement

    call(
        "POST",
        f"/feedback/{feedback_id}/embed",
        owner,
        expected=422,
        json={
            "consent_to_external_processing": False
        },
    )

    check("Embedding without consent blocked")


    # 11. Cross-user embedding

    call(
        "POST",
        f"/feedback/{feedback_id}/embed",
        other,
        expected=404,
        json=consent,
    )

    check("Cross-user embedding blocked")


    # 12. Generate embedding

    embedding = call(
        "POST",
        f"/feedback/{feedback_id}/embed",
        owner,
        json=consent,
    )

    assert embedding["embedding_ready"] is True
    assert embedding["embedding_cached"] is False

    print("Embedding model:", embedding["embedding_model"])
    print("Dimensions:", embedding["embedding_dimensions"])

    check("Owned feedback embedding generated")


    # 13. Cached embedding

    cached = call(
        "POST",
        f"/feedback/{feedback_id}/embed",
        owner,
        json=consent,
    )

    assert cached["embedding_cached"] is True

    check("Existing embedding reused")


    # 14. Safe feedback listing

    listing = call("GET", "/feedback", owner)

    record = next(
        item for item in listing["records"]
        if item["feedback_id"] == feedback_id
    )

    assert record["embedding_ready"] is True
    assert "embedding_json" not in record

    other_listing = call("GET", "/feedback", other)

    assert not other_listing["records"]

    check("Feedback listing isolated; raw vectors hidden")


    # 15. Feedback-assisted generation

    paraphrased = (
        "Give me category-wise revenue "
        "from completed orders."
    )

    assisted = call(
        "POST",
        "/approvals/generate",
        owner,
        expected=201,
        json={
            "question": paraphrased,
            "use_verified_feedback": True,
        },
    )

    source = f"verified_feedback:{feedback_id}"

    assert source in assisted["rag_sources"]
    assert assisted["status"] == "pending"

    print("\nFeedback-assisted SQL:")
    print(assisted["proposed_sql"])

    check("Feedback-assisted SQL generated for review")


    # 16. Feedback opt-out

    unassisted = call(
        "POST",
        "/approvals/generate",
        owner,
        expected=201,
        json={
            "question": paraphrased,
            "use_verified_feedback": False,
        },
    )

    assert not any(
        item.startswith("verified_feedback:")
        for item in unassisted["rag_sources"]
    )

    check("Feedback opt-out respected")


    # 17. Unauthorized revocation

    call(
        "POST",
        f"/feedback/{feedback_id}/revoke",
        other,
        expected=404,
    )

    check("Cross-user revocation blocked")


    # 18. Authorized revocation

    revoked = call(
        "POST",
        f"/feedback/{feedback_id}/revoke",
        owner,
    )

    assert revoked["status"] == "revoked"

    check("Owner successfully revoked feedback")


    # 19. Revocation enforcement

    listing = call("GET", "/feedback", owner)

    assert all(
        item["feedback_id"] != feedback_id
        for item in listing["records"]
    )

    after_revoke = call(
        "POST",
        "/approvals/generate",
        owner,
        expected=201,
        json={
            "question": paraphrased,
            "use_verified_feedback": True,
        },
    )

    assert source not in after_revoke["rag_sources"]

    feedback_id = None

    check("Revoked feedback excluded from future generation")

    print(f"\nALL {passed} FEEDBACK API TESTS PASSED")

finally:

    if feedback_id is not None:

        try:
            requests.post(
                BASE_URL + f"/feedback/{feedback_id}/revoke",
                headers={
                    "Authorization": f"Bearer {owner}"
                },
                timeout=30,
            )

        except Exception as exc:
            print("Cleanup warning:", exc)
