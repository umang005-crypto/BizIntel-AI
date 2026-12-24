import json
import hashlib
import time

from pathlib import Path
from datetime import datetime, timezone

from agent1.agent_controller import generate_sql_for_review

from agent1.approval_store import (
    create_approval,
    approve_query,
    reject_query,
    get_approval,
)

from agent1.approved_executor import execute_approved_query
from agent1.feedback_store import list_verified_feedback

from evaluation.result_comparator import compare_results
from evaluation.verify_ground_truth import decode_value


BASE = Path("evaluation/results")

QUESTIONS_PATH = Path(
    "evaluation/datasets/pilot_questions.json"
)

TRUTH_PATH = BASE / "ground_truth_results.json"

MANIFEST_PATH = BASE / "feedback_manifest.json"

CHECKPOINT_PATH = BASE / "pilot_benchmark.json"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_checkpoint(payload):

    temporary = CHECKPOINT_PATH.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(
            payload,
            indent=2,
            allow_nan=False,
            default=str,
        )
    )

    temporary.replace(CHECKPOINT_PATH)


def load_inputs():

    questions = json.loads(QUESTIONS_PATH.read_text())
    truth = json.loads(TRUTH_PATH.read_text())
    manifest = json.loads(MANIFEST_PATH.read_text())

    assert truth["frozen"] is True
    assert truth["verified_questions"] == len(questions)

    assert truth["dataset_sha256"] == sha256(
        QUESTIONS_PATH
    )

    assert sha256(TRUTH_PATH) == (
        TRUTH_PATH.with_suffix(".sha256")
        .read_text()
        .strip()
    )

    assert manifest["complete"] is True

    feedback = list_verified_feedback(
        username=manifest["username"]
    )

    assert len(feedback) == 5

    assert {
        r["feedback_id"] for r in feedback
    } == {
        r["feedback_id"] for r in manifest["records"]
    }

    assert all(
        r["embedding_json"] for r in feedback
    )

    truth_map = {
        record["id"]: record
        for record in truth["results"]
    }

    return questions, truth_map, manifest


def load_checkpoint(username):

    fingerprints = {
        "questions": sha256(QUESTIONS_PATH),
        "ground_truth": sha256(TRUTH_PATH),
        "feedback_manifest": sha256(MANIFEST_PATH),
    }

    if CHECKPOINT_PATH.exists():

        payload = json.loads(
            CHECKPOINT_PATH.read_text()
        )

        assert payload["username"] == username
        assert payload["fingerprints"] == fingerprints

        print("Resuming existing benchmark.")

        return payload

    payload = {
        "username": username,
        "fingerprints": fingerprints,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "complete": False,
        "records": [],
    }

    save_checkpoint(payload)

    return payload


def generate_record(question, mode, username):

    enhanced = mode == "enhanced"

    record = {
        "question_id": question["id"],
        "category": question["category"],
        "question": question["question"],
        "configuration": mode,
        "feedback_enabled": enhanced,
        "feedback_used": False,
        "feedback_sources": [],
        "sql_valid": False,
        "executed": False,
        "correct": False,
        "semantic_correct": None,
        "terminal": False,
        "status": "generation_started",
    }

    start = time.perf_counter()

    try:

        proposal = generate_sql_for_review(
            question["question"],
            conversation_history="",
            feedback_username=username,
            use_verified_feedback=enhanced,
        )

    except Exception as exc:

        record["generation_latency_seconds"] = (
            time.perf_counter() - start
        )

        record["status"] = "generation_exception"
        record["error"] = type(exc).__name__
        record["terminal"] = True

        return record

    record["generation_latency_seconds"] = (
        time.perf_counter() - start
    )

    if proposal.get("status") != "pending_approval":

        record["status"] = "proposal_failed"
        record["error"] = str(proposal)
        record["terminal"] = True

        return record

    record.update({
        "sql": proposal["sql"],
        "sql_valid": True,
        "rag_used": proposal.get("rag_used", False),
        "rag_sources": proposal.get("rag_sources", []),
        "static_rag_sources": proposal.get(
            "static_rag_sources", []
        ),
        "feedback_used": proposal.get(
            "feedback_used", False
        ),
        "feedback_sources": proposal.get(
            "feedback_sources", []
        ),
        "status": "generated",
    })

    if not enhanced and record["feedback_used"]:
        raise RuntimeError(
            "Baseline unexpectedly used feedback."
        )

    return record


