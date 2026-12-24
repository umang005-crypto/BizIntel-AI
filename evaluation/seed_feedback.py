import json

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

from agent1.approval_store import (
    create_approval,
    approve_query,
    ALLOWED_TABLES,
)

from agent1.approved_executor import (
    execute_approved_query,
)

from agent1.feedback_store import (
    create_verified_feedback,
)

from agent1.feedback_service import (
    embed_verified_feedback,
)

from practice.sql_validator import validate_sql

from evaluation.result_comparator import compare_results


REFERENCE_PATH = Path(
    "evaluation/datasets/reference_feedback.json"
)

MANIFEST_PATH = Path(
    "evaluation/results/feedback_manifest.json"
)


def confirm(message, required):

    response = input(
        f"\n{message}\n"
        f"Type {required} to continue: "
    ).strip()

    if response != required:
        raise SystemExit(
            "Stopped by analyst. No further action taken."
        )


def save_manifest(manifest):

    MANIFEST_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary = MANIFEST_PATH.with_suffix(".tmp")

    temporary.write_text(
        json.dumps(
            manifest,
            indent=2,
            allow_nan=False,
        )
    )

    temporary.replace(MANIFEST_PATH)


def seed_feedback():

    if MANIFEST_PATH.exists():

        raise RuntimeError(
            "A feedback manifest already exists. "
            "Inspect it before starting another seed run."
        )

    references = json.loads(
        REFERENCE_PATH.read_text()
    )

    assert len(references) == 5

    assert len({
        record["id"] for record in references
    }) == 5

    username = (
        f"benchmark:pilot:{uuid4().hex[:12]}"
    )

    manifest = {
        "username": username,
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "reference_count": len(references),
        "complete": False,
        "records": [],
    }

    print("Benchmark identity:", username)

    save_manifest(manifest)

    for reference in references:

        print("\n" + "=" * 65)
        print("REFERENCE:", reference["id"])
        print("=" * 65)

        print("\nQuestion:")
        print(reference["question"])

        print("\nReference SQL:")
        print(reference["sql"])

        print("\nBusiness explanation:")
        print(reference["explanation"])

        valid, message = validate_sql(
            reference["sql"],
            allowed_tables=ALLOWED_TABLES,
        )

        if not valid:
            raise ValueError(message)

        print("\nPASS: SQL validation")

        proposal = {
            "status": "pending_approval",
            "question": reference["question"],
            "sql": reference["sql"],
            "rag_used": False,
            "rag_sources": [],
        }

        approval = create_approval(
            username,
            proposal,
        )

        approval_id = approval["approval_id"]
        revision = approval["revision"]

        entry = {
            "reference_id": reference["id"],
            "approval_id": approval_id,
            "revision": revision,
            "status": "pending",
        }

        manifest["records"].append(entry)
        save_manifest(manifest)

        confirm(
            "Review the SQL and authorize "
            "read-only execution.",
            "APPROVE",
        )

        approve_query(
            approval_id,
            username,
            revision,
        )

        entry["status"] = "approved"
        save_manifest(manifest)

        result = execute_approved_query(
            approval_id,
            username,
            revision,
        )

        if result.get("executed") is not True:

            entry["status"] = "execution_failed"
            save_manifest(manifest)

            raise RuntimeError(
                f"Execution failed: {reference['id']}"
            )

        entry["status"] = "executed"
        save_manifest(manifest)

        columns = result["columns"]
        rows = result["result"]

        print("\nResult columns:", columns)
        print("Row count:", len(rows))

        for row in rows:
            print(row)

        known_answer = reference.get(
            "known_answer"
        )

        if known_answer is not None:

            comparison = compare_results(
                columns,
                known_answer,
                columns,
                rows,
            )

            if not comparison["correct"]:

                raise AssertionError(
                    f"Known answer mismatch: "
                    f"{reference['id']} "
                    f"{comparison}"
                )

            print("PASS: Known answer matched.")

        else:

            print(
                "Manual result verification required."
            )

        confirm(
            "Confirm that the SQL, results and "
            "business explanation are correct.",
            "VERIFY",
        )

        feedback = create_verified_feedback(
            approval_id,
            username,
            reference["explanation"],
        )

        feedback_id = feedback["feedback_id"]

        entry["feedback_id"] = feedback_id
        entry["status"] = "verified"

        save_manifest(manifest)

        confirm(
            "Consent to sending this historical "
            "business question to Gemini "
            "for embedding generation.",
            "CONSENT",
        )

        embedding = embed_verified_feedback(
            feedback_id,
            username,
            consent_to_external_processing=True,
        )

        assert embedding["embedding_ready"] is True

        entry["status"] = "embedded"

        entry["embedding_model"] = (
            embedding["embedding_model"]
        )

        entry["embedding_dimensions"] = (
            embedding.get("embedding_dimensions")
        )

        save_manifest(manifest)

        print(
            f"\nPASS: {reference['id']} "
            "verified and embedded."
        )

    manifest["complete"] = True

    save_manifest(manifest)

    print("\n" + "=" * 65)
    print("REFERENCE FEEDBACK SEEDING COMPLETE")
    print("=" * 65)

    print("Benchmark identity:", username)
    print("Verified examples:", len(references))
    print("Embeddings generated:", len(references))
    print("Manifest:", MANIFEST_PATH)


if __name__ == "__main__":
    seed_feedback()
