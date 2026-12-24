import requests
import uuid
import secrets

BASE_URL = "http://127.0.0.1:8000"


def create_test_user():
    email = f"test_{uuid.uuid4().hex[:12]}@example.com"
    password = "Test@9Aa" + secrets.token_hex(12)

    response = requests.post(
        f"{BASE_URL}/auth/register",
        json={
            "email": email,
            "full_name": "Security Test User",
            "password": password
        },
        timeout=30
    )
    assert response.status_code == 201, response.text

    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": email,
            "password": password
        },
        timeout=30
    )
    assert response.status_code == 200, response.text

    return {
        "Authorization": f"Bearer {response.json()['access_token']}"
    }


# Create two independent authenticated users.
user_a = create_test_user()
user_b = create_test_user()

print("PASS: Two authenticated users created.")

# Generate a fresh SQL proposal.
response = requests.post(
    f"{BASE_URL}/approvals/generate",
    headers=user_a,
    json={"question": "Show total number of orders"},
    timeout=120
)

assert response.status_code == 201, response.text

proposal = response.json()
approval_id = proposal["approval_id"]
revision = proposal["revision"]

print("PASS: SQL proposal generated.")

url = f"{BASE_URL}/approvals/{approval_id}"

# Unauthorized retrieval.
response = requests.get(
    url, headers=user_b, timeout=30
)
assert response.status_code == 404, response.text
print("PASS: Cross-user retrieval blocked.")

# Unauthorized editing.
response = requests.patch(
    f"{url}/edit",
    headers=user_b,
    json={
        "revision": revision,
        "sql": "SELECT COUNT(*) FROM orders;"
    },
    timeout=30
)
assert response.status_code in (404, 409), response.text
print("PASS: Cross-user editing blocked.")

# Unauthorized approval.
response = requests.post(
    f"{url}/decision",
    headers=user_b,
    json={
        "revision": revision,
        "decision": "approve"
    },
    timeout=30
)
assert response.status_code in (404, 409), response.text
print("PASS: Cross-user approval blocked.")

# Legitimate owner approves.
response = requests.post(
    f"{url}/decision",
    headers=user_a,
    json={
        "revision": revision,
        "decision": "approve"
    },
    timeout=30
)
assert response.status_code == 200, response.text
print("PASS: Legitimate owner approval successful.")

# Unauthorized execution.
response = requests.post(
    f"{url}/execute",
    headers=user_b,
    json={"revision": revision},
    timeout=30
)
assert response.status_code in (404, 409), response.text
print("PASS: Cross-user execution blocked.")

# Legitimate execution.
response = requests.post(
    f"{url}/execute",
    headers=user_a,
    json={"revision": revision},
    timeout=30
)
assert response.status_code == 200, response.text

result = response.json()

assert result["human_approved"] is True
assert result["executed"] is True
assert result["sql"] == proposal["proposed_sql"]
assert result["result"] == [[1000]]

print("PASS: Approved SQL execution successful.")

# Verify legacy endpoint remains disabled.
response = requests.post(
    f"{BASE_URL}/query/demo",
    headers=user_a,
    json={"question": "Show total orders"},
    timeout=30
)
assert response.status_code == 503, response.text
print("PASS: Legacy API endpoint blocked.")

print("\nALL 9 SECURITY CHECKS PASSED")