def review_and_execute(
    record,
    reference,
    username,
    checkpoint,
):

    print("\n" + "=" * 65)
    print("QUESTION:", record["question_id"])
    print("CONFIGURATION:", record["configuration"])
    print("=" * 65)

    print("\nQuestion:")
    print(record["question"])

    print("\nGenerated SQL:")
    print(record["sql"])

    print("\nFeedback used:", record["feedback_used"])
    print("Sources:", record["feedback_sources"])

    if record["status"] == "execution_started":

        print(
            "Previous execution was interrupted. "
            "Inspect the approval before continuing."
        )

        approval = get_approval(
            record["approval_id"],
            username,
        )

        print("Database status:", approval["status"])

        if approval["status"] == "executed":

            from agent1.result_store import (
                get_execution_result,
            )

            result = get_execution_result(
                record["approval_id"],
                username,
            )

            evaluate_result(
                record, reference, result, checkpoint
            )

            return

        if approval["status"] in (
            "executing", "failed"
        ):

            raise RuntimeError(
                "Execution state requires manual recovery."
            )

        # Pending or approved but not executed:
        # review the exact original SQL again.
        record["status"] = "generated"
        save_checkpoint(checkpoint)

    decision = input(
        "\nType APPROVE to execute, "
        "REJECT to reject, "
        "or PAUSE to stop: "
    ).strip().upper()

    if decision == "PAUSE":
        raise SystemExit("Benchmark checkpoint saved.")

    if decision not in ("APPROVE", "REJECT"):
        raise SystemExit(
            "Invalid confirmation. Checkpoint preserved."
        )

    proposal = {
        "status": "pending_approval",
        "question": record["question"],
        "sql": record["sql"],
        "rag_used": record.get("rag_used", False),
        "rag_sources": record.get("rag_sources", []),
    }

    approval = create_approval(
        username,
        proposal,
    )

    approval_id = approval["approval_id"]
    revision = approval["revision"]

    record["approval_id"] = approval_id
    record["revision"] = revision

    save_checkpoint(checkpoint)

    if decision == "REJECT":

        reject_query(
            approval_id,
            username,
            revision,
        )

        record["status"] = "human_rejected"
        record["terminal"] = True

        save_checkpoint(checkpoint)

        return

    approve_query(
        approval_id,
        username,
        revision,
    )

    record["status"] = "execution_started"

    save_checkpoint(checkpoint)

    start = time.perf_counter()

    result = execute_approved_query(
        approval_id,
        username,
        revision,
    )

    record["execution_latency_seconds"] = (
        time.perf_counter() - start
    )

    evaluate_result(
        record, reference, result, checkpoint
    )


def evaluate_result(
    record,
    reference,
    result,
    checkpoint,
):

    if result.get("executed") is not True:

        record["status"] = "execution_failed"
        record["terminal"] = True

        save_checkpoint(checkpoint)

        return

    expected_rows = [
        [decode_value(v) for v in row]
        for row in reference["rows"]
    ]

    actual_rows = result["result"]
    actual_columns = result["columns"]

    comparison = compare_results(
        reference["columns"],
        expected_rows,
        actual_columns,
        actual_rows,
        order_sensitive=reference["order_sensitive"],
    )

    record.update({
        "executed": True,
        "correct": comparison["correct"],
        "comparison": comparison,
        "result_row_count": len(actual_rows),
        "status": "semantic_review_pending",
    })

    save_checkpoint(checkpoint)

    print("\nActual result:")
    print(actual_columns)

    for row in actual_rows[:20]:
        print(row)

    print("\nExpected result:")
    print(reference["columns"])

    for row in expected_rows[:20]:
        print(row)

    print("\nComparison:", comparison)

    semantic_review(record, checkpoint)


def semantic_review(record, checkpoint):

    print("\nReview SQL business logic:")
    print(record["question"])
    print(record["sql"])
    print("Result match:", record["correct"])

    decision = input(
        "\nIs the SQL logically correct? "
        "Type YES, NO, or PAUSE: "
    ).strip().upper()

    if decision not in ("YES", "NO"):

        save_checkpoint(checkpoint)

        raise SystemExit(
            "Semantic review pending. Checkpoint saved."
        )

    record["semantic_correct"] = decision == "YES"

    record["status"] = "evaluated"
    record["terminal"] = True

    save_checkpoint(checkpoint)

    print(
        "\nExecution accuracy:",
        "PASS" if record["correct"] else "FAIL",
    )

    print(
        "Semantic correctness:",
        record["semantic_correct"],
    )


def run_benchmark():

    questions, truth, manifest = load_inputs()

    username = manifest["username"]

    checkpoint = load_checkpoint(username)

    if checkpoint["complete"]:

        print("Benchmark already completed.")
        return

    consent = input(
        "\nEnhanced generation sends relevant verified "
        "questions, SQL and explanations to Gemini. "
        "Type CONSENT to continue: "
    ).strip()

    if consent != "CONSENT":
        raise SystemExit("External processing not authorized.")

    for index, question in enumerate(questions):

        # Alternate configuration order.
        modes = (
            ["baseline", "enhanced"]
            if index % 2 == 0
            else ["enhanced", "baseline"]
        )

        for mode in modes:

            existing = next(
                (
                    record
                    for record in checkpoint["records"]
                    if record["question_id"] == question["id"]
                    and record["configuration"] == mode
                ),
                None,
            )

            if existing is not None:

                if existing["terminal"]:
                    continue

                record = existing

            else:

                record = generate_record(
                    question, mode, username
                )

                checkpoint["records"].append(record)

                save_checkpoint(checkpoint)

            if record["terminal"]:

                print(
                    question["id"],
                    mode,
                    record["status"],
                )

                continue

            if record["status"] == "semantic_review_pending":

                semantic_review(record, checkpoint)

                continue

            review_and_execute(
                record,
                truth[question["id"]],
                username,
                checkpoint,
            )

    assert len(checkpoint["records"]) == (
        len(questions) * 2
    )

    assert all(
        record["terminal"]
        for record in checkpoint["records"]
    )

    checkpoint["complete"] = True

    checkpoint["completed_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    save_checkpoint(checkpoint)

    print("\nPILOT A/B BENCHMARK COMPLETE")
    print("Total attempts:", len(checkpoint["records"]))
    print("Results:", CHECKPOINT_PATH)


if __name__ == "__main__":
    run_benchmark()
