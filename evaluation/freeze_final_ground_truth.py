import json
import hashlib
from pathlib import Path
from datetime import datetime, timezone

path = Path("evaluation/results/final_ground_truth.json")
dataset = Path("evaluation/datasets/final_questions.json")

data = json.loads(path.read_text())
questions = json.loads(dataset.read_text())

assert len(questions) == 50
assert data["total_questions"] == 50
assert len(data["results"]) == 50

assert data["dataset_sha256"] == hashlib.sha256(
    dataset.read_bytes()
).hexdigest(), "Dataset fingerprint mismatch"

assert {r["id"] for r in data["results"]} == {
    q["id"] for q in questions
}

pending = [
    r for r in data["results"]
    if r["verification_status"] == "manual_review_required"
]

print("Total questions:", len(questions))
print("Pending manual reviews:", len(pending))

decision = input(
    "Type VERIFIED if all reference SQL and results "
    "have been reviewed and confirmed: "
).strip()

if decision != "VERIFIED":
    raise SystemExit("Ground truth not frozen.")

for record in pending:
    record["verification_status"] = "manual_review_passed"

assert all(
    r["verification_status"] in {
        "known_answer_matched",
        "manual_review_passed"
    }
    for r in data["results"]
)

data["manual_reviews_passed"] = sum(
    r["verification_status"] == "manual_review_passed"
    for r in data["results"]
)

data["manual_review_required"] = 0
data["verified_questions"] = 50
data["frozen"] = True
data["frozen_at"] = datetime.now(timezone.utc).isoformat()

path.write_text(json.dumps(data, indent=2))

fingerprint = hashlib.sha256(path.read_bytes()).hexdigest()

path.with_suffix(".sha256").write_text(fingerprint + "\n")

print("PASS: Dataset fingerprint matched.")
print("PASS: 50 ground-truth results verified.")
print("PASS: Ground truth frozen.")
print("SHA-256:", fingerprint)
print("\nREADY FOR FINAL BENCHMARK")